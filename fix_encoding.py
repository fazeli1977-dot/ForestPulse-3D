with open("app/templates/index.html", "rb") as f:
    raw = f.read()

# تبدیل با انکودینگ مقاوم
text = raw.decode("utf-8", errors="replace")

# ۱. جایگزینی تایل نقشه با اوپن‌استریت‌مپ
old_esri = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
osm = "https://tile.openstreetmap.org/{z}/{x}/{y}.png"
text = text.replace(old_esri, osm)

# ۲. لینک کردن اسکریپت‌های map_view.js و main.js قبل از تگ </body> در صورت نبود
if "/static/js/map_view.js" not in text:
    extra = """    <script src="/static/js/map_view.js"></script>\n    <script src="/static/js/main.js"></script>\n</body>"""
    text = text.replace("</body>", extra)

with open("app/templates/index.html", "w", encoding="utf-8") as f:
    f.write(text)

print("index.html fixed with UTF-8 successfully!")
