from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.concurrency import run_in_threadpool
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import math
import httpx
from typing import Optional

from dotenv import load_dotenv

load_dotenv()

from app.services.boundary_builder import REGIONS_CONFIG
from app.services.scan_service import run_belt_scan
from app.services.ecophys_synoptic_service import (
    compute_ecophys_layers,
    compute_topographic_hazard,
    compute_synoptic_foehn_index,
)
from app.services.firms_service import (
    FirmsNotConfigured,
    FirmsServiceError,
    _read_boundaries,
    get_firms_detections,
    get_firms_detections_for_bbox,
)

app = FastAPI()
app.mount("/static", StaticFiles(directory="app/static"), name="static")

BROAD_BBOX_MAX_LON_SPAN = 8.0
BROAD_BBOX_MAX_LAT_SPAN = 6.0


def _is_known_region(region_id: str) -> bool:
    return region_id in REGIONS_CONFIG


@app.get("/")
async def read_index():
    return FileResponse(os.path.join("app", "templates", "index.html"))


@app.get("/api/health")
async def health():
    return {
        "status": "degraded",
        "data_mode": "partial",
        "layers": {
            "lidar_metrics": "unavailable",
            "fire_risk_forecast": "unavailable",
        },
    }


@app.get("/api/hotspots")
async def hotspots():
    try:
        geometries, _ = _read_boundaries()
        verified_ids = set(geometries)
    except FirmsNotConfigured:
        verified_ids = set()
    regions = {}
    for region_id in REGIONS_CONFIG:
        regions[region_id] = {
            "name": region_id,
            "data_available": False,
            "boundary_status": "verified" if region_id in verified_ids else "unverified",
        }
    return {"regions": regions}


@app.get("/api/metrics")
async def metrics(hotspot: str):
    if not _is_known_region(hotspot):
        raise HTTPException(status_code=404, detail="Unknown region")
    return JSONResponse(
        status_code=503,
        content={"data_mode": "unavailable", "metrics": None},
    )


@app.get("/api/lidar-footprints")
async def lidar_footprints(hotspot: str):
    if not _is_known_region(hotspot):
        raise HTTPException(status_code=404, detail="Unknown region")
    return JSONResponse(
        status_code=503,
        content={"data_mode": "unavailable", "footprints": []},
    )


@app.get("/api/fire-risk")
async def fire_risk(hotspot: str):
    if not _is_known_region(hotspot):
        raise HTTPException(status_code=404, detail="Unknown region")
    return JSONResponse(
        status_code=503,
        content={"data_mode": "unavailable", "risk_points": []},
    )


@app.get("/api/lidar-profile-bbox")
async def lidar_profile_bbox(
    min_lat: Optional[float] = None,
    min_lon: Optional[float] = None,
    max_lat: Optional[float] = None,
    max_lon: Optional[float] = None,
):
    if any(v is None for v in (min_lat, min_lon, max_lat, max_lon)):
        return JSONResponse(status_code=400, content={"shots": []})
    assert min_lat is not None and min_lon is not None and max_lat is not None and max_lon is not None
    if not (-90 <= min_lat <= 90 and -90 <= max_lat <= 90):
        return JSONResponse(status_code=400, content={"shots": []})
    if not (-180 <= min_lon <= 180 and -180 <= max_lon <= 180):
        return JSONResponse(status_code=400, content={"shots": []})
    return JSONResponse(
        status_code=503,
        content={"data_mode": "unavailable", "shots": []},
    )


@app.get("/api/transect")
async def transect(
    start_lat: float = Query(..., ge=-90, le=90),
    start_lon: float = Query(..., ge=-180, le=180),
    end_lat: float = Query(..., ge=-90, le=90),
    end_lon: float = Query(..., ge=-180, le=180),
):
    return JSONResponse(
        status_code=503,
        content={"data_mode": "unavailable", "points": []},
    )


@app.get("/api/export/csv")
@app.get("/api/export/geojson")
async def export_disabled(hotspot: str):
    if not _is_known_region(hotspot):
        raise HTTPException(status_code=404, detail="Unknown region")
    return JSONResponse(status_code=503, content={"data_mode": "unavailable"})



@app.get("/api/fire-detections")
async def fire_detections(
    hotspot: Optional[str] = None,
    min_lat: Optional[float] = None,
    min_lon: Optional[float] = None,
    max_lat: Optional[float] = None,
    max_lon: Optional[float] = None,
):
    bbox_provided = any(v is not None for v in (min_lat, min_lon, max_lat, max_lon))
    if bbox_provided:
        if any(v is None for v in (min_lat, min_lon, max_lat, max_lon)):
            return JSONResponse(status_code=400, content={"detections": []})
        assert min_lat is not None and min_lon is not None and max_lat is not None and max_lon is not None
        if not (-90 <= min_lat <= 90 and -90 <= max_lat <= 90):
            return JSONResponse(status_code=400, content={"detections": []})
        if not (-180 <= min_lon <= 180 and -180 <= max_lon <= 180):
            return JSONResponse(status_code=400, content={"detections": []})
        if min_lat >= max_lat or min_lon >= max_lon:
            return JSONResponse(status_code=400, content={"detections": []})
        lon_span = max_lon - min_lon
        lat_span = max_lat - min_lat
        if lon_span > BROAD_BBOX_MAX_LON_SPAN or lat_span > BROAD_BBOX_MAX_LAT_SPAN:
            return JSONResponse(
                status_code=400,
                content={"error": "Zoom in: the map area is too large.", "detections": []},
            )

        try:
            data = await run_in_threadpool(
                get_firms_detections_for_bbox,
                min_lat,
                min_lon,
                max_lat,
                max_lon,
                None,
            )
        except (FirmsNotConfigured, FirmsServiceError) as exc:
            return JSONResponse(
                status_code=503,
                content={"data_mode": "unavailable", "error": str(exc), "detections": []},
            )
        except Exception:
            return JSONResponse(
                status_code=503,
                content={
                    "data_mode": "unavailable",
                    "error": "Fire-detection service failed unexpectedly.",
                    "detections": [],
                },
            )
        return {
            "status": "success",
            "data_mode": "live",
            "forest_filter": "ESA WorldCover 2021 class 10 (tree cover; not an official forest boundary)",
            "detections": data,
        }

    if hotspot is None:
        return JSONResponse(status_code=400, content={"detections": []})
    if not _is_known_region(hotspot):
        raise HTTPException(status_code=404, detail="Unknown region")

    try:
        data = await run_in_threadpool(get_firms_detections, hotspot, None)
    except (FirmsNotConfigured, FirmsServiceError) as exc:
        message = str(exc)
    except Exception:
        message = "Fire-detection service failed unexpectedly."
    else:
        return {
            "status": "success",
            "data_mode": "live",
            "boundary_status": "verified",
            "detections": data,
        }
    return JSONResponse(
        status_code=503,
        content={
            "data_mode": "unavailable",
            "boundary_status": "unverified",
            "error": message,
            "detections": [],
        },
    )




def _estimate_elevation(lat, lon):
    return max(0.0, min(3500.0, 120.0 + (lat - 36.0) * 520.0 + (lon - 50.0) * 18.0))


def _run_belt_scan(mode, threshold, bbox):
    # Build the list of forest bboxes to scan. In belt mode we scan each
    # verified Hyrcanian region (avoids open water / non-forest areas).
    if mode == "viewport" and bbox and all(v not in (0, 0.0, None) for v in bbox):
        try:
            min_lat, min_lon, max_lat, max_lon = [float(x) for x in bbox]
            region_bboxes = [("viewport", (min_lat, min_lon, max_lat, max_lon))]
        except Exception:
            region_bboxes = []
    else:
        region_bboxes = [(rid, cfg["bbox"]) for rid, cfg in REGIONS_CONFIG.items()]

    if not region_bboxes:
        region_bboxes = [("belt", (36.0, 48.5, 38.5, 56.0))]

    # Collect FIRMS active fires for each bbox.
    fire_points = []
    for _rid, (min_lat, min_lon, max_lat, max_lon) in region_bboxes:
        try:
            fire_points.extend(
                get_firms_detections_for_bbox(min_lat, min_lon, max_lat, max_lon, 1)
            )
        except Exception:
            continue

    zones = []
    for region_id, (min_lat, min_lon, max_lat, max_lon) in region_bboxes:
        min_lat = max(-90.0, min(90.0, float(min_lat)))
        max_lat = max(-90.0, min(90.0, float(max_lat)))
        min_lon = max(-180.0, min(180.0, float(min_lon)))
        max_lon = max(-180.0, min(180.0, float(max_lon)))
        if min_lat > max_lat:
            min_lat, max_lat = max_lat, min_lat
        if min_lon > max_lon:
            min_lon, max_lon = max_lon, min_lon

        lat_step = max(0.03, (max_lat - min_lat) / 6.0)
        lon_step = max(0.04, (max_lon - min_lon) / 6.0)

        lat = min_lat + lat_step / 2.0
        while lat < max_lat:
            lon = min_lon + lon_step / 2.0
            while lon < max_lon:
                elev = _estimate_elevation(lat, lon)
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
                    if f_eco >= 0.75:
                        level = "Critical"
                    elif f_eco >= 0.55:
                        level = "High"
                    else:
                        level = "Moderate"
                    cell_area = abs(lat_step * 111.0 * (lon_step * 111.0 * __import__("math").cos(__import__("math").radians(lat))))
                    zones.append({
                        "id": f"{region_id}-{len(zones) + 1:02d}",
                        "region": region_id,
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
    zones = zones[:60]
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


@app.get("/api/v1/belt-scan")
async def belt_scan(
    mode: str,
    threshold: float = 0.34,
    min_lat: float = 0,
    max_lat: float = 0,
    min_lon: float = 0,
    max_lon: float = 0,
):
    if mode == "viewport" and min_lat and max_lat and min_lon and max_lon:
        bbox = (min_lat, min_lon, max_lat, max_lon)
    else:
        bbox = (36.0, 48.5, 38.5, 56.0)
    result = await run_in_threadpool(run_belt_scan, mode, threshold, bbox)
    return result


@app.get("/api/v1/ecophys-layers")
async def ecophys_layers(lat: float, lon: float, elevation: float = 450.0):
    result = await run_in_threadpool(compute_ecophys_layers, lat, lon, elevation)
    return result

if __name__ == "__main__":
    import sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)



@app.get("/scan")
async def scan():
    return {"status": "success"}

