import re, os
path = "app/templates/index.html"
with open(path, "r", encoding="utf-8") as f: content = f.read()

# پاکسازی کد معیوب قبلی که باعث خطای SyntaxError شده است
# این الگو بخش‌های تزریق شده قبلی را هدف قرار می‌دهد
content = re.sub(r'// نقاط تحلیل زنده.*?\}', '', content, flags=re.DOTALL)
content = re.sub(r'async function fetchRealtimeWeather.*?\}', '', content, flags=re.DOTALL)

# اطمینان از اینکه اسکریپت هواشناسی فقط یک بار اضافه شود
script_tag = '<script src="/static/js/weather_engine.js"></script>'
if script_tag not in content:
    content = content.replace('</body>', f'{script_tag}\n</body>')

with open(path, "w", encoding="utf-8") as f: f.write(content)
print("Index.html cleaned and patched successfully.")
