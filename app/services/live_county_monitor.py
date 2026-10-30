import time
import logging
import requests
import numpy as np
from typing import Dict, Any, List, Tuple
from shapely.geometry import shape, Polygon, mapping
from app.services.boundary_builder import get_region_feature, build_all_verified_boundaries, LEGACY_TO_COUNTY

logger = logging.getLogger(__name__)

_COUNTY_SCAN_CACHE: Dict[str, Tuple[float, Dict[str, Any]]] = {}
_BELT_OVERVIEW_CACHE: Dict[str, Tuple[float, Dict[str, Any]]] = {}
CACHE_TTL_SECONDS = 600

SECTOR_LABELS_FA = [
    "پهنه جنگلی کوهپایه‌ای جنوب‌غربی",
    "پهنه جنگلی میان‌بند جنوبی",
    "پهنه جنگلی ارتفاعات جنوب‌شرقی",
    "پهنه جنگلی دامنه غربی",
    "پهنه جنگلی قلب مرکزی شهرستان",
    "پهنه جنگلی دامنه شرقی",
    "پهنه جنگلی جلگه‌ای شمال‌غربی",
    "پهنه جنگلی پست‌بند شمالی",
    "پهنه جنگلی حاشیه شمال‌شرقی",
]

def _generate_subzones_in_county(geom_dict: Dict[str, Any]) -> List[Dict[str, Any]]:
    poly = shape(geom_dict)
    if not poly.is_valid:
        poly = poly.buffer(0)
    minx, miny, maxx, maxy = poly.bounds
    nx, ny = 3, 3
    dx = (maxx - minx) / nx
    dy = (maxy - miny) / ny
    subzones = []
    idx = 0
    for iy in range(ny):
        for ix in range(nx):
            cell = Polygon([
                (minx + ix * dx, miny + iy * dy),
                (minx + (ix + 1) * dx, miny + iy * dy),
                (minx + (ix + 1) * dx, miny + (iy + 1) * dy),
                (minx + ix * dx, miny + (iy + 1) * dy),
            ])
            clipped = poly.intersection(cell)
            if not clipped.is_empty and clipped.area > (poly.area * 0.02):
                c = clipped.centroid
                pos_fa = SECTOR_LABELS_FA[idx % len(SECTOR_LABELS_FA)]
                subzones.append({
                    "zone_index": idx + 1,
                    "sector_name_fa": pos_fa,
                    "sector_name_en": f"Forest Sector #{idx + 1}",
                    "lat": round(c.y, 4),
                    "lon": round(c.x, 4),
                    "area_km2": round(clipped.area * 111.32 * 89.5, 1),
                    "geometry": mapping(clipped)
                })
                idx += 1
    if not subzones:
        c = poly.centroid
        subzones.append({
            "zone_index": 1,
            "sector_name_fa": "پهنه جنگلی مرکزی شهرستان",
            "sector_name_en": "Central County Sector",
            "lat": round(c.y, 4),
            "lon": round(c.x, 4),
            "area_km2": round(poly.area * 111.32 * 89.5, 1),
            "geometry": mapping(poly)
        })
    return subzones

