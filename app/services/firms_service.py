import csv
import hashlib
import io
import json
import math
import os
import re
import threading
import time
from pathlib import Path
from typing import Any

import httpx
import rasterio
from shapely.geometry import Point, shape
from shapely.errors import GEOSException


FIRMS_API_BASE = "https://firms.modaps.eosdis.nasa.gov/api/area/csv"
DEFAULT_SOURCES = ("VIIRS_NOAA21_NRT", "VIIRS_NOAA20_NRT")
CACHE_TTL_SECONDS = 60
WORLDCOVER_TILE_BASE = (
    "https://esa-worldcover.s3.eu-central-1.amazonaws.com/"
    "v200/2021/map/ESA_WorldCover_10m_2021_v200_{tile}_Map.tif"
)


class FirmsNotConfigured(Exception):
    pass


class FirmsServiceError(Exception):
    pass


_cache: dict[tuple[Any, ...], tuple[float, list[dict[str, Any]]]] = {}
_cache_lock = threading.Lock()


def _read_boundaries() -> tuple[dict[str, Any], tuple[str, str]]:
    configured_path = os.getenv("FOREST_BOUNDARY_GEOJSON", "").strip()
    if not configured_path:
        raise FirmsNotConfigured("Forest boundary GeoJSON is not configured.")

    path = Path(configured_path).expanduser()
    if not path.is_absolute():
        path = Path.cwd() / path
    try:
        stat = path.stat()
        document = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        raise FirmsNotConfigured("Forest boundary GeoJSON could not be read.") from exc

    if os.getenv("FOREST_BOUNDARY_VERIFIED", "").strip().lower() not in {"1", "true", "yes"}:
        raise FirmsNotConfigured(
            "Forest boundary is not approved. Verify its source before setting FOREST_BOUNDARY_VERIFIED=true."
        )

    source = os.getenv("FOREST_BOUNDARY_SOURCE", "").strip()
    version = os.getenv("FOREST_BOUNDARY_VERSION", "").strip()
    if not source or not version:
        raise FirmsNotConfigured("Forest boundary source and version must be configured.")

    if not isinstance(document, dict):
        raise FirmsNotConfigured("Forest boundary GeoJSON root must be an object.")
    if document.get("type") == "Feature":
        features = [document]
    elif document.get("type") == "FeatureCollection":
        features = document.get("features")
    else:
        raise FirmsNotConfigured("Forest boundary must be a GeoJSON Feature or FeatureCollection.")
    if not isinstance(features, list) or not features:
        raise FirmsNotConfigured("Forest boundary GeoJSON has no features.")

    geometries: dict[str, Any] = {}
    try:
        for feature in features:
            if not isinstance(feature, dict):
                raise FirmsNotConfigured("Forest boundary feature must be a GeoJSON object.")
            properties = feature.get("properties") or {}
            region_id = properties.get("region_id")
            geometry = shape(feature.get("geometry"))
            if not isinstance(region_id, str) or not region_id.strip():
                raise FirmsNotConfigured("Every forest polygon must have a region_id property.")
            if geometry.geom_type not in {"Polygon", "MultiPolygon"} or geometry.is_empty or not geometry.is_valid:
                raise FirmsNotConfigured(f"Invalid forest polygon for region '{region_id}'.")
            min_lon, min_lat, max_lon, max_lat = geometry.bounds
            if not (
                -180 <= min_lon < max_lon <= 180
                and -90 <= min_lat < max_lat <= 90
            ):
                raise FirmsNotConfigured(f"Forest polygon for region '{region_id}' is outside WGS84 bounds.")
            if region_id in geometries:
                raise FirmsNotConfigured(f"Duplicate forest polygon region_id '{region_id}'.")
            geometries[region_id] = geometry
    except (GEOSException, TypeError, ValueError) as exc:
        raise FirmsNotConfigured("Forest boundary contains invalid GeoJSON geometry.") from exc

    return geometries, (str(path.resolve()), f"{stat.st_mtime_ns}:{source}:{version}")


def get_boundary_status(region_id: str) -> str:
    try:
        geometries, _ = _read_boundaries()
    except FirmsNotConfigured:
        return "unverified"
    return "verified" if region_id in geometries else "unverified"


