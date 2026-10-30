import os, subprocess

# 1. بازگردانی index.html اصلی با تمام قابلیت‌ها
if os.path.exists("regenerate_index.py"):
    subprocess.run(["python", "regenerate_index.py"], check=False)
elif os.path.exists("app/templates/index.html.bak"):
    with open("app/templates/index.html.bak", "rb") as src, open("app/templates/index.html", "wb") as dst:
        dst.write(src.read())

# 2. خواندن index.html اصلی
with open("app/templates/index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

# 3. اطمینان از اینکه تایل نقشه از سرور سالم Esri که الان تست شد استفاده می‌کند و نقشه کامل باز می‌شود
map_fix_script = """
<script>
window.addEventListener('load', function() {
    setTimeout(function() {
        var targetMap = window.map || window.forestMap;
        if (!targetMap) {
            var mapEl = document.getElementById('map');
            if (mapEl && !mapEl._leaflet_id) {
                targetMap = L.map('map', { center: [36.85, 52.1], zoom: 8 });
                window.map = targetMap;
            }
        }
        if (targetMap) {
            L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
                maxZoom: 18,
                attribution: 'Tiles &copy; Esri'
            }).addTo(targetMap);
            targetMap.invalidateSize();
        }
    }, 500);
});
</script>
"""

if "</body>" in html:
    html = html.replace("</body>", map_fix_script + "\n</body>")
else:
    html += map_fix_script

with open("app/templates/index.html", "w", encoding="utf-8") as f:
    f.write(html)

print("Full original UI + working satellite map restored!")
