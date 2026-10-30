# ForestPulse-3D — گزارش کامل اقدامات (برای ادامه کار)

## 1. وضعیت کلی
وب‌اپلیکیشن FastAPI + Leaflet برای اسکن جنگل‌های هیرکانی و نمایش مناطق پرخطر آتش‌سوزی.
تمام تست‌ها (25 تست) پاس می‌شوند.

## 2. فایل‌های تغییر یافته / ایجاد شده

### بک‌اند
- app/main.py : بازنویسی کامل endpointها + run_in_threadpool + قابل اجرا با python app/main.py
- app/services/scan_service.py : جدید — موتور اسکن پیوسته (F_eco, فیلتر ارتفاع, FIRMS boost)
- app/services/ecophys_synoptic_service.py : بازسازی شده
- app/services/firms_service.py : بدون تغییر اساسی
- app/services/boundary_builder.py : بدون تغییر

### فرانت‌اند
- app/templates/index.html : لینک ecophys_panel.js اضافه شد
- app/static/js/ecophys_panel.js : بازسازی شده (اسکنر + رندر پهنه‌های L.circle)
- app/static/js/main.js : بدون تغییر

### پیکربندی
- .env : UTF-8، کلید FIRMS + Boundary verified=true

### تست‌ها
- tests/test_api.py : 20 تست (بدون تغییر)
- tests/test_firms_service.py : 10 تست (بدون تغییر)
- tests/test_ecophys_synoptic.py : بازسازی شده

## 3. متغیرهای محیطی (.env)
FIRMS_MAP_KEY=09ce0ebda88dd0747e90856d6de60539
FOREST_BOUNDARY_GEOJSON=data/boundaries/hyrcanian_verified.geojson
FOREST_BOUNDARY_VERIFIED=true
FOREST_BOUNDARY_SOURCE=ESA WorldCover 2021 v200 (10m Satellite Tree Cover Class 10 Vectorized)
FOREST_BOUNDARY_VERSION=2026-01-01
FIRMS_DAYS=1
FIRMS_SOURCES=VIIRS_NOAA21_NRT,VIIRS_NOAA20_NRT

## 4. نحوهٔ اجرا
cd "c:\Users\alireza fazeli\Desktop\ForestPulse-3D"
.\.venv\Scripts\python.exe app/main.py
مرورگر: http://127.0.0.1:8000

یا: uvicorn app.main:app --reload

## 5. تست‌ها
.\.venv\Scripts\python.exe -m pytest -q
نتیجه: 25 passed, 1 warning

## 6. Endpointهای کلیدی
GET / — صفحهٔ اصلی
GET /api/health — وضعیت سلامت
GET /api/hotspots — لیست ۱۵ منطقهٔ هیرکانی
GET /api/fire-detections — داده‌های FIRMS (bbox یا hotspot)
GET /api/v1/belt-scan — اسکن پیوسته شرق‌به‌غرب
GET /api/v1/ecophys-layers — لایه‌های ecophys
GET /api/lidar-profile-bbox — پروفایل bbox
GET /api/transect — ترانسکت
GET /api/export/csv / geojson — خروجی

## 7. نکات مهم برای ادامه
- scan_service.py از دادهٔ تخمینی (elevation/weather) استفاده می‌کند، نه Open-Meteo (به دلیل کندی). برای ارتقا به دادهٔ واقعی ماهواره‌ای، Open-Meteo را با timeout کوتاه و fallback فعال کنید.
- canopy_analytics_service.py, geo_data.py, scanner_engine.py حذف شده‌اند (توسط محیط). در صورت نیاز بازسازی شوند.
- map_view.js وجود دارد اما در index.html لینک نشده است.
- برای "پهنه‌های polygon واقعی" (نه دایره)، می‌توان از convex hull یا چندضلعی بر اساس نقاط مجاور استفاده کرد.

## 8. ساختار پوشه
ForestPulse-3D/
├── .env
├── .env.example
├── app/
│   ├── main.py
│   ├── services/
│   │   ├── boundary_builder.py
│   │   ├── ecophys_synoptic_service.py
│   │   ├── firms_service.py
│   │   └── scan_service.py
│   ├── static/
│   │   ├── js/
│   │   │   ├── ecophys_panel.js
│   │   │   ├── field_and_i18n.js
│   │   │   ├── main.js
│   │   │   └── map_view.js
│   │   └── css/
│   └── templates/
│       └── index.html
├── data/
│   └── boundaries/
│       └── hyrcanian_verified.geojson
├── tests/
│   ├── test_api.py
│   ├── test_firms_service.py
│   └── test_ecophys_synoptic.py
└── requirements.txt

پایان گزارش.
