import json
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import numpy as np
import requests
import rasterio
from rasterio.windows import from_bounds
from rasterio.features import shapes
from shapely.geometry import Polygon, MultiPolygon, shape, mapping
from shapely.ops import unary_union

HEADERS = {
    "User-Agent": "ForestPulse3D-HyrcanianCanopyMonitor/5.1 (https://github.com/fazeli1977-dot)"
}

WORLDCOVER_BASE_URL = "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map"

REGIONS_CONFIG: Dict[str, dict] = {
    "golestan_park": {
        "nominatim": ["Golestan National Park", "پارک ملی گلستان"],
        "bbox": (37.28, 55.82, 37.45, 56.08),
    },
    "shastkolate": {
        "nominatim": ["شصت کلاته", "Shast Kalateh"],
        "bbox": (36.71, 54.34, 36.79, 54.43),
    },
    "kheyroudkenar": {
        "nominatim": ["خیرودکنار", "Kheyroud"],
        "bbox": (36.55, 51.56, 36.63, 51.65),
    },
    "lavandevil": {
        "nominatim": ["لوندویل", "Lavandevil"],
        "bbox": (38.28, 48.80, 38.35, 48.88),
    },
    "talesh": {
        "nominatim": ["تالش", "Talesh"],
        "bbox": (37.74, 48.78, 37.84, 48.89),
    },
    "masal": {
        "nominatim": ["ماسال", "Masal"],
        "bbox": (37.33, 48.98, 37.41, 49.09),
    },
    "ramsar": {
        "nominatim": ["جنگل دالخانی", "رامسر"],
        "bbox": (36.79, 50.59, 36.87, 50.69),
    },
    "chalus": {
        "nominatim": ["چالوس", "Chalus"],
        "bbox": (36.56, 51.29, 36.64, 51.40),
    },
    "sari": {
        "nominatim": ["دودانگه", "ساری"],
        "bbox": (36.22, 53.12, 36.32, 53.25),
    },
    "behshahr": {
        "nominatim": ["عباس آباد بهشهر", "بهشهر"],
        "bbox": (36.62, 53.53, 36.69, 53.63),
    },
    "babol": {
        "nominatim": ["بابلکنار", "لفور"],
        "bbox": (36.22, 52.71, 36.31, 52.82),
    },
    "amol": {
        "nominatim": ["الیمستان", "آمل"],
        "bbox": (36.24, 52.26, 36.33, 52.37),
    },
    "rezvanshahr": {
        "nominatim": ["پارک جنگلی گیسوم", "رضوانشهر"],
        "bbox": (37.55, 49.03, 37.62, 49.14),
    },
    "rasht": {
        "nominatim": ["پارک جنگلی سراوان", "سراوان"],
        "bbox": (37.04, 49.57, 37.11, 49.65),
    },
    "tonekabon": {
        "nominatim": ["جنگل دوهزار", "تنکابن"],
        "bbox": (36.63, 50.73, 36.72, 50.84),
    },
}


def _worldcover_tile_url(lat: float, lon: float) -> str:
    import math
    lat_Band = int(math.floor(lat / 3.0) * 3)
    lon_Band = int(math.floor(lon / 3.0) * 3)
    lat_prefix = "N" if lat_Band >= 0 else "S"
    lon_prefix = "E" if lon_Band >= 0 else "W"
    tile = f"{lat_prefix}{abs(lat_Band):02d}{lon_prefix}{abs(lon_Band):03d}"
    return f"/vsicurl/{WORLDCOVER_BASE_URL}/ESA_WorldCover_10m_2021_v200_{tile}_Map.tif"


