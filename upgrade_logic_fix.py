import re

with open("app/templates/index.html", "r", encoding="utf-8") as f:
    html_content = f.read()

# Fix the Badge ID in HTML
html_content = html_content.replace(
    '<span style="font-size: 11px; background: rgba(255,42,95,0.2); color:#ff2a5f; padding: 3px 10px; border-radius: 14px; font-weight:700;">',
    '<span id="alertBadge" style="font-size: 11px; padding: 3px 10px; border-radius: 14px; font-weight:700;">'
)

# Fix the RTL issue with FFMC display
html_content = html_content.replace(
    '<span id="valFFMC">۸۹.۲</span><span class="tele-unit">/ 100</span>',
    '<span id="valFFMC" style="direction:ltr; display:inline-block;">89.2</span>'
)

# Update the JavaScript objects and logic
js_replacement = """
        const predictedHighRiskZones = [
            {
                name: "ارتفاعات دوهزار و سه‌هزار (تنکابن)", lat: 36.6341, lon: 50.8412,
                riskProb: 84.2, temp: 33.1, rh: 27, wind: 38, vpd: 3.65,
                ffmc: 91.5, dmc: 52.4, canopy: 78, biomass: 260,
                alertLevel: "بحرانی (قرمز)", alertBg: "rgba(255,42,95,0.2)", alertColor: "#ff2a5f",
                reason: "تنش شدید رطوبت برگ ناشی از پدیده گرم‌باد (فون) و انباشت بالای لاشبرگ"
            },
            {
                name: "جنگل شصت‌کلا و جعفرآباد (گرگان)", lat: 36.7580, lon: 54.3850,
                riskProb: 78.6, temp: 32.4, rh: 30, wind: 32, vpd: 3.34,
                ffmc: 88.7, dmc: 48.1, canopy: 72, biomass: 240,
                alertLevel: "هشدار بالا (نارنجی)", alertBg: "rgba(255,170,0,0.2)", alertColor: "#ffaa00",
                reason: "کاهش رطوبت سوخت مرده زیر ۹٪ و وزش بادهای شرقی خشک"
            },
            {
                name: "حوزه لفور و سوادکوه (مازندران)", lat: 36.2115, lon: 52.8210,
                riskProb: 72.1, temp: 30.5, rh: 34, wind: 28, vpd: 2.85,
                ffmc: 86.2, dmc: 41.3, canopy: 85, biomass: 255,
                alertLevel: "هشدار بالا (نارنجی)", alertBg: "rgba(255,170,0,0.2)", alertColor: "#ffaa00",
                reason: "پیوستگی بالای تاج راش و ممرز همراه با شیب تند دره‌های بادگیر"
            },
            {
                name: "ارتفاعات دیلمان و سیاهکل (گیلان)", lat: 37.0210, lon: 49.9040,
                riskProb: 65.8, temp: 29.8, rh: 36, wind: 24, vpd: 2.67,
                ffmc: 84.0, dmc: 35.8, canopy: 65, biomass: 215,
                alertLevel: "هشدار متوسط (زرد)", alertBg: "rgba(255,234,0,0.2)", alertColor: "#ffea00",
                reason: "خشکی سوخت‌های متوسط در شیب‌های رو به جنوب"
            }
        ];

        const predictBtn = document.getElementById('runPredictorBtn');
        const btnLabel = document.getElementById('btnLabel');
        const radar = document.getElementById('radar-beam');
        const drawer = document.getElementById('analyticsDrawer');

        let activeMarkers = [];

        function updateDrawerWithZone(z) {
            document.getElementById('regionNameHeader').innerText = z.name;
            document.getElementById('riskPercentage').innerText = z.riskProb + '٪';
            document.getElementById('riskBar').style.width = z.riskProb + '%';
            
            document.getElementById('valTemp').innerText = z.temp;
            document.getElementById('valRH').innerText = z.rh;
            document.getElementById('valWind').innerText = z.wind;
            document.getElementById('valVPD').innerText = z.vpd;
            
            document.getElementById('valFFMC').innerText = z.ffmc;
            document.getElementById('valDMC').innerText = z.dmc;
            document.getElementById('valBiomass').innerText = z.biomass;
            document.getElementById('valCanopy').innerText = z.canopy;

            const badge = document.getElementById('alertBadge');
            if(badge) {
                badge.innerText = z.alertLevel;
                badge.style.backgroundColor = z.alertBg;
                badge.style.color = z.alertColor;
            }
        }
"""

html_content = re.sub(
    r'const predictedHighRiskZones = \[.*?function updateDrawerWithZone\(z\) \{.*?\}' ,
    js_replacement.strip(),
    html_content,
    flags=re.DOTALL
)

with open("app/templates/index.html", "w", encoding="utf-8") as f:
    f.write(html_content)

print("Logic fixed successfully!")
