path = "app/static/js/map_view.js"
with open(path, "r", encoding="utf-8", errors="replace") as f:
    content = f.read()

# تبدیل اعلام‌های تکراری به امن (استفاده از var یا بررسی وجود متغیر)
content = content.replace("let footprintLayerGroup", "window.footprintLayerGroup = window.footprintLayerGroup ||")
content = content.replace("const footprintLayerGroup", "window.footprintLayerGroup = window.footprintLayerGroup ||")

# جلوگیری از مقداردهی تکراری نقشه Leaflet
if "map.hasLayer" not in content and "L.map('map')" in content:
    content = content.replace(
        "const map = L.map('map')", 
        "const map = window.map = window.map || L.map('map')"
    )

with open(path, "w", encoding="utf-8") as f:
    f.write(content)

print("map_view.js patched successfully!")