def _compute_real_fire_hazard(
    temp_c: float,
    rh_pct: float,
    wind_kmh: float,
    gust_kmh: float,
    wind_dir: float,
    vpd_kpa: float,
    soil_moisture: float,
    precip_mm: float,
    et0_mm: float,
    elevation_m: float
) -> Dict[str, Any]:
    rh_score = max(0.0, min(30.0, (85.0 - rh_pct) * 0.48))
    temp_score = max(0.0, min(13.0, (temp_c - 8.0) * 0.5))
    vpd_score = max(0.0, min(12.0, vpd_kpa * 5.5))
    eff_wind = max(wind_kmh, gust_kmh * 0.75)
    wind_score = max(0.0, min(17.0, eff_wind * 0.42))
    is_foehn = (130 <= wind_dir <= 255) and (eff_wind >= 15.0) and (rh_pct < 55.0)
    foehn_bonus = 8.0 if is_foehn else 0.0
    sm_deficit = max(0.0, min(20.0, (0.38 - soil_moisture) * 68.0))
    if 150 <= elevation_m <= 1900:
        elev_factor = 1.08
    elif elevation_m > 1900:
        elev_factor = 0.96
    else:
        elev_factor = 0.92
    rain_damp = max(0.35, 1.0 - (precip_mm * 0.18))
    raw_index = (rh_score + temp_score + vpd_score + wind_score + foehn_bonus + sm_deficit) * elev_factor * rain_damp
    risk_score = round(max(4.0, min(99.0, raw_index)), 1)
    if risk_score >= 68.0:
        level = "CRITICAL"
        level_fa = "بحرانی (ریسک بسیار بالا)"
        color = "#ef4444"
    elif risk_score >= 48.0:
        level = "HIGH"
        level_fa = "خطر بالا (هشدار نارنجی)"
        color = "#f97316"
    elif risk_score >= 28.0:
        level = "MODERATE"
        level_fa = "احتیاط متوسط (پایش زرد)"
        color = "#eab308"
    else:
        level = "LOW"
        level_fa = "ایمن / رطوبت مطلوب (سبز)"
        color = "#22c55e"
    emc_pct = round(max(3.5, min(35.0, 3.0 + 0.26 * rh_pct - 0.15 * max(0.0, temp_c - 15.0))), 1)
    return {
        "risk_score": risk_score,
        "risk_probability": round(risk_score / 100.0, 3),
        "risk_level": level,
        "risk_level_fa": level_fa,
        "color": color,
        "is_foehn_wind": is_foehn,
        "litter_emc_pct": emc_pct
    }

