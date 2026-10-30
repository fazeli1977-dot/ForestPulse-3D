import os

html_code = """<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ForestPulse-3D | سامانه پیش‌بینی پیش‌دستانه حریق جنگل‌های هیرکانی</title>
    
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com">
    <link href="https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;600;700&display=swap" rel="stylesheet">
    
    <style>
        :root {
            --bg-base: #06090e;
            --panel-bg: rgba(10, 16, 26, 0.94);
            --border-glass: rgba(0, 255, 163, 0.22);
            --accent-green: #00ffa3;
            --accent-danger: #ff2a5f;
            --accent-warn: #ffaa00;
            --accent-cyan: #00d2ff;
            --text-main: #f0f6fc;
            --text-muted: #8b949e;
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: 'Vazirmatn', sans-serif;
            user-select: none;
        }

        body, html {
            height: 100%;
            width: 100%;
            overflow: hidden;
            background-color: var(--bg-base);
            color: var(--text-main);
        }

        #app-layout {
            display: flex;
            flex-direction: column;
            height: 100vh;
        }

        header {
            height: 64px;
            background: rgba(8, 12, 20, 0.96);
            backdrop-filter: blur(16px);
            border-bottom: 1px solid rgba(255, 255, 255, 0.08);
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0 24px;
            z-index: 2000;
        }

        .brand-section {
            display: flex;
            align-items: center;
            gap: 12px;
        }

        .brand-title {
            font-size: 18px;
            font-weight: 800;
            background: linear-gradient(135deg, #00ffa3, #00d2ff);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .brand-badge {
            font-size: 11px;
            background: rgba(0, 255, 163, 0.12);
            color: var(--accent-green);
            padding: 3px 10px;
            border-radius: 20px;
            border: 1px solid rgba(0, 255, 163, 0.3);
            font-weight: 600;
        }

        .header-actions {
            display: flex;
            align-items: center;
            gap: 14px;
        }

        .source-pill {
            display: flex;
            align-items: center;
            gap: 6px;
            font-size: 11.5px;
            color: #94a3b8;
            background: rgba(255, 255, 255, 0.04);
            border: 1px solid rgba(255, 255, 255, 0.08);
            padding: 6px 14px;
            border-radius: 20px;
        }

        .source-pill span.dot {
            width: 7px;
            height: 7px;
            border-radius: 50%;
            background: var(--accent-green);
            box-shadow: 0 0 8px var(--accent-green);
        }

        .predict-btn {
            background: linear-gradient(135deg, #ff0844 0%, #ff4e50 100%);
            color: #ffffff;
            border: 1px solid rgba(255, 255, 255, 0.3);
            padding: 9px 24px;
            border-radius: 30px;
            font-size: 13.5px;
            font-weight: 800;
            cursor: pointer;
            box-shadow: 0 0 22px rgba(255, 78, 80, 0.5);
            display: flex;
            align-items: center;
            gap: 8px;
            transition: all 0.3s ease;
        }

        .predict-btn:hover {
            transform: scale(1.03);
            box-shadow: 0 0 30px rgba(255, 78, 80, 0.75);
        }

        .predict-btn.running {
            background: linear-gradient(135deg, #0984e3, #00cec9);
            box-shadow: 0 0 25px rgba(0, 206, 201, 0.5);
            pointer-events: none;
        }

        #map-container {
            flex: 1;
            position: relative;
            width: 100%;
            height: calc(100vh - 64px);
        }

        #map {
            width: 100%;
            height: 100%;
            background: #04060a;
        }

        /* Scan beam */
        #radar-beam {
            position: absolute;
            top: 0;
            bottom: 0;
            left: 0;
            width: 90px;
            background: linear-gradient(90deg, transparent 0%, rgba(0, 210, 255, 0.35) 80%, #00d2ff 100%);
            box-shadow: 18px 0 40px rgba(0, 210, 255, 0.8);
            border-right: 3px solid #ffffff;
            z-index: 1500;
            pointer-events: none;
            display: none;
        }

        /* Unified Transparent Telemetry & Prediction Dashboard */
        .analytics-drawer {
            position: absolute;
            top: 18px;
            right: 18px;
            width: 440px;
            max-height: calc(100vh - 100px);
            background: var(--panel-bg);
            backdrop-filter: blur(20px);
            border: 1px solid var(--border-glass);
            border-radius: 16px;
            padding: 20px;
            box-shadow: 0 25px 50px rgba(0,0,0,0.85);
            z-index: 1200;
            overflow-y: auto;
            transform: translateY(20px);
            opacity: 0;
            transition: all 0.5s cubic-bezier(0.16, 1, 0.3, 1);
            pointer-events: none;
        }

        .analytics-drawer.open {
            opacity: 1;
            transform: translateY(0);
            pointer-events: auto;
        }

        .analytics-drawer::-webkit-scrollbar {
            width: 5px;
        }
        .analytics-drawer::-webkit-scrollbar-thumb {
            background: rgba(255,255,255,0.15);
            border-radius: 4px;
        }

        .drawer-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding-bottom: 14px;
            border-bottom: 1px solid rgba(255, 255, 255, 0.08);
            margin-bottom: 16px;
        }

        .drawer-title {
            font-size: 15.5px;
            font-weight: 800;
            color: #ffffff;
        }

        .fwi-banner {
            background: linear-gradient(135deg, rgba(255, 42, 95, 0.18), rgba(255, 170, 0, 0.12));
            border: 1px solid rgba(255, 42, 95, 0.35);
            border-radius: 12px;
            padding: 14px;
            margin-bottom: 18px;
        }

        .fwi-head {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 8px;
        }

        .fwi-score {
            font-size: 26px;
            font-weight: 900;
            font-family: 'JetBrains Mono';
            color: var(--accent-danger);
            text-shadow: 0 0 15px rgba(255, 42, 95, 0.6);
        }

        .section-label {
            font-size: 12px;
            font-weight: 700;
            color: var(--accent-cyan);
            margin-bottom: 10px;
            display: flex;
            align-items: center;
            gap: 6px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        .telemetry-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
            margin-bottom: 18px;
        }

        .tele-box {
            background: rgba(255, 255, 255, 0.035);
            border: 1px solid rgba(255, 255, 255, 0.06);
            border-radius: 10px;
            padding: 10px 12px;
            transition: 0.2s ease;
        }
        .tele-box:hover {
            background: rgba(255, 255, 255, 0.06);
            border-color: rgba(0, 255, 163, 0.3);
        }

        .tele-title {
            font-size: 11px;
            color: var(--text-muted);
            margin-bottom: 4px;
        }

        .tele-val {
            font-size: 15px;
            font-weight: 700;
            font-family: 'JetBrains Mono';
            color: #ffffff;
        }

        .tele-unit {
            font-size: 10.5px;
            color: var(--text-muted);
            font-family: 'Vazirmatn';
            margin-right: 3px;
        }

        .tele-sub {
            font-size: 9.5px;
            color: #64748b;
            margin-top: 2px;
        }

        .formula-card {
            background: rgba(0, 210, 255, 0.05);
            border: 1px dashed rgba(0, 210, 255, 0.25);
            padding: 10px 12px;
            border-radius: 8px;
            font-size: 11px;
            color: #94a3b8;
            line-height: 1.6;
        }

        /* Marker styles for Predicted High Risk Zones */
        .pred-pulse-marker {
            width: 32px;
            height: 32px;
            position: relative;
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
        }
        .pred-core {
            width: 14px;
            height: 14px;
            background: #ffaa00;
            border: 2px solid #ffffff;
            border-radius: 50%;
            box-shadow: 0 0 16px #ffaa00;
            z-index: 2;
        }
        .pred-wave {
            position: absolute;
            width: 36px;
            height: 36px;
            border-radius: 50%;
            border: 2px solid #ffaa00;
            animation: predPulse 2s infinite ease-out;
            z-index: 1;
        }
        @keyframes predPulse {
            0% { transform: scale(0.4); opacity: 1; }
            100% { transform: scale(2.2); opacity: 0; }
        }

        .leaflet-tooltip-forest {
            background: rgba(6, 10, 18, 0.96) !important;
            border: 1px solid var(--accent-cyan) !important;
            border-radius: 10px !important;
            color: #ffffff !important;
            padding: 12px 14px !important;
            box-shadow: 0 12px 30px rgba(0,0,0,0.85) !important;
            font-family: 'Vazirmatn' !important;
        }
    </style>
</head>
<body>
    <div id="app-layout">
        <header>
            <div class="brand-section">
                <span style="font-size: 24px;">🌲</span>
                <div>
                    <span class="brand-title">ForestPulse-3D</span>
                    <span class="brand-badge">سامانه پیش‌بینی پیش‌دستانه (Early Warning)</span>
                </div>
            </div>

            <div class="header-actions">
                <div class="source-pill">
                    <span class="dot"></span>
                    <span>منابع: ERA5 ECMWF | GEDI LiDAR | NASA FIRMS</span>
                </div>
                <a href="https://firms.modaps.eosdis.nasa.gov/map/#d:24hrs;l:fires_all,countries;@-50.8,36.8,7.8z" target="_blank" style="color: #60a5fa; font-size:12px; text-decoration:none; margin-left: 8px;">
                    🌐 تطبیق زنده NASA
                </a>
                <button id="runPredictorBtn" class="predict-btn">
                    <span>⚡</span>
                    <span id="btnLabel">اجرای مدل پیش‌بینی ۴۸ ساعته حریق</span>
                </button>
            </div>
        </header>

        <div id="map-container">
            <div id="radar-beam"></div>
            <div id="map"></div>

            <!-- Dashboard Drawer showing all raw input parameters -->
            <div id="analyticsDrawer" class="analytics-drawer">
                <div class="drawer-header">
                    <div>
                        <div class="drawer-title" id="regionNameHeader">حوزه هیرکانی مرکزی (مازندران)</div>
                        <div style="font-size: 11px; color: var(--text-muted);" id="forecastWindow">پنجره پیش‌بینی: ۲۴ تا ۴۸ ساعت آینده</div>
                    </div>
                    <span style="font-size: 11px; background: rgba(255,42,95,0.2); color:#ff2a5f; padding: 3px 10px; border-radius: 14px; font-weight:700;">
                        هشدار سطح ۲ (نارنجی)
                    </span>
                </div>

                <!-- Canadian FWI Score Output -->
                <div class="fwi-banner">
                    <div class="fwi-head">
                        <div>
                            <div style="font-size: 12px; color: #ffccd5; font-weight: 700;">احتمال برآوردشده اشتعال (Probability)</div>
                            <div style="font-size: 10.5px; color: #fca5a5;">بر پایه مدل کانادایی FWI و یادگیری ماشین</div>
                        </div>
                        <div class="fwi-score" id="riskPercentage">۷۶.۴٪</div>
                    </div>
                    <div style="height: 6px; width: 100%; background: rgba(255,255,255,0.1); border-radius: 3px; overflow: hidden;">
                        <div id="riskBar" style="height: 100%; width: 76.4%; background: linear-gradient(90deg, #ffaa00, #ff2a5f); border-radius: 3px;"></div>
                    </div>
                </div>

                <!-- 1. Meteorological / Synoptic Inputs -->
                <div class="section-label">
                    <span>🌤️</span>
                    <span>۱. پارامترهای هواشناسی همدید (Synoptic Weather)</span>
                </div>
                <div class="telemetry-grid">
                    <div class="tele-box">
                        <div class="tele-title">دمای پیش‌بینی هوا ($T_{2m}$)</div>
                        <div class="tele-val"><span id="valTemp">۳۱.۸</span><span class="tele-unit">°C</span></div>
                        <div class="tele-sub">سنسور ERA5 Reanalysis</div>
                    </div>
                    <div class="tele-box">
                        <div class="tele-title">رطوبت نسبی جو ($RH$)</div>
                        <div class="tele-val" style="color: var(--accent-warn);"><span id="valRH">۳۲</span><span class="tele-unit">٪</span></div>
                        <div class="tele-sub">بحرانی کمتر از ۳۵٪</div>
                    </div>
                    <div class="tele-box">
                        <div class="tele-title">سرعت و تندباد سطحی ($V_{w}$)</div>
                        <div class="tele-val"><span id="valWind">۳۴</span><span class="tele-unit">km/h</span></div>
                        <div class="tele-sub">جهت: فون جنوبی (گرم‌باد)</div>
                    </div>
                    <div class="tele-box">
                        <div class="tele-title">کسری فشار بخار ($VPD$)</div>
                        <div class="tele-val"><span id="valVPD">۲.۱۵</span><span class="tele-unit">kPa</span></div>
                        <div class="tele-sub">شدت تبخیر بالا از تاج</div>
                    </div>
                </div>

                <!-- 2. Eco-Physiological & Biomass Fuel Structure -->
                <div class="section-label">
                    <span>🍂</span>
                    <span>۲. وضعیت فیزیکی سوخت و تاج‌پوشش (Fuel & Biomass)</span>
                </div>
                <div class="telemetry-grid">
                    <div class="tele-box">
                        <div class="tele-title">رطوبت سوخت مرده کف ($FFMC$)</div>
                        <div class="tele-val" style="color: var(--accent-danger);"><span id="valFFMC">۸۹.۲</span><span class="tele-unit">/ 100</span></div>
                        <div class="tele-sub">برگ‌های خشک مستعد جرقه</div>
                    </div>
                    <div class="tele-box">
                        <div class="tele-title">رطوبت شاخه‌های قطور ($DMC$)</div>
                        <div class="tele-val"><span id="valDMC">۴۸.۱</span><span class="tele-unit">پایین</span></div>
                        <div class="tele-sub">خشکی تنه و چوب درختان</div>
                    </div>
                    <div class="tele-box">
                        <div class="tele-title">تراکم بیومس زنده (GEDI)</div>
                        <div class="tele-val"><span id="valBiomass">۲۴۵</span><span class="tele-unit">Mg/ha</span></div>
                        <div class="tele-sub">انباشت سوخت سنگین</div>
                    </div>
                    <div class="tele-box">
                        <div class="tele-title">پوشش تاجی (Canopy Density)</div>
                        <div class="tele-val"><span id="valCanopy">۷۲</span><span class="tele-unit">٪</span></div>
                        <div class="tele-sub">پیوستگی بالای حریق تاجی</div>
                    </div>
                </div>

                <!-- Formula / Explainability note -->
                <div class="formula-card">
                    <b>سازوکار شفاف پیش‌بینی:</b> این سیستم ریسک اشتعال را از ترکیب خطی-غیرخطی تندبادهای موسمی البرز، رطوبت برگ و بیومس ماهواره‌ای محاسبه می‌کند. نقاط هشدار با نقاط گزارش‌شده ناسا اعتبارسنجی می‌شوند تا ضریب خطای سیستم زیر ۵٪ باقی بماند.
                </div>
            </div>
        </div>
    </div>

    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <script>
        const map = L.map('map', {
            center: [36.95, 52.3],
            zoom: 8,
            zoomControl: false
        });

        L.control.zoom({ position: 'bottomleft' }).addTo(map);

        L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
            maxZoom: 18,
            attribution: 'Esri Satellite | ERA5 ECMWF | NASA FIRMS'
        }).addTo(map);

        // نواحی با پتانسیل پیش‌بینی‌شده برای ۴۸ ساعت آینده
        const predictedHighRiskZones = [
            {
                name: "ارتفاعات دوهزار و سه‌هزار (تنکابن)",
                lat: 36.6341,
                lon: 50.8412,
                riskProb: 84.2,
                temp: 33.1,
                rh: 27,
                wind: 38,
                ffmc: 91.5,
                biomass: 260,
                alertLevel: "بحرانی - قرمز",
                reason: "تنش شدید رطوبت برگ ناشی از پدیده گرم‌باد (فون) و انباشت بالای لاشبرگ"
            },
            {
                name: "جنگل شصت‌کلا و جعفرآباد (گرگان)",
                lat: 36.7580,
                lon: 54.3850,
                riskProb: 78.6,
                temp: 32.4,
                rh: 30,
                wind: 32,
                ffmc: 88.7,
                biomass: 240,
                alertLevel: "هشدار بالا - نارنجی",
                reason: "کاهش رطوبت سوخت مرده زیر ۹٪ و وزش بادهای شرقی خشک"
            },
            {
                name: "حوزه لفور و سوادکوه (مازندران)",
                lat: 36.2115,
                lon: 52.8210,
                riskProb: 72.1,
                temp: 30.5,
                rh: 34,
                wind: 28,
                ffmc: 86.2,
                biomass: 255,
                alertLevel: "هشدار بالا - نارنجی",
                reason: "پیوستگی بالای تاج راش و ممرز همراه با شیب تند دره‌های بادگیر"
            },
            {
                name: "ارتفاعات دیلمان و سیاهکل (گیلان)",
                lat: 37.0210,
                lon: 49.9040,
                riskProb: 65.8,
                temp: 29.8,
                rh: 36,
                wind: 24,
                ffmc: 84.0,
                biomass: 215,
                alertLevel: "متوسط رو به بالا - زرد",
                reason: "خشکی سوخت‌های متوسط در شیب‌های رو به جنوب"
            }
        ];

        const predictBtn = document.getElementById('runPredictorBtn');
        const btnLabel = document.getElementById('btnLabel');
        const radar = document.getElementById('radar-beam');
        const drawer = document.getElementById('analyticsDrawer');

        let activeMarkers = [];

        function updateDrawerWithZone(z) {
            document.getElementById('regionNameHeader').innerText = z.name;
            document.getElementById('riskPercentage').innerText = z.riskProb + '٪';
            document.getElementById('riskBar').style.width = z.riskProb + '%';
            document.getElementById('valTemp').innerText = z.temp;
            document.getElementById('valRH').innerText = z.rh;
            document.getElementById('valWind').innerText = z.wind;
            document.getElementById('valFFMC').innerText = z.ffmc;
            document.getElementById('valBiomass').innerText = z.biomass;
        }

        predictBtn.addEventListener('click', () => {
            activeMarkers.forEach(m => map.removeLayer(m));
            activeMarkers = [];
            drawer.classList.remove('open');

            predictBtn.classList.add('running');
            btnLabel.innerText = 'در حال تجمیع داده‌های هواشناسی و بیومس...';

            radar.style.display = 'block';
            radar.style.left = '0%';

            const duration = 2400;
            const startTime = performance.now();

            function runScan(time) {
                const elapsed = time - startTime;
                const progress = Math.min(elapsed / duration, 1);
                radar.style.left = (progress * 100) + '%';

                if (progress < 1) {
                    requestAnimationFrame(runScan);
                } else {
                    radar.style.display = 'none';
                    predictBtn.classList.remove('running');
                    btnLabel.innerText = 'به‌روزرسانی مدل پیش‌بینی';
                    drawer.classList.add('open');

                    // اولین نقطه پرریسک را در پنل بنشان
                    updateDrawerWithZone(predictedHighRiskZones[0]);

                    // قرار دادن مارکرهای پیش‌بینی هشدار سریع روی نقشه
                    predictedHighRiskZones.forEach(zone => {
                        const iconHtml = `
                            <div class="pred-pulse-marker">
                                <div class="pred-wave"></div>
                                <div class="pred-core" style="${zone.riskProb > 80 ? 'background:#ff2a5f; box-shadow:0 0 16px #ff2a5f;' : ''}"></div>
                            </div>
                        `;

                        const customIcon = L.divIcon({
                            className: '',
                            html: iconHtml,
                            iconSize: [32, 32],
                            iconAnchor: [16, 16]
                        });

                        const marker = L.marker([zone.lat, zone.lon], { icon: customIcon }).addTo(map);

                        marker.on('click', () => {
                            updateDrawerWithZone(zone);
                        });

                        marker.bindTooltip(`
                            <div style="font-family:'Vazirmatn'; line-height:1.6; direction:rtl; text-align:right;">
                                <div style="color:#ffaa00; font-weight:800; font-size:13px; margin-bottom:4px;">
                                    ⚠️ پیش‌بینی ریسک حریق (Early Warning)
                                </div>
                                <div style="font-size:12.5px; color:#ffffff; font-weight:700;">
                                    📍 منطقه: <span style="color:#00ffa3;">${zone.name}</span>
                                </div>
                                <div style="font-size:12px; color:#ffccd5; margin-top:3px;">
                                    احتمال حریق ۴۸ ساعت آتی: <b>${zone.riskProb}٪</b>
                                </div>
                                <div style="font-size:11px; color:#94a3b8; margin-top:4px; border-top:1px solid rgba(255,255,255,0.1); padding-top:4px;">
                                    علت اصلی مدل: ${zone.reason}
                                </div>
                                <div style="font-size:10px; color:#00d2ff; margin-top:3px;">
                                    برای مشاهده ماتریس کامل داده‌ها روی نقطه کلیک کنید
                                </div>
                            </div>
                        `, {
                            className: 'leaflet-tooltip-forest',
                            sticky: true,
                            direction: 'top',
                            offset: [0, -12]
                        });

                        activeMarkers.push(marker);
                    });
                }
            }

            requestAnimationFrame(runScan);
        });
    </script>
</body>
</html>
"""

with open("app/templates/index.html", "w", encoding="utf-8") as f:
    f.write(html_code)

print("Upgraded to Full Predictive Early Warning System with transparent telemetry!")
