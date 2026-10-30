with open("app/templates/index.html", "r", encoding="utf-8", errors="replace") as f:
    html = f.read()

# اگر اسکریپت‌های map_view.js و main.js در انتها تکراری اضافه شده بودند، بخش‌های اضافه را تمیز می‌کنیم
# حذف اسکریپت‌های تکراری لود شده در انتهای فایل
html = html.replace("""    <script src="/static/js/map_view.js"></script>\n    <script src="/static/js/main.js"></script>\n</body>""", "</body>")

# جلوگیری از خطای "Map container is already initialized" با بررسی وجود نقشه در اسکریپت درونی
patch_script = """
<script>
window.addEventListener('DOMContentLoaded', () => {
    // اطمینان از مقداردهی تایل بدون تداخل
    if (window.map && !window.map._loaded) {
        L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
            maxZoom: 18,
            attribution: '© OpenStreetMap contributors'
        }).addTo(window.map);
    }
});
</script>
"""

if "window.map._loaded" not in html:
    html = html.replace("</body>", patch_script + "\n</body>")

with open("app/templates/index.html", "w", encoding="utf-8") as f:
    f.write(html)

print("index.html cleaned and synchronized successfully!")
