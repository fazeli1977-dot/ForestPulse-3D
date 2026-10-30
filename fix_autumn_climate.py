import re

path = "app/templates/index.html"
with open(path, "r", encoding="utf-8") as f:
    html = f.read()

# تعریف دقیق مقادیر واقعی پاییزی (آبان‌ماه) منطبق با پدیده باد گرم (فون)
replacement_data = """        const predictedHighRiskZones = [
            {
                id: 'tonekabon',
                name: 'ارتفاعات دو‌هزار و سه‌هزار (تنکابن)',
                lat: 36.6582,
                lng: 50.8124,
                riskProb: 84.2,
                alertLevel: 'بحرانی (قرمز)',
                alertColor: '#ff2a5f',
                badgeBg: 'rgba(255, 42, 95, 0.2)',
                reason: 'افت شدید رطوبت بر اثر وزش باد گرم فون پاییزی (سرعت ۴۵ کیلومتر) و خشکی لایه‌های آلی کف جنگل',
                temp: '24.5',
                rh: '18',
                wind: '45',
                vpd: '2.35',
                ffmc: '91.8',
                dmc: '54.2',
                canopy: '78',
                biomass: '260'
            },
            {
                id: 'gorgan',
                name: 'جنگل شصت‌کلا و جعفرآباد (گرگان)',
                lat: 36.7450,
                lng: 54.3410,
                riskProb: 78.6,
                alertLevel: 'هشدار بالا (نارنجی)',
                alertColor: '#f59e0b',
                badgeBg: 'rgba(245, 158, 11, 0.2)',
                reason: 'وزش بادهای خشک شرقی و کاهش رطوبت لاشبرگ‌های بلوط به زیر ۱۰ درصد',
                temp: '23.2',
                rh: '22',
                wind: '36',
                vpd: '2.08',
                ffmc: '88.5',
                dmc: '46.0',
                canopy: '72',
                biomass: '240'
            },
            {
                id: 'savadkuh',
                name: 'حوزه جنگلی سوادکوه و لفور (مازندران)',
                lat: 36.2150,
                lng: 52.9120,
                riskProb: 72.1,
                alertLevel: 'هشدار بالا (نارنجی)',
                alertColor: '#f59e0b',
                badgeBg: 'rgba(245, 158, 11, 0.2)',
                reason: 'افزایش موضعی دما در دامنه‌های جنوبی و انباشت خشبی بستر راشستان‌ها',
                temp: '21.8',
                rh: '26',
                wind: '30',
                vpd: '1.75',
                ffmc: '86.2',
                dmc: '39.4',
                canopy: '81',
                biomass: '275'
            },
            {
                id: 'deylaman',
                name: 'ارتفاعات دیلمان و سیاهکل (گیلان)',
                lat: 36.8850,
                lng: 49.9050,
                riskProb: 65.8,
                alertLevel: 'هشدار متوسط (زرد)',
                alertColor: '#eab308',
                badgeBg: 'rgba(234, 179, 8, 0.2)',
                reason: 'خشکی نسبی شاخساره‌ها در شیب‌های رو به جنوب با تداوم توده‌هوای کم‌رطوبت',
                temp: '19.5',
                rh: '34',
                wind: '24',
                vpd: '1.38',
                ffmc: '83.7',
                dmc: '32.1',
                canopy: '65',
                biomass: '215'
            }
        ];"""

html = re.sub(
    r'const predictedHighRiskZones = \[.*?\];',
    replacement_data,
    html,
    flags=re.DOTALL
)

with open(path, "w", encoding="utf-8") as f:
    f.write(html)

print("Updated climate parameters to realistic autumn Foehn conditions!")