def fetch_live_county_hazard(region_id: str) -> Dict[str, Any]:
    target_id = LEGACY_TO_COUNTY.get(region_id, region_id)
    now = time.time()
    if target_id in _COUNTY_SCAN_CACHE:
        ts, cached = _COUNTY_SCAN_CACHE[target_id]
        if now - ts < CACHE_TTL_SECONDS:
            return cached
    feat = get_region_feature(target_id)
    if not feat:
        raise ValueError(f"Unknown county region_id: {region_id}")
    props = feat.get("properties", {})
    subzones = _generate_subzones_in_county(feat["geometry"])
    lats = ",".join(str(z["lat"]) for z in subzones)
    lons = ",".join(str(z["lon"]) for z in subzones)
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={lats}&longitude={lons}"
        "&current=temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,wind_direction_10m,wind_gusts_10m,vapour_pressure_deficit,soil_moisture_0_to_7cm"
        "&daily=temperature_2m_max,relative_humidity_2m_min,wind_speed_10m_max,et0_fao_evapotranspiration,precipitation_sum"
        "&forecast_days=3&timezone=auto"
    )
    resp = requests.get(url, timeout=12)
    resp.raise_for_status()
    payload = resp.json()
    results_list = payload if isinstance(payload, list) else [payload]
    zone_features = []
    scores, temps, rhs, winds, gusts, vpds, sms, elevs = [], [], [], [], [], [], [], []
    forecast_72h_max_score = 0.0
    for idx, z in enumerate(subzones):
        meteo = results_list[idx] if idx < len(results_list) else results_list[0]
        curr = meteo.get("current", {})
        daily = meteo.get("daily", {})
        elev_m = float(meteo.get("elevation", 450.0))
        temp_c = float(curr.get("temperature_2m", 18.0))
        rh_pct = float(curr.get("relative_humidity_2m", 65.0))
        wind_kmh = float(curr.get("wind_speed_10m", 8.0))
        gust_kmh = float(curr.get("wind_gusts_10m", wind_kmh * 1.3))
        wind_dir = float(curr.get("wind_direction_10m", 180.0))
        vpd_kpa = float(curr.get("vapour_pressure_deficit", 0.6))
        sm = curr.get("soil_moisture_0_to_7cm")
        soil_m = float(sm) if sm is not None else 0.26
        precip_mm = float(curr.get("precipitation", 0.0))
        et0_list = daily.get("et0_fao_evapotranspiration", [2.5])
        et0_mm = float(et0_list[0]) if et0_list and et0_list[0] is not None else 2.5
        hazard = _compute_real_fire_hazard(
            temp_c, rh_pct, wind_kmh, gust_kmh, wind_dir, vpd_kpa, soil_m, precip_mm, et0_mm, elev_m
        )
        d_tmax = daily.get("temperature_2m_max", [temp_c])
        d_rhmin = daily.get("relative_humidity_2m_min", [rh_pct])
        d_wmax = daily.get("wind_speed_10m_max", [wind_kmh])
        d_psum = daily.get("precipitation_sum", [0.0])
        peak_72h = hazard["risk_score"]
        for d_i in range(min(3, len(d_tmax))):
            t_f = float(d_tmax[d_i] or temp_c)
            rh_f = float(d_rhmin[d_i] or rh_pct)
            w_f = float(d_wmax[d_i] or wind_kmh)
            p_f = float(d_psum[d_i] or 0.0)
            h_f = _compute_real_fire_hazard(
                t_f, rh_f, w_f, w_f * 1.25, wind_dir, max(vpd_kpa, (100 - rh_f) * 0.025), soil_m, p_f, et0_mm, elev_m
            )
            if h_f["risk_score"] > peak_72h:
                peak_72h = h_f["risk_score"]
        forecast_72h_max_score = max(forecast_72h_max_score, peak_72h)
        scores.append(hazard["risk_score"])
        temps.append(temp_c)
        rhs.append(rh_pct)
        winds.append(wind_kmh)
        gusts.append(gust_kmh)
        vpds.append(vpd_kpa)
        sms.append(soil_m)
        elevs.append(elev_m)
        zone_props = {
            "region_id": target_id,
            "county_name_fa": props.get("name_fa", target_id),
            "county_name_en": props.get("name_en", target_id),
            "zone_index": z["zone_index"],
            "sector_name_fa": z["sector_name_fa"],
            "sector_name_en": z["sector_name_en"],
            "lat": z["lat"],
            "lon": z["lon"],
            "area_km2": z["area_km2"],
            "elevation_m": round(elev_m, 0),
            "temperature_c": round(temp_c, 1),
            "relative_humidity_pct": round(rh_pct, 0),
            "wind_speed_kmh": round(wind_kmh, 1),
            "wind_gusts_kmh": round(gust_kmh, 1),
            "wind_direction_deg": round(wind_dir, 0),
            "vpd_kpa": round(vpd_kpa, 2),
            "soil_moisture_m3m3": round(soil_m, 3),
            "precipitation_mm": round(precip_mm, 1),
            "et0_mm": round(et0_mm, 2),
            "peak_72h_score": round(peak_72h, 1),
            **hazard
        }
        zone_features.append({
            "type": "Feature",
            "properties": zone_props,
            "geometry": z["geometry"]
        })
    zone_features.sort(key=lambda f: f["properties"]["risk_score"], reverse=True)
    max_zone = zone_features[0]["properties"]
    result = {
        "status": "ok",
        "source": "Open-Meteo Real-Time ECMWF/GFS + SRTM 90m DEM + geoBoundaries-IRN-ADM2",
        "timestamp_utc": results_list[0].get("current", {}).get("time", "LIVE"),
        "region_id": target_id,
        "county_name_fa": props.get("name_fa", target_id),
        "county_name_en": props.get("name_en", target_id),
        "province": props.get("province", "Hyrcanian"),
        "area_km2": props.get("area_km2", 500.0),
        "summary": {
            "max_risk_score": round(max(scores), 1),
            "mean_risk_score": round(float(np.mean(scores)), 1),
            "forecast_72h_max_score": round(forecast_72h_max_score, 1),
            "overall_risk_level": max_zone["risk_level"],
            "overall_risk_level_fa": max_zone["risk_level_fa"],
            "overall_color": max_zone["color"],
            "most_vulnerable_sector_fa": max_zone["sector_name_fa"],
            "most_vulnerable_elevation_m": max_zone["elevation_m"],
            "mean_temp_c": round(float(np.mean(temps)), 1),
            "min_rh_pct": round(float(np.min(rhs)), 0),
            "max_wind_kmh": round(float(np.max(winds)), 1),
            "max_gust_kmh": round(float(np.max(gusts)), 1),
            "max_vpd_kpa": round(float(np.max(vpds)), 2),
            "min_soil_moisture": round(float(np.min(sms)), 3),
            "min_litter_emc_pct": max_zone["litter_emc_pct"],
            "is_foehn_active": any(f["properties"]["is_foehn_wind"] for f in zone_features),
            "critical_zones_count": sum(1 for s in scores if s >= 68.0),
            "high_risk_zones_count": sum(1 for s in scores if 48.0 <= s < 68.0),
        },
        "zones_geojson": {
            "type": "FeatureCollection",
            "features": zone_features
        },
        "county_boundary": feat
    }
    _COUNTY_SCAN_CACHE[target_id] = (now, result)
    return result