def _finite_number(value: str | None) -> float | None:
    if value is None or value.strip() == "":
        return None
    try:
        number = float(value)
    except ValueError:
        return None
    return number if math.isfinite(number) else None


def _parse_detections(
    csv_text: str,
    geometry: Any | None,
    source: str,
) -> list[dict[str, Any]]:
    reader = csv.DictReader(io.StringIO(csv_text))
    required = {"latitude", "longitude", "acq_date", "acq_time"}
    if not reader.fieldnames or not required.issubset({
        name.strip().lstrip("\ufeff").lower() for name in reader.fieldnames
    }):
        raise FirmsServiceError("NASA FIRMS returned an unexpected response.")

    detections = []
    for row in reader:
        normalized = {
            key.strip().lstrip("\ufeff").lower(): value
            for key, value in row.items() if key
        }
        latitude = _finite_number(normalized.get("latitude"))
        longitude = _finite_number(normalized.get("longitude"))
        if latitude is None or longitude is None:
            continue
        if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
            continue
        if geometry is not None and not geometry.covers(Point(longitude, latitude)):
            continue

        detection: dict[str, Any] = {
            "latitude": latitude,
            "longitude": longitude,
            "acq_date": (normalized.get("acq_date") or "").strip(),
            "acq_time": (normalized.get("acq_time") or "").strip(),
            "satellite": (normalized.get("satellite") or "").strip(),
            "instrument": (normalized.get("instrument") or "").strip(),
            "confidence": (normalized.get("confidence") or "").strip(),
            "source": source,
        }
        for field in ("frp", "bright_ti4", "bright_ti5", "scan", "track"):
            number = _finite_number(normalized.get(field))
            if number is not None:
                detection[field] = number
        detections.append(detection)
    return detections


def _configured_fire_sources() -> tuple[str, ...]:
    sources = tuple(
        source.strip()
        for source in os.getenv("FIRMS_SOURCES", ",".join(DEFAULT_SOURCES)).split(",")
        if source.strip()
    )
    allowed_sources = set(DEFAULT_SOURCES) | {"MODIS_NRT"}
    if not sources or any(source not in allowed_sources for source in sources):
        raise FirmsNotConfigured("FIRMS_SOURCES contains an unsupported source.")
    return sources


def _configured_day_range(days: int | None) -> int:
    if days is None:
        try:
            days = int(os.getenv("FIRMS_DAYS", "1"))
        except ValueError as exc:
            raise FirmsNotConfigured("FIRMS_DAYS must be an integer from 1 to 5.") from exc
    if not 1 <= days <= 5:
        raise FirmsNotConfigured("FIRMS day range must be from 1 to 5.")
    return days


def _request_firms_csv(
    api_key: str,
    bbox: str,
    days: int,
    sources: tuple[str, ...],
    geometry: Any | None = None,
) -> list[dict[str, Any]]:
    results = []
    try:
        with httpx.Client(timeout=20.0, follow_redirects=True) as client:
            for source in sources:
                url = f"{FIRMS_API_BASE}/{api_key}/{source}/{bbox}/{days}"
                response = client.get(url)
                if response.status_code == 400 and "invalid map_key" in response.text.lower():
                    raise FirmsNotConfigured(
                        "NASA FIRMS rejected the configured MAP_KEY; replace it with the latest emailed key."
                    )
                response.raise_for_status()
                results.extend(_parse_detections(response.text, geometry, source))
    except httpx.HTTPStatusError as exc:
        raise FirmsServiceError(f"NASA FIRMS returned HTTP {exc.response.status_code}.") from exc
    except httpx.RequestError as exc:
        raise FirmsServiceError("NASA FIRMS could not be reached.") from exc
    return results


def _worldcover_tile_name(latitude: float, longitude: float) -> str:
    latitude_origin = math.floor(latitude / 3) * 3
    longitude_origin = math.floor(longitude / 3) * 3
    lat_prefix = "N" if latitude_origin >= 0 else "S"
    lon_prefix = "E" if longitude_origin >= 0 else "W"
    return (
        f"{lat_prefix}{abs(latitude_origin):02d}"
        f"{lon_prefix}{abs(longitude_origin):03d}"
    )


