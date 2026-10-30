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
