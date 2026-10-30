import re

# اصلاح map_view.js برای جلوگیری از خطای متغیر تکراری
path = "app/static/js/map_view.js"
with open(path, "r", encoding="utf-8", errors="replace") as f:
    content = f.read()

# تبدیل متغیر به متغیر گلوبال پنجره برای عدم وقوع Duplicate Declaration
content = re.sub(r"(const|let|var)\s+footprintLayerGroup\s*=", "window.footprintLayerGroup = window.footprintLayerGroup ||", content)
content = re.sub(r"(const|let)\s+map\s*=", "var map =", content)

with open(path, "w", encoding="utf-8") as f:
    f.write(content)

print("map_view.js patched cleanly!")
