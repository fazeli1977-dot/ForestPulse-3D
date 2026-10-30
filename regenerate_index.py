#!/usr/bin/env python3
"""Regenerate app/templates/index.html for ForestPulse-3D (strict UTF-8).
Run from the repository root: python regenerate_index.py
Or pass a project root: python regenerate_index.py /path/to/ForestPulse-3D
"""
from pathlib import Path
import sys

HTML = r'''<!doctype html>
<html lang="fa" dir="rtl">
<head>
  <meta charset="utf-8">
  <meta http-equiv="Content-Type" content="text/html; charset=utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="dark">
  <title>ForestPulse-3D | پایش جنگل‌های هیرکانی</title>
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" crossorigin="">
  <link rel="stylesheet" href="/static/css/phase2.css">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <style>
    :root { color-scheme:dark; font-family:'Vazirmatn',sans-serif; background:#0b1315; color:#e2e8f0; }
    * { box-sizing:border-box }
    body { margin:0; min-height:100vh; background:#0b1315; overflow:hidden }
    header { min-height:72px; display:flex; align-items:center; justify-content:space-between; gap:16px; padding:10px 20px; background:#091518; border-bottom:1px solid #14532d; position:relative; z-index:500 }
    .brand { display:flex; align-items:center; gap:12px }
    .logo { width:42px; height:42px; display:grid; place-items:center; border-radius:12px; background:linear-gradient(135deg,#059669,#22d3ee); color:#06251e; font-size:23px; font-weight:800 }
    h1 { margin:0; font-size:18px; color:#fff }
    .subtitle { margin:3px 0 0; font-size:12px; color:#94a3b8 }
    .controls { display:flex; align-items:center; gap:10px }
    label { color:#6ee7b7; font-size:13px }
    select,button { color:#e2e8f0; background:#111c20; border:1px solid #25634a; border-radius:9px; padding:9px 11px; font:inherit }
    button { cursor:pointer } button:hover,select:hover { border-color:#34d399 }
    #workspace { position:relative; height:calc(100vh - 72px); min-height:360px }
    #map { position:absolute; inset:0; background:#10191b }
    .panel { position:absolute; z-index:400; top:16px; right:16px; width:min(390px,calc(100vw - 32px)); max-height:calc(100% - 32px); overflow:auto; padding:16px; border:1px solid #166044; border-radius:16px; background:rgba(9,24,26,.94); box-shadow:0 14px 42px #0008; backdrop-filter:blur(8px) }
    .panel h2 { font-size:15px; margin:0 0 12px; color:#6ee7b7 }
    .status { padding:10px; margin-bottom:12px; border:1px solid #854d0e; border-radius:10px; background:#42200666; color:#fde68a; font-size:12px; line-height:1.8 }
    .metrics { display:grid; grid-template-columns:1fr 1fr; gap:9px }
    .metric { min-height:76px; padding:11px; background:#111c20; border:1px solid #263b3b; border-radius:11px }
    .metric-label { color:#94a3b8; font-size:12px }
    .metric-value { margin-top:5px; color:#6ee7b7; font-size:20px; font-weight:800 }
    .metric-value small { font-size:11px; color:#cbd5e1; font-weight:400 }
    .section { margin-top:12px; padding:12px; background:#111c20; border:1px solid #263b3b; border-radius:11px }
    .section h3 { margin:0 0 6px; font-size:13px }
    .section p { margin:0; font-size:12px; line-height:1.8; color:#aebdc4 }
    .leaflet-control-attribution { font-size:10px!important }
    @media(max-width:700px) { header { align-items:flex-start; flex-direction:column; padding:10px 14px } .controls { width:100%; flex-wrap:wrap } #workspace { height:calc(100vh - 120px) } .panel { top:auto; bottom:12px; right:12px; max-height:48%; } }
  </style>
</head>
<body>
  <header>
    <div class="brand"><div class="logo" aria-hidden="true">🌲</div><div><h1>ForestPulse-3D</h1><p class="subtitle">پایش ساختار تاج، بیومس و سوخت جنگل‌های هیرکانی</p></div></div>
    <div class="controls">
      <label for="hotspotSelect">منطقه جنگلی:</label>
      <select id="hotspotSelect" aria-label="انتخاب منطقه جنگلی">
        <option value="shastkolate">جنگل آموزشی شصت‌کلاته (گرگان)</option>
        <option value="kheyroudkenar">جنگل خیرودکنار (نوشهر)</option>
        <option value="golestan_park">پارک ملی گلستان</option>
        <option value="lavandevil">پناهگاه حیات‌وحش لوندویل</option>
        <option value="talesh">جنگل‌های تالش (گیلان)</option>
        <option value="masal">جنگل ماسال (گیلان)</option>
        <option value="ramsar">جنگل رامسر (مازندران)</option>
        <option value="chalus">جنگل چالوس (مازندران)</option>
        <option value="sari">جنگل ساری (مازندران)</option>
        <option value="behshahr">جنگل بهشهر (مازندران)</option>
        <option value="babol">جنگل بابل (مازندران)</option>
        <option value="amol">جنگل آمل (مازندران)</option>
        <option value="rezvanshahr">جنگل رضوانشهر (گیلان)</option>
        <option value="rasht">جنگل رشت (گیلان)</option>
        <option value="tonekabon">جنگل تنکابن (مازندران)</option>
      </select>
      <button id="btnRefreshData" type="button" title="بارگذاری مجدد" onclick="loadAllData()">↻ بارگذاری مجدد</button>
    </div>
  </header>
  <main id="workspace">
    <div id="map" role="application" aria-label="نقشه مناطق جنگلی شمال ایران"></div>
    <aside id="sideDrawer" class="panel" aria-label="پنل شاخص‌های جنگلی">
      <h2 id="metricsTitle">تحلیل توده‌جنگلی</h2>
      <div id="dataSourceNotice" class="status" role="status">داده‌های سنجش‌ازدور تا زمان پیکربندی منبع معتبر در دسترس نیستند. انتخاب منطقه، نقشه را به محدوده تقریبی آن می‌برد.</div>
      <div class="metrics">
        <div class="metric"><div class="metric-label" id="canopyMean">میانگین ارتفاع تاج</div><div class="metric-value" id="valCanopyHeight">-- <small id="meter">متر</small></div></div>
        <div class="metric"><div class="metric-label" id="canopyCover">پوشش تاجی</div><div class="metric-value" id="valCanopyCover">-- <small>%</small></div></div>
        <div class="metric"><div class="metric-label" id="understoryCover">پوشش اشکوب زیرین</div><div class="metric-value" id="valUnderstoryCover">-- <small>%</small></div></div>
        <div class="metric"><div class="metric-label" id="ladderIndex">شاخص نردبان سوخت</div><div class="metric-value" id="valFuelLadder">--</div></div>
        <div class="metric"><div class="metric-label" id="agbd">بیومس روپای (AGBD)</div><div class="metric-value" id="valAGBD">-- <small>Mg/ha</small></div></div>
        <div class="metric"><div class="metric-label" id="co2">معادل ترسیب CO₂</div><div class="metric-value" id="valCO2">-- <small>Mg/ha</small></div></div>
      </div>
      <section class="section"><h3 id="ladderRiskTitle">ریسک نردبان سوخت</h3><p id="ladderRiskDesc">پس از اتصال منابع معتبر داده، ارزیابی ریسک در این بخش نمایش داده می‌شود.</p></section>
      <section class="section"><h3>وضعیت داده</h3><p id="dataConnectionLabel">داده معتبر لیدار هنوز پیکربندی نشده است.</p></section>
    </aside>
  </main>
  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" crossorigin=""></script>
  <script>
    'use strict';
    // Approximate navigation bounds; these are map views, not verified forest boundaries.
    const regionBounds = {
      shastkolate:[[36.71,54.34],[36.79,54.43]], kheyroudkenar:[[36.55,51.56],[36.63,51.65]],
      golestan_park:[[37.28,55.82],[37.45,56.08]], lavandevil:[[38.28,48.80],[38.35,48.88]],
      talesh:[[37.74,48.78],[37.84,48.89]], masal:[[37.33,48.98],[37.41,49.09]],
      ramsar:[[36.79,50.59],[36.87,50.69]],
      sari:[[36.22,53.12],[36.32,53.25]], behshahr:[[36.62,53.53],[36.69,53.63]],
      babol:[[36.22,52.71],[36.31,52.82]], amol:[[36.24,52.26],[36.33,52.37]],
      rezvanshahr:[[37.55,49.03],[37.62,49.14]], rasht:[[37.04,49.57],[37.11,49.65]],
      tonekabon:[[36.63,50.73],[36.72,50.84]]
    };
    regionBounds.chalus = [[36.56,51.29],[36.64,51.40]];
    let map;
    function initMap() {
      if (!window.L || !document.getElementById('map')) return;
      map = L.map('map', { center:[37.2,51.3], zoom:8, zoomControl:false });
      window.map = map;
      L.control.zoom({position:'bottomleft'}).addTo(map);
      // Esri World Imagery does not require a user API key. Attribution is retained.
      L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
        maxZoom:19, attribution:'Tiles &copy; Esri — Sources: Esri, Maxar, Earthstar Geographics'
      }).addTo(map);
      const selector = document.getElementById('hotspotSelect');
      selector.addEventListener('change', () => {
        const bounds = regionBounds[selector.value];
        if (bounds) map.flyToBounds(bounds, {padding:[30,30], maxZoom:12, duration:1.2});
      });
      window.loadAllData = loadAllData;
      setTimeout(() => map.invalidateSize(), 100);
    }
    function loadAllData() {
      const notice = document.getElementById('dataSourceNotice');
      if (notice) notice.textContent = 'نقشه آماده است؛ مقادیر شاخص‌ها تا پیکربندی منبع داده معتبر به‌صورت -- نمایش داده می‌شوند.';
      if (map) map.invalidateSize();
    }
    window.addEventListener('DOMContentLoaded', initMap);
  </script>
  <script src="/static/js/field_and_i18n.js" defer></script>
  <script src="/static/js/ecophys_panel.js" defer></script>
</body>
</html>
'''


