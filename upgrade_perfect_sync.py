import re

with open("app/templates/index.html", "r", encoding="utf-8") as f:
    content = f.read()

# 1. پاکسازی نمادهای ریاضی خام ($...) و تبدیل به حروف استاندارد و زیرنویس تمیز
content = content.replace("($T_{2m}$)", "(T₂ₘ)")
content = content.replace("($RH$)", "(RH)")
content = content.replace("($V_{w}$)", "(Vw)")
content = content.replace("($VPD$)", "(VPD)")
content = content.replace("($FFMC$)", "(FFMC)")
content = content.replace("($DMC$)", "(DMC)")

# 2. اضافه کردن دکمه بستن پنل (Close Button)
header_pattern = r'<div class="drawer-header">\s*<div>\s*<div class="drawer-title" id="regionNameHeader">'
header_replacement = '''<div class="drawer-header">
                    <div>
                        <div class="drawer-title" id="regionNameHeader">'''
content = content.replace('<div class="drawer-header">', '<div class="drawer-header"><button id="closeDrawerBtn" style="background:transparent; border:none; color:#94a3b8; font-size:18px; cursor:pointer; position:absolute; left:16px; top:16px;">✕</button>')

# 3. ارتقای تابع مارکرها در JS تا رنگ هر پالس دقیقاً همرنگ سطح هشدار نقطه شود
old_marker_block = """                    predictedHighRiskZones.forEach(zone => {
                        const iconHtml = `
                            <div class="pred-pulse-marker">
                                <div class="pred-wave"></div>
                                <div class="pred-core" style="${zone.riskProb > 80 ? 'background:#ff2a5f; box-shadow:0 0 16px #ff2a5f;' : ''}"></div>
                            </div>
                        `;"""

new_marker_block = """                    document.getElementById('closeDrawerBtn').onclick = () => drawer.classList.remove('open');

                    predictedHighRiskZones.forEach(zone => {
                        const iconHtml = `
                            <div class="pred-pulse-marker">
                                <div class="pred-wave" style="border-color: ${zone.alertColor};"></div>
                                <div class="pred-core" style="background: ${zone.alertColor}; box-shadow: 0 0 16px ${zone.alertColor};"></div>
                            </div>
                        `;"""

if old_marker_block in content:
    content = content.replace(old_marker_block, new_marker_block)
else:
    # روش جایگزینی منعطف‌تر
    content = re.sub(
        r'predictedHighRiskZones\.forEach\(zone\s*=>\s*\{\s*const iconHtml = `.*?`;',
        new_marker_block.strip(),
        content,
        flags=re.DOTALL
    )

with open("app/templates/index.html", "w", encoding="utf-8") as f:
    f.write(content)

print("Symbols cleaned, marker colors synced to risk levels, and close button added!")
