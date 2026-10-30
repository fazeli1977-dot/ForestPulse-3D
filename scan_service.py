import math
from typing import Any, Dict, List, Tuple

from app.services.boundary_builder import REGIONS_CONFIG
from app.services.ecophys_synoptic_service import (
    compute_synoptic_foehn_index,
    compute_topographic_hazard,
)


def _estimate_elevation(lat: float, lon: float) -> float:
    return max(0.0, min(3500.0, 120.0 + (lat - 36.0) * 520.0 + (lon - 50.0) * 18.0))


def run_belt_scan(mode: str, threshold: float, bbox: Tuple[float, float, float, float]) -> Dict[str, Any]:
    if mode == "viewport":
        try:
            min_lat, min_lon, max_lat, max_lon = [float(x) for x in bbox]
            target_bboxes = [(min_lat, min_lon, max_lat, max_lon)]
        except Exception:
            target_bboxes = [cfg["bbox"] for cfg in REGIONS_CONFIG.values()]
    else:
        target_bboxes = [cfg["bbox"] for cfg in REGIONS_CONFIG.values()]

    from app.services.firms_service import get_firms_detections_for_bbox

    fire_points: List[Dict[str, Any]] = []
    for (min_lat, min_lon, max_lat, max_lon) in target_bboxes:
        try:
            fire_points.extend(get_firms_detections_for_bbox(min_lat, min_lon, max_lat, max_lon, 1))
        except Exception:
            continue

    zones: List[Dict[str, Any]] = []
    for (min_lat, min_lon, max_lat, max_lon) in target_bboxes:
        min_lat = max(-90.0, min(90.0, float(min_lat)))
        max_lat = max(-90.0, min(90.0, float(max_lat)))
        min_lon = max(-180.0, min(180.0, float(min_lon)))
        max_lon = max(-180.0, min(180.0, float(max_lon)))
        if min_lat > max_lat:
            min_lat, max_lat = max_lat, min_lat
        if min_lon > max_lon:
            min_lon, max_lon = max_lon, min_lon

        lat_span = max_lat - min_lat
        lon_span = max_lon - min_lon
        lat_step = max(0.03, lat_span / 4.0)
        lon_step = max(0.04, lon_span / 4.0)

        lat = min_lat + lat_step / 2.0
        while lat < max_lat:
            lon = min_lon + lon_step / 2.0
            while lon < max_lon:
                elev = _estimate_elevation(lat, lon)
                if elev < 50 or elev > 2500:
                    lon += lon_step
                    continue

                slope = max(2.0, min(45.0, (elev / 90.0) % 38.0 + 5.0))
                aspect = (abs(lon) * 13.0 + lat * 7.0) % 360.0
                temp_c = 28.0 - elev / 180.0 + (lat - 37.0) * 1.5
                rh_pct = 22.0 + (lon % 17.0) + elev / 220.0
                wind_kmh = 8.0 + elev / 120.0 + (abs(lon - 52.0) * 1.2)

                synoptic = compute_synoptic_foehn_index(temp_c, rh_pct, wind_kmh)
                topo = compute_topographic_hazard(elev, slope, aspect)
                ndwi = max(-0.2, min(0.6, 0.45 - elev / 4000.0 - (temp_c - 20.0) / 60.0))
                moisture_component = (1.0 - max(0.0, ndwi)) * 18.0
                synoptic_component = synoptic["foehn_risk_index"] / 100.0 * 28.0
                topo_component = (topo["slope_spread_multiplier"] / 5.0) * 16.0 + topo["solar_insolation_factor"] * 12.0
                f_eco = (moisture_component + synoptic_component + topo_component) / 74.0
                f_eco = min(1.0, max(0.0, f_eco))

                near_fire = False
                for fp in fire_points:
                    try:
                        dlat = float(fp["latitude"]) - lat
                        dlon = float(fp["longitude"]) - lon
                        if (dlat * dlat + dlon * dlon) ** 0.5 < 0.35:
                            near_fire = True
                            break
                    except Exception:
                        continue
                if near_fire:
                    f_eco = min(1.0, f_eco + 0.22)

                if f_eco >= float(threshold):
                    level = "Critical" if f_eco >= 0.75 else "High" if f_eco >= 0.55 else "Moderate"
                    cell_area = abs(lat_step * 111.0 * (lon_step * 111.0 * math.cos(math.radians(lat))))
                    zones.append({
                        "id": f"Z-{len(zones) + 1:03d}",
                        "lat": round(lat, 4),
                        "lon": round(lon, 4),
                        "f_eco": round(f_eco, 3),
                        "risk_level": level,
                        "area_ha": round(max(20.0, cell_area), 1),
                        "elevation_m": round(elev, 1),
                    })
                lon += lon_step
            lat += lat_step

    zones.sort(key=lambda z: z["f_eco"], reverse=True)
    zones = zones[:80]
    critical = sum(1 for z in zones if z["risk_level"] == "Critical")
    high = sum(1 for z in zones if z["risk_level"] == "High")
    top5 = zones[:5]
    mean_top5 = round(sum(z["f_eco"] for z in top5) / max(1, len(top5)), 3) if top5 else 0.0

    return {
        "status": "success",
        "mode": mode,
        "scanned_zones": zones,
        "scanned_count": len(zones),
        "critical_count": critical,
        "high_count": high,
        "mean_f_eco_top5": mean_top5,
    }