def find_project_root(argument: str | None = None) -> Path:
    """Locate a root containing app/templates, preferring an explicit argument."""
    candidates = [Path(argument).expanduser() if argument else Path.cwd()]
    candidates += [Path.cwd() / "ForestPulse-3D", Path(__file__).resolve().parent]
    for candidate in candidates:
        if (candidate / "app" / "templates").is_dir():
            return candidate.resolve()
    raise SystemExit("Could not find app/templates. Run this script from the project root or pass the root path.")


def main() -> None:
    root = find_project_root(sys.argv[1] if len(sys.argv) > 1 else None)
    output = root / "app" / "templates" / "index.html"
    output.parent.mkdir(parents=True, exist_ok=True)
    # Use strict UTF-8 (no replacement/ignore); LF newlines avoid platform-dependent output.
    with output.open("w", encoding="utf-8", errors="strict", newline="\n") as stream:
        stream.write(HTML)
    # Verify bytes decode strictly and key requirements are present.
    written = output.read_bytes()
    text = written.decode("utf-8", errors="strict")
    required = ["<meta charset=\"utf-8\">", 'id="hotspotSelect"', 'id="valCanopyHeight"',
                "server.arcgisonline.com/ArcGIS/rest/services/World_Imagery", "flyToBounds"]
    missing = [item for item in required if item not in text]
    if missing:
        raise RuntimeError(f"Generated HTML validation failed; missing: {missing}")
    if "cartocdn" in text.lower() or "API KEY REQUIRED" in text:
        raise RuntimeError("Generated HTML unexpectedly contains a keyed/CARTO base map marker.")
    print(f"SUCCESS: Clean UTF-8 HTML written: {output}")


if __name__ == "__main__":
    main()
