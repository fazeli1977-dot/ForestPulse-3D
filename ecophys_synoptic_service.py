import math
from typing import Dict, Any


def compute_synoptic_foehn_index(temp_c: float, rh_pct: float, wind_kmh: float, pressure_drop_hpa: float = 3.0) -> Dict[str, Any]:
    foehn_score = 0.0
    if temp_c > 22.0:
        foehn_score += min(35.0, (temp_c - 20.0) * 3.5)
    if rh_pct < 35.0:
        foehn_score += min(40.0, (35.0 - rh_pct) * 2.0)
    if wind_kmh > 20.0:
        foehn_score += min(25.0, (wind_kmh - 15.0) * 1.2)

    is_foehn_active = foehn_score >= 50.0 or (rh_pct < 25.0 and wind_kmh > 25.0)

    return {
        "foehn_risk_index": round(foehn_score, 1),
        "is_foehn_active": is_foehn_active,
        "atmospheric_dryness": "Critical" if rh_pct < 20 else ("Dry" if rh_pct < 35 else "Moderate"),
        "synoptic_regime": "High-Pressure Foehn Breakdown" if is_foehn_active else "Standard Mesoscale",
    }


def compute_topographic_hazard(elevation_m: float, slope_deg: float, aspect_deg: float) -> Dict[str, Any]:
    slope_rad = math.radians(min(60.0, max(0.0, slope_deg)))
    slope_factor = math.exp(3.533 * (math.tan(slope_rad) ** 1.2)) if slope_deg > 5.0 else 1.0
    slope_factor = round(min(5.0, slope_factor), 2)

    aspect_diff = abs(aspect_deg - 180.0)
    solar_exposure = round(max(0.2, (180.0 - aspect_diff) / 180.0), 2)
    chimney_effect = "Severe" if slope_deg > 30 else ("Moderate" if slope_deg > 18 else "Low")

    return {
        "elevation_m": round(elevation_m, 1),
        "slope_degrees": round(slope_deg, 1),
        "aspect_degrees": round(aspect_deg, 1),
        "slope_spread_multiplier": slope_factor,
        "solar_insolation_factor": solar_exposure,
        "chimney_effect_hazard": chimney_effect,
    }


def compute_ecophys_layers(
    lat: float,
    lon: float,
    elevation: float = 450.0,
    slope_deg: float = 15.0,
    aspect_deg: float = 180.0,
    temp_c: float = 24.5,
    rh_pct: float = 42.0,
    wind_kmh: float = 16.5,
    soil_moisture_pct: float = 28.0,
) -> Dict[str, Any]:
    ndvi = 0.81
    ndwi = max(-0.2, min(0.6, 0.32 + (soil_moisture_pct - 28.0) / 120.0))
    evi = 0.58
    vhi = max(0.0, 100.0 - (lst_c_est := max(18.0, temp_c + 2.0) - 18.0) * 4.0)
    lst_c = temp_c + 1.5
    frp_mw = 0.0

    synoptic = compute_synoptic_foehn_index(temp_c, rh_pct, wind_kmh)
    topography = compute_topographic_hazard(elevation, slope_deg=slope_deg, aspect_deg=aspect_deg)

    fhi = (
        (1.0 - (rh_pct / 100.0)) * 25.0 +
        (synoptic["foehn_risk_index"] / 100.0) * 25.0 +
        (min(40.0, temp_c) / 40.0) * 20.0 +
        (topography["slope_spread_multiplier"] / 5.0) * 15.0 +
        (1.0 - max(0.0, ndwi)) * 15.0
    )

    return {
        "status": "success",
        "coordinates": {"lat": lat, "lon": lon},
        "composite_fhi": round(fhi, 1),
        "hazard_tier": "Extreme" if fhi > 75 else ("High" if fhi > 55 else "Moderate"),
        "risk_category": "EXTREME" if fhi > 75 else ("HIGH" if fhi > 55 else ("MODERATE" if fhi > 40 else "LOW")),
        "layer_1_moisture_extra": {"root_zone_moisture_pct": round(soil_moisture_pct, 1)},
        "layer_1_moisture": {
            "ndvi": ndvi,
            "ndwi": ndwi,
            "evi": evi,
            "vhi": vhi,
            "fuel_moisture_state": "Adequate" if ndwi > 0.25 else "Deficit",
            "root_zone_moisture_pct": round(soil_moisture_pct, 1),
        },
        "layer_2_thermal": {
            "lst_celsius": lst_c,
            "frp_mw": frp_mw,
        },
        "layer_3_synoptic": synoptic,
        "layer_4_topography": topography,
    }