# ------------------------------------------------------------------
# Region / belt hazard scans (synchronous; callers must not await)
# ------------------------------------------------------------------
def _hazard_category(fhi: float) -> str:
    if fhi > 75: return "Extreme"
    if fhi > 55: return "High"
    if fhi > 40: return "Moderate"
    return "Low"

def scan_region_fire_hazard(lat: float, lon: float, radius_km: float = 15.0,
                            grid_size: int = 3) -> Dict[str, Any]:
    """Grid scan around (lat, lon); returns fhi per cell using live weather at center."""
    from app.services.ecophys_synoptic_service import get_realtime_weather, calculate_ffmc, calculate_vpd

    wx = get_realtime_weather(lat, lon)
    temp_c = float(wx.get("temp_c", 22.0))
    rh_pct = float(wx.get("rh_pct", 48.0))
    wind_kmh = float(wx.get("wind_kmh", 12.0))
    precip_mm = float(wx.get("precip_mm", 0.0))
    soil_m = wx.get("soil_moisture")
    soil_pct = (float(soil_m) * 100.0 if soil_m is not None and float(soil_m) <= 1.0
                else (float(soil_m) if soil_m is not None else 28.0))
    ffmc = calculate_ffmc(temp_c, rh_pct, wind_kmh, precip_mm)
    vpd = calculate_vpd(temp_c, rh_pct)

    dlat = radius_km / 111.0
    dlon = radius_km / (111.0 * max(0.2, math.cos(math.radians(lat))))
    step = max(1, grid_size)
    results = []
    for i in range(-step, step + 1):
        for j in range(-step, step + 1):
            plat = lat + i * (dlat / step)
            plon = lon + j * (dlon / step)
            elev = _estimate_elevation(plat, plon)
            if elev < 50 or elev > 2500:
                continue
            slope = max(2.0, min(45.0, (elev / 90.0) % 38.0 + 5.0))
            aspect = (abs(plon) * 13.0 + plat * 7.0) % 360.0
            t = temp_c - elev / 220.0 + (i + j) * 0.1
            h = max(8.0, min(95.0, rh_pct + j * 0.6))
            w = max(0.5, wind_kmh + abs(i) * 0.8)
            syn = compute_synoptic_foehn_index(t, h, w)
            topo = compute_topographic_hazard(elev, slope, aspect)
            ndwi = max(-0.2, min(0.6, 0.45 - elev / 4000.0 - (t - 20.0) / 60.0))
            fhi = (
                (1.0 - h / 100.0) * 25.0 +
                (syn["foehn_risk_index"] / 100.0) * 25.0 +
                (min(40.0, t) / 40.0) * 20.0 +
                (topo["slope_spread_multiplier"] / 5.0) * 15.0 +
                (1.0 - max(0.0, ndwi)) * 15.0
            )
            results.append({
                "lat": round(plat, 4), "lon": round(plon, 4),
                "fhi": round(fhi, 1),
                "risk_category": _hazard_category(fhi),
                "temp_c": round(t, 1), "rh_pct": round(h, 1), "wind_kmh": round(w, 1),
                "ffmc": ffmc, "vpd_kpa": round(vpd, 2),
                "foehn_active": bool(syn["is_foehn_active"]),
            })
    results.sort(key=lambda p: p["fhi"], reverse=True)
    max_fhi = results[0]["fhi"] if results else 0.0
    return {
        "status": "success",
        "timestamp": None,
        "center": {"lat": lat, "lon": lon},
        "radius_km": radius_km,
        "total_scanned_points": len(results),
        "scan_results": results,
        "max_fhi": max_fhi,
        "critical_points": [p for p in results if p["fhi"] > 75][:20],
    }

def scan_hyrcanian_belt() -> Dict[str, Any]:
    """Full-belt scan over all configured regions."""
    from app.services.boundary_builder import REGIONS_CONFIG
    combined = {"scan_results": [], "critical_points": []}
    max_fhi = 0.0
    for rid, cfg in REGIONS_CONFIG.items():
        try:
            bb = cfg["bbox"]
            clat = (bb[0] + bb[2]) / 2.0
            clon = (bb[1] + bb[3]) / 2.0
            res = scan_region_fire_hazard(clat, clon, radius_km=20.0, grid_size=2)
            for p in res["scan_results"]:
                p["region_id"] = rid
            combined["scan_results"].extend(res["scan_results"])
            for p in res["critical_points"]:
                p["region_id"] = rid
            combined["critical_points"].extend(res["critical_points"])
            max_fhi = max(max_fhi, res["max_fhi"])
        except Exception:
            continue
    combined["scan_results"].sort(key=lambda p: p["fhi"], reverse=True)
    combined["critical_points"].sort(key=lambda p: p["fhi"], reverse=True)
    combined.update({
        "status": "success",
        "timestamp": None,
        "total_scanned_points": len(combined["scan_results"]),
        "max_fhi": max_fhi,
    })
    return combined
