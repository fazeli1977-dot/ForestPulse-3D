with open("app/templates/index.html", "r", encoding="utf-8") as f:
    c = f.read()

# لایه مطمئن نقشه بدون مسدودی یا کلید اختصاصی
c = c.replace("https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}", "https://tile.openstreetmap.org/{z}/{x}/{y}.png")

# افزودن استایل شفاف‌سازی نقشه و پس‌زمینه Leaflet
if "#map { background:" in c:
    c = c.replace("#map { background: #060e10; }", "#map { background: #131b24; }")

with open("app/templates/index.html", "w", encoding="utf-8") as f:
    f.write(c)

print("Patch applied successfully.")