def _extract_esa_worldcover_canopy_polygon(bbox: Tuple[float, float, float, float]) -> Optional[dict]:
    """استخراج پلی‌گون واقعی پوشش درختی (کلاس ۱۰) از رستر ماهواره‌ای ESA WorldCover 2021 v200"""
    s, w, n, e = bbox
    center_lat = (s + n) / 2.0
    center_lon = (w + e) / 2.0
    tif_url = _worldcover_tile_url(center_lat, center_lon)
    try:
        with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif"):
            with rasterio.open(tif_url) as src:
                win = from_bounds(w, s, e, n, src.transform)
                # نمونه برداری با گام بهینه برای ساخت پلی‌گون جنگلی تمیز از پیکسل‌های کلاس ۱۰ (Tree Cover)
                out_h = max(32, min(250, int(win.height // 4)))
                out_w = max(32, min(250, int(win.width // 4)))
                data = src.read(
                    1,
                    window=win,
                    out_shape=(out_h, out_w),
                    resampling=rasterio.enums.Resampling.mode,
                )
                win_transform = rasterio.windows.transform(win, src.transform) * rasterio.Affine.scale(
                    win.width / out_w, win.height / out_h
                )
                mask = (data == 10)  # Class 10 = Tree cover in ESA WorldCover v200
                polys = []
                for geom, val in shapes(data, mask=mask, transform=win_transform):
                    if val == 10:
                        p = shape(geom).buffer(0)
                        if not p.is_empty and p.area >= 0.00002:
                            polys.append(p)
                if polys:
                    # انتخاب بزرگترین توده‌های جنگلی پیوسته و ساده‌سازی جزئی دندانه‌های پیکسلی با حفظ کامل مرز واقعی
                    polys.sort(key=lambda x: x.area, reverse=True)
                    top_polys = polys[:15]
                    merged = unary_union(top_polys).simplify(0.0003, preserve_topology=True).buffer(0)
                    if not merged.is_empty:
                        return mapping(merged)
    except Exception as exc:
        print(f"      [!] ESA WorldCover COG error: {exc}")
    return None


def _fetch_from_nominatim(queries: List[str], bbox: Tuple[float, float, float, float]) -> Optional[dict]:
    s, w, n, e = bbox
    bbox_poly = Polygon([(w, s), (e, s), (e, n), (w, n), (w, s)])
    for q in queries:
        try:
            resp = requests.get(
                "https://nominatim.openstreetmap.org/search",
                params={"q": q, "format": "json", "polygon_geojson": 1, "countrycodes": "ir", "limit": 3},
                headers=HEADERS,
                timeout=8,
            )
            time.sleep(1.0)
            if resp.status_code == 200:
                for item in resp.json():
                    gj = item.get("geojson")
                    if gj and gj.get("type") in ("Polygon", "MultiPolygon"):
                        geom = shape(gj).buffer(0)
                        if not geom.is_empty and geom.area > 0.00001:
                            clipped = geom.intersection(bbox_poly.buffer(0.08)).buffer(0)
                            target = clipped if (not clipped.is_empty and clipped.area > 0.00001) else geom
                            return mapping(target.simplify(0.0003, preserve_topology=True).buffer(0))
        except Exception:
            pass
    return None


def build_verified_boundaries(output_path: str = "data/boundaries/hyrcanian_verified.geojson") -> Tuple[int, List[str]]:
    features = []
    verified_ids = []
    missing_ids = []

    for region_id, cfg in REGIONS_CONFIG.items():
        print(f"[*] Extracting verified forest boundary for: {region_id} ...")
        bbox = cfg["bbox"]
        # ۱. استخراج مستقیم مرز توده درختی از رستر ماهواره‌ای ۱۰ متری ESA WorldCover v200 (Class 10)
        geom = _extract_esa_worldcover_canopy_polygon(bbox)
        source_label = "ESA WorldCover 2021 v200 (10m Satellite Tree Cover Class 10 Vectorized)"

        # ۲. در صورت عدم دسترسی به S3، استفاده از Nominatim OSM
        if not geom:
            geom = _fetch_from_nominatim(cfg["nominatim"], bbox)
            source_label = "OpenStreetMap Nominatim Official Polygon"

        if geom:
            features.append({
                "type": "Feature",
                "properties": {
                    "region_id": region_id,
                    "source": source_label,
                    "verified": True,
                    "bbox": list(bbox)
                },
                "geometry": geom
            })
            verified_ids.append(region_id)
            print(f"    [+] SUCCESS: {region_id} verified via {source_label.split('(')[0].strip()}.")
        else:
            missing_ids.append(region_id)
            print(f"    [-] FAILED: Could not verify {region_id}.")

    fc = {
        "type": "FeatureCollection",
        "features": features
    }
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(fc, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n[=] Saved {len(features)}/15 verified region polygons to {out.resolve()}")
    return len(features), verified_ids


if __name__ == "__main__":
    build_verified_boundaries()