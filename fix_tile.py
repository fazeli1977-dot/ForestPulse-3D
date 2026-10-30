with open("app/static/js/map_view.js", "r", encoding="utf-8", errors="replace") as f:
    text = f.read()

# جایگزینی با سرورهای تایل سبک و بدون تحریم (OpenStreetMap فارسی/جهانی پایدار)
old_tile_pattern = "https://tile.openstreetmap.org/{z}/{x}/{y}.png"
new_tile = "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"

# همچنین اطمینان از اینکه زیردامنه‌ها تعریف شده باشند
text = text.replace(old_tile_pattern, new_tile)

with open("app/static/js/map_view.js", "w", encoding="utf-8") as f:
    f.write(text)

print("Tile settings updated!")