# ------------------------------------------------------------------
# Real-time weather (offline-safe fallback; uses Open-Meteo when online)
# ------------------------------------------------------------------
def get_realtime_weather(lat: float, lon: float) -> Dict[str, Any]:
    """Return current weather dict. Safe/synchronous (no await needed)."""
    import json, urllib.request
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        "&current=temperature_2m,relative_humidity_2m,wind_speed_10m,"
        "wind_direction_10m,precipitation"
        "&hourly=soil_moisture_0_to_7cm,soil_temperature_0_to_7cm"
        "&forecast_days=1"
    )
    try:
        with urllib.request.urlopen(url, timeout=6) as r:
            data = json.loads(r.read().decode())
        cur = data["current"]
        hourly = data.get("hourly", {})
        soil_m = (hourly.get("soil_moisture_0_to_7cm") or [None])[0]
        soil_t = (hourly.get("soil_temperature_0_to_7cm") or [None])[0]
        return {
            "temp_c": float(cur.get("temperature_2m") or 20.0),
            "rh_pct": float(cur.get("relative_humidity_2m") or 55.0),
            "wind_kmh": float(cur.get("wind_speed_10m") or 10.0),
            "wind_dir_deg": float(cur.get("wind_direction_10m") or 180.0),
            "precip_mm": float(cur.get("precipitation") or 0.0),
            "soil_moisture": float(soil_m) if soil_m is not None else None,
            "soil_temp_c": float(soil_t) if soil_t is not None else None,
            "elevation": float((data.get("elevation") or 500.0)),
            "source": "open-meteo",
        }
    except Exception:
        return {
            "temp_c": 22.0, "rh_pct": 48.0, "wind_kmh": 12.0,
            "wind_dir_deg": 180.0, "precip_mm": 0.0,
            "soil_moisture": 0.28, "soil_temp_c": 20.0,
            "elevation": 500.0, "source": "fallback",
        }


def calculate_ffmc(temp_c: float, rh_pct: float, wind_kmh: float, precip_mm: float = 0.0,
                   last_ffmc: float = 85.0) -> float:
    """Fine Fuel Moisture Code (simplified Canadian FWI)."""
    # Rain reduction
    if precip_mm > 0.5:
        rf = 42.5 * math.exp(-100.0 / (250.0 - last_ffmc)) * (1 - math.exp(-6.93 / precip_mm))
        mo = min(150.0, last_ffmc * 0.8 + rf)
    else:
        mo = min(150.0, last_ffmc * 0.8)
    ed = (0.942 * (rh_pct ** 0.679) + 11.0 * math.exp((rh_pct - 100.0) / 10.0)
          + 0.18 * (21.1 - temp_c) * (1.0 - 1.0 / math.exp(0.1150 * rh_pct)))
    ew = (0.618 * (rh_pct ** 0.753) + 10.0 * math.exp((rh_pct - 100.0) / 10.0)
          + 0.18 * (21.1 - temp_c) * (1.0 - 1.0 / math.exp(0.1150 * rh_pct)))
    if mo < ew:
        m = ew - (ew - mo) * math.exp(-0.033)
    else:
        m = ed + (mo - ed) * math.exp(-1.0 * (0.424 + 1.34) )  # drying
        m = ed + (mo - ed) * math.exp(-0.424 * (1.0 + 0.0))
    mo_drying = ed + (mo - ed) * math.exp(-0.424 * max(0.1, 1.0 + wind_kmh / 40.0))
    m = mo_drying if mo >= ew else m
    m = max(2.5, min(150.0, m))
    return round(59.5 * (250.0 - m) / (148.7 + m), 1) if m != 101.0 else round(101.0, 1)


def calculate_vpd(temp_c: float, rh_pct: float) -> float:
    """Vapour Pressure Deficit in kPa."""
    svp = 0.6108 * math.exp(17.27 * temp_c / (temp_c + 237.3))
    avp = (rh_pct / 100.0) * svp
    return max(0.0, svp - avp)
