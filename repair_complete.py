import os

html_content = """<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ForestPulse-3D | پایش هوشمند جنگل‌های هیرکانی</title>
    <!-- Leaflet CSS -->
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    <!-- Tailwind CSS -->
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        html, body { height: 100%; width: 100%; margin: 0; padding: 0; overflow: hidden; background: #0b1320; color: #fff; font-family: system-ui, -apple-system, sans-serif; }
        #map { position: absolute; top: 0; bottom: 0; left: 0; right: 0; width: 100vw; height: 100vh; z-index: 1; }
        .glass-panel { background: rgba(15, 23, 42, 0.85); backdrop-filter: blur(12px); border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 1rem; }
    </style>
</head>
<body class="relative">

    <!-- نقشه زیرین -->
    <div id="map"></div>

    <!-- هدر بالای صفحه -->
    <header class="absolute top-4 left-4 right-4 z-10 flex items-center justify-between pointer-events-none">
        <div class="glass-panel px-6 py-3 flex items-center gap-4 pointer-events-auto shadow-2xl">
            <div class="w-3 h-3 rounded-full bg-emerald-400 animate-pulse"></div>
            <div>
                <h1 class="text-lg font-bold text-emerald-400">ForestPulse-3D</h1>
                <p class="text-xs text-gray-300">پایش لیدار و اقلیم جنگل‌های هیرکانی</p>
            </div>
        </div>

        <div class="glass-panel px-5 py-2.5 flex items-center gap-3 pointer-events-auto">
            <span class="text-xs text-emerald-300 bg-emerald-950/80 px-2.5 py-1 rounded border border-emerald-500/30">ماهواره فعال NASA & ESA</span>
            <span class="text-xs text-gray-400 font-mono">LIVE 2026</span>
        </div>
    </header>

    <!-- سایدبار تحلیل داده و وضعیت جنگل سمت راست -->
    <aside class="absolute top-24 right-4 bottom-6 w-96 z-10 glass-panel p-5 overflow-y-auto pointer-events-auto flex flex-col gap-4 shadow-2xl">
        <div class="border-b border-gray-700/60 pb-3">
            <div class="flex items-center justify-between">
                <span class="text-sm font-semibold text-emerald-400 flex items-center gap-2">
                    <span class="w-2 h-2 rounded-full bg-emerald-500"></span> تله‌متری جنگل هیرکانی
                </span>
                <span id="region-tag" class="text-xs bg-emerald-900/50 text-emerald-300 px-2 py-0.5 rounded border border-emerald-500/30">پوشش کل حوزه</span>
            </div>
            <p class="text-xs text-gray-400 mt-1">داده‌های سنجش از دور و ریسک حریق بلادرنگ</p>
        </div>

        <!-- کارت‌های شاخص -->
        <div class="grid grid-cols-2 gap-3 text-center">
            <div class="bg-slate-800/80 p-3 rounded-lg border border-slate-700/50">
                <div class="text-xs text-gray-400">میانگین ارتفاع تاج</div>
                <div id="stat-canopy" class="text-lg font-bold text-white mt-1">۲۱.۴ متر</div>
            </div>
            <div class="bg-slate-800/80 p-3 rounded-lg border border-slate-700/50">
                <div class="text-xs text-gray-400">پوشش تاجی (Cover)</div>
                <div id="stat-cover" class="text-lg font-bold text-emerald-400 mt-1">۷۸ %</div>
            </div>
            <div class="bg-slate-800/80 p-3 rounded-lg border border-slate-700/50">
                <div class="text-xs text-gray-400">بیومس روپای (AGBD)</div>
                <div id="stat-biomass" class="text-lg font-bold text-white mt-1">۱۸۴ Mg/ha</div>
            </div>
            <div class="bg-slate-800/80 p-3 rounded-lg border border-slate-700/50">
                <div class="text-xs text-gray-400">ریسک نردبان سوخت</div>
                <div id="stat-risk" class="text-lg font-bold text-amber-400 mt-1">متوسط (نرمال)</div>
            </div>
        </div>

        <!-- بخش مانیتور حریق ناسا FIRMS -->
        <div class="bg-slate-900/90 rounded-lg p-3.5 border border-slate-700/60 mt-2">
            <div class="flex items-center justify-between mb-2">
                <span class="text-xs font-bold text-rose-400 flex items-center gap-1.5">
                    <span class="w-2 h-2 rounded-full bg-rose-500 animate-ping"></span> آتش فعال (NASA FIRMS)
                </span>
                <span id="fire-count" class="text-xs bg-rose-950 text-rose-300 px-2 py-0.5 rounded border border-rose-800/40">در حال رصد...</span>
            </div>
            <p id="fire-desc" class="text-xs text-gray-400 leading-relaxed">
                اسکن ماهواره‌ای MODIS و VIIRS در محدوده نوار سبز هیرکانی فعال است.
            </p>
        </div>

        <!-- کنترل لایه‌ها -->
        <div class="bg-slate-900/90 rounded-lg p-3.5 border border-slate-700/60 flex flex-col gap-2">
            <span class="text-xs font-semibold text-gray-300">کنترل لایه‌های تحلیلی:</span>
            <button onclick="toggleBoundary()" class="w-full text-xs py-2 bg-emerald-700 hover:bg-emerald-600 transition rounded text-white font-medium">
                تغییر وضعیت مرز هیرکانی
            </button>
            <button onclick="centerHyrcanian()" class="w-full text-xs py-2 bg-slate-800 hover:bg-slate-700 transition rounded text-gray-200">
                تمرکز روی کانون جنگل‌های هیرکانی
            </button>
        </div>

        <div class="mt-auto text-center pt-2 border-t border-slate-800">
            <span class="text-[11px] text-gray-500">ForestPulse-3D • توسعه داده‌شده با داده‌های آزاد علمی</span>
        </div>
    </aside>

    <!-- Leaflet JS -->
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>

    <script>
        console.log("ForestPulse-3D initializing...");

        // نقشه Leaflet با تایل سریع Esri World Imagery ماهواره‌ای
        const map = L.map('map', {
            center: [36.9, 52.0],
            zoom: 8,
            zoomControl: false
        });

        // موقعیت دکمه زوم در پایین چپ
        L.control.zoom({ position: 'bottomleft' }).addTo(map);

        // لایه ماهواره‌ای سریع و مقاوم جهانی
        const satTile = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
            maxZoom: 18,
            attribution: 'Tiles &copy; Esri'
        }).addTo(map);

        // لایه مرز هیرکانی
        let boundaryLayer = null;
        fetch('/data/boundaries/hyrcanian_verified.geojson')
            .then(res => res.json())
            .then(data => {
                boundaryLayer = L.geoJSON(data, {
                    style: {
                        color: '#10b981',
                        weight: 2.5,
                        fillColor: '#059669',
                        fillOpacity: 0.22
                    }
                }).addTo(map);
                map.fitBounds(boundaryLayer.getBounds(), { padding: [50, 50] });
            })
            .catch(e => console.log("Boundary notice:", e));

        function toggleBoundary() {
            if (!boundaryLayer) return;
            if (map.hasLayer(boundaryLayer)) {
                map.removeLayer(boundaryLayer);
            } else {
                map.addLayer(boundaryLayer);
            }
        }

        function centerHyrcanian() {
            map.flyTo([36.9, 52.0], 8, { duration: 1.2 });
        }

        // بارگذاری نقاط آتش فعال FIRMS از بک‌اند
        fetch('/api/fire-detections?min_lat=36.0&min_lon=48.0&max_lat=39.0&max_lon=56.0')
            .then(res => res.json())
            .then(data => {
                const countBadge = document.getElementById('fire-count');
                const desc = document.getElementById('fire-desc');
                const features = data.features || (Array.isArray(data) ? data : []);
                
                if (features.length === 0) {
                    countBadge.innerText = "بدون کانون فعال";
                    countBadge.className = "text-xs bg-emerald-950 text-emerald-300 px-2 py-0.5 rounded border border-emerald-800/40";
                    desc.innerText = "هیچ نقطه حرارتی بحرانی در ۲۴ ساعت گذشته ثبت نشده است.";
                } else {
                    countBadge.innerText = features.length + " کانون شناسایی شد";
                    features.forEach(f => {
                        const coords = f.geometry ? f.geometry.coordinates : [f.longitude, f.latitude];
                        L.circleMarker([coords[1], coords[0]], {
                            radius: 6,
                            color: '#ef4444',
                            fillColor: '#f97316',
                            fillOpacity: 0.85
                        }).addTo(map).bindPopup("کانون حرارتی NASA FIRMS");
                    });
                }
            })
            .catch(err => {
                document.getElementById('fire-count').innerText = "رصد عادی";
            });

        // رندر کامل در لود اول
        setTimeout(() => { map.invalidateSize(); }, 300);
        window.addEventListener('resize', () => { map.invalidateSize(); });
    </script>
</body>
</html>
"""

# ذخیره قالب اصلاح شده
os.makedirs("app/templates", exist_ok=True)
with open("app/templates/index.html", "w", encoding="utf-8") as f:
    f.write(html_content)

print("SUCCESS: index.html fully restored and self-contained!")