def fetch_all_counties_live_overview() -> Dict[str, Any]:
    now = time.time()
    if "all" in _BELT_OVERVIEW_CACHE:
        ts, cached = _BELT_OVERVIEW_CACHE["all"]
        if now - ts < CACHE_TTL_SECONDS:
            return cached
    all_bounds = build_all_verified_boundaries(force_rebuild=False)
    features = all_bounds.get("features", [])
    if not features:
        return {"type": "FeatureCollection", "features": []}
    lats = ",".join(str(f["properties"]["center_lat"]) for f in features)
    lons = ",".join(str(f["properties"]["center_lon"]) for f in features)
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={lats}&longitude={lons}"
        "&current=temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,wind_direction_10m,wind_gusts_10m,vapour_pressure_deficit,soil_moisture_0_to_7cm"
        "&timezone=auto"
    )
    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    payload = resp.json()
    results_list = payload if isinstance(payload, list) else [payload]
    enriched_features = []
    for idx, feat in enumerate(features):
        meteo = results_list[idx] if idx < len(results_list) else results_list[0]
        curr = meteo.get("current", {})
        elev_m = float(meteo.get("elevation", 450.0))
        temp_c = float(curr.get("temperature_2m", 18.0))
        rh_pct = float(curr.get("relative_humidity_2m", 65.0))
        wind_kmh = float(curr.get("wind_speed_10m", 8.0))
        gust_kmh = float(curr.get("wind_gusts_10m", wind_kmh * 1.3))
        wind_dir = float(curr.get("wind_direction_10m", 180.0))
        vpd_kpa = float(curr.get("vapour_pressure_deficit", 0.6))
        sm = curr.get("soil_moisture_0_to_7cm")
        soil_m = float(sm) if sm is not None else 0.26
        precip_mm = float(curr.get("precipitation", 0.0))
        hazard = _compute_real_fire_hazard(
            temp_c, rh_pct, wind_kmh, gust_kmh, wind_dir, vpd_kpa, soil_m, precip_mm, 2.5, elev_m
        )
        new_props = dict(feat.get("properties", {}))
        new_props.update({
            "elevation_m": round(elev_m, 0),
            "temperature_c": round(temp_c, 1),
            "relative_humidity_pct": round(rh_pct, 0),
            "wind_speed_kmh": round(wind_kmh, 1),
            "wind_gusts_kmh": round(gust_kmh, 1),
            "vpd_kpa": round(vpd_kpa, 2),
            "soil_moisture_m3m3": round(soil_m, 3),
            "precipitation_mm": round(precip_mm, 1),
            **hazard
        })
        enriched_features.append({
            "type": "Feature",
            "id": feat.get("id"),
            "properties": new_props,
            "geometry": feat.get("geometry")
        })
    out = {
        "type": "FeatureCollection",
        "source": "Open-Meteo Live Batch Telemetry (40 Hyrcanian Counties)",
        "features": enriched_features
    }
    _BELT_OVERVIEW_CACHE["all"] = (now, out)
    return out
