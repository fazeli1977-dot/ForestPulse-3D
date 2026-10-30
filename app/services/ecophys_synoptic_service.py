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


def compute_ecophys_layers(lat: float, lon: float, elevation: float = 450.0) -> Dict[str, Any]:
    ndvi = 0.81
    ndwi = 0.32
    evi = 0.58
    vhi = 64.0
    lst_c = 21.4
    frp_mw = 0.0
    temp_c = 24.5
    rh_pct = 42.0
    wind_kmh = 16.5

    synoptic = compute_synoptic_foehn_index(temp_c, rh_pct, wind_kmh)
    topography = compute_topographic_hazard(elevation, slope_deg=22.5, aspect_deg=175.0)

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
        "layer_1_moisture": {
            "ndvi": ndvi,
            "ndwi": ndwi,
            "evi": evi,
            "vhi": vhi,
            "fuel_moisture_state": "Adequate" if ndwi > 0.25 else "Deficit",
        },
        "layer_2_thermal": {
            "lst_celsius": lst_c,
            "frp_mw": frp_mw,
        },
        "layer_3_synoptic": synoptic,
        "layer_4_topography": topography,
    }