def _filter_to_worldcover_tree_cover(
    detections: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for detection in detections:
        latitude = detection["latitude"]
        longitude = detection["longitude"]
        if not -60 <= latitude < 84:
            continue
        tile_name = _worldcover_tile_name(latitude, longitude)
        grouped.setdefault(tile_name, []).append(detection)

    filtered = []
    try:
        with rasterio.Env(
            GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
            CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif",
            GDAL_HTTP_MULTIRANGE="YES",
        ):
            for tile_name, tile_detections in grouped.items():
                url = WORLDCOVER_TILE_BASE.format(tile=tile_name)
                with rasterio.open(f"/vsicurl/{url}") as dataset:
                    coordinates = [
                        (item["longitude"], item["latitude"])
                        for item in tile_detections
                    ]
                    class_values = dataset.sample(coordinates)
                    for detection, sample in zip(tile_detections, class_values):
                        if len(sample) and int(sample[0]) == 10:
                            filtered.append(detection)
    except (rasterio.errors.RasterioError, OSError, ValueError) as exc:
        raise FirmsServiceError(
            "ESA WorldCover tree-cover data could not be read; fire detections were withheld."
        ) from exc
    return filtered


def get_firms_detections_for_bbox(
    min_lat: float,
    min_lon: float,
    max_lat: float,
    max_lon: float,
    days: int | None = None,
) -> list[dict[str, Any]]:
    api_key = os.getenv("FIRMS_MAP_KEY", "").strip()
    if not re.fullmatch(r"[A-Za-z0-9]{32}", api_key):
        raise FirmsNotConfigured("A valid NASA FIRMS MAP_KEY is not configured.")

    days = _configured_day_range(days)
    sources = _configured_fire_sources()
    bbox = ",".join(f"{coordinate:.5f}" for coordinate in (min_lon, min_lat, max_lon, max_lat))
    key_fingerprint = hashlib.sha256(api_key.encode("ascii")).hexdigest()
    cache_key = ("worldcover", bbox, days, sources, key_fingerprint)
    now = time.monotonic()
    with _cache_lock:
        cached = _cache.get(cache_key)
        if cached and now - cached[0] < CACHE_TTL_SECONDS:
            return [dict(item) for item in cached[1]]

    detections = _request_firms_csv(api_key, bbox, days, sources)
    tree_cover_detections = _filter_to_worldcover_tree_cover(detections)
    tree_cover_detections.sort(
        key=lambda item: (item["acq_date"], item["acq_time"]),
        reverse=True,
    )
    with _cache_lock:
        _cache[cache_key] = (time.monotonic(), tree_cover_detections)
    return [dict(item) for item in tree_cover_detections]


def get_firms_detections(region_id: str, days: int | None = None) -> list[dict[str, Any]]:
    api_key = os.getenv("FIRMS_MAP_KEY", "").strip()
    if not re.fullmatch(r"[A-Za-z0-9]{32}", api_key):
        raise FirmsNotConfigured("A valid NASA FIRMS MAP_KEY is not configured.")

    geometries, boundary_fingerprint = _read_boundaries()
    geometry = geometries.get(region_id)
    if geometry is None:
        raise FirmsNotConfigured(f"No verified forest polygon is configured for region '{region_id}'.")

    days = _configured_day_range(days)
    sources = _configured_fire_sources()

    key_fingerprint = hashlib.sha256(api_key.encode("ascii")).hexdigest()
    cache_key = (region_id, boundary_fingerprint, days, sources, key_fingerprint)
    now = time.monotonic()
    with _cache_lock:
        cached = _cache.get(cache_key)
        if cached and now - cached[0] < CACHE_TTL_SECONDS:
            return [dict(item) for item in cached[1]]

    min_lon, min_lat, max_lon, max_lat = geometry.bounds
    bbox = ",".join(f"{coordinate:.6f}" for coordinate in (min_lon, min_lat, max_lon, max_lat))
    results = _request_firms_csv(api_key, bbox, days, sources, geometry)
    results.sort(key=lambda item: (item["acq_date"], item["acq_time"]), reverse=True)
    with _cache_lock:
        _cache[cache_key] = (time.monotonic(), results)
    return [dict(item) for item in results]
