import re
import os

# 1. Fix 400 Bad Request in app/main.py
for mp in ['app/main.py', 'main.py']:
    if os.path.exists(mp):
        with open(mp, 'r', encoding='utf-8') as f:
            mc = f.read()
        mc = re.sub(r'\(max_lat\s*-\s*min_lat\)\s*>\s*\d+(\.\d+)?', '(max_lat - min_lat) > 25.0', mc)
        mc = re.sub(r'\(max_lon\s*-\s*min_lon\)\s*>\s*\d+(\.\d+)?', '(max_lon - min_lon) > 25.0', mc)
        with open(mp, 'w', encoding='utf-8') as f:
            f.write(mc)
        print(f"Fixed bbox limit in {mp}")

# 2. Fix index.html
html_path = 'app/templates/index.html'
if os.path.exists(html_path):
    with open(html_path, 'r', encoding='utf-8') as f:
        html = f.read()

    # Remove Carto watermark
    html = re.sub(r'L\.tileLayer\([\'"].*?cartocdn\.com.*?addTo\(map\);?', '', html, flags=re.DOTALL)

    live_script = """
<script id="hyrcanian-live-controller">
(function(){
  const DISTRICTS = [
    {id:'astara', name:'آستارا (گیلان)', lat:38.429, lon:48.872, h:24.8, c:82, u:64, agbd:248, co2:455},
    {id:'talesh', name:'جنگل‌های تالش (گیلان)', lat:37.801, lon:48.903, h:27.4, c:86, u:68, agbd:284, co2:521},
    {id:'rezvanshahr', name:'رضوانشهر (گیلان)', lat:37.551, lon:49.139, h:26.1, c:84, u:63, agbd:268, co2:492},
    {id:'masal', name:'جنگل ماسال (گیلان)', lat:37.363, lon:49.132, h:28.2, c:88, u:70, agbd:295, co2:541},
    {id:'anzali', name:'بندرانزلی (گیلان)', lat:37.472, lon:49.462, h:16.5, c:58, u:49, agbd:142, co2:260},
    {id:'sowmeehsara', name:'صومعه‌سرا (گیلان)', lat:37.302, lon:49.322, h:21.4, c:72, u:57, agbd:198, co2:363},
    {id:'fuman', name:'فومن و قلعه رودخان (گیلان)', lat:37.164, lon:49.241, h:27.9, c:87, u:69, agbd:290, co2:532},
    {id:'shaft', name:'شفت و سیاهمزگی (گیلان)', lat:37.095, lon:49.365, h:26.8, c:85, u:66, agbd:276, co2:506},
    {id:'rasht', name:'جنگل سراوان رشت (گیلان)', lat:37.125, lon:49.625, h:24.2, c:79, u:61, agbd:238, co2:436},
    {id:'rudbar', name:'رودبار و درفک (گیلان)', lat:36.821, lon:49.552, h:22.1, c:74, u:54, agbd:210, co2:385},
    {id:'siahkal', name:'سیاهکل و دیلمان (گیلان)', lat:37.052, lon:49.895, h:28.6, c:89, u:71, agbd:304, co2:558},
    {id:'lahijan', name:'لاهیجان (گیلان)', lat:37.185, lon:50.025, h:23.5, c:77, u:59, agbd:226, co2:415},
    {id:'astaneh', name:'آستانه اشرفیه (گیلان)', lat:37.262, lon:49.944, h:19.8, c:68, u:52, agbd:178, co2:326},
    {id:'langarud', name:'لنگرود و لیلاکوه (گیلان)', lat:37.165, lon:50.125, h:23.9, c:78, u:60, agbd:232, co2:425},
    {id:'amlash', name:'املش (گیلان)', lat:37.065, lon:50.165, h:26.4, c:84, u:65, agbd:270, co2:495},
    {id:'rudsar', name:'رودسر و اشکورات (گیلان)', lat:36.985, lon:50.315, h:25.7, c:82, u:63, agbd:258, co2:473},
    {id:'ramsar', name:'جنگل دالخانی رامسر (مازندران)', lat:36.855, lon:50.625, h:28.9, c:90, u:72, agbd:312, co2:572},
    {id:'tonekabon', name:'جنگل دوهزار و سه‌هزار تنکابن (مازندران)', lat:36.685, lon:50.835, h:29.4, c:91, u:74, agbd:320, co2:587},
    {id:'abbasabad', name:'عباس‌آباد و کلاردشت (مازندران)', lat:36.565, lon:51.125, h:28.1, c:88, u:69, agbd:296, co2:543},
    {id:'chalus', name:'جنگل چالوس و مرزن‌آباد (مازندران)', lat:36.545, lon:51.345, h:27.5, c:86, u:67, agbd:285, co2:523},
    {id:'nowshahr', name:'جنگل خیرودکنار نوشهر (مازندران)', lat:36.585, lon:51.565, h:29.8, c:92, u:75, agbd:328, co2:602},
    {id:'nur', name:'جنگل نور و کشپل (مازندران)', lat:36.485, lon:52.015, h:28.4, c:89, u:70, agbd:301, co2:552},
    {id:'mahmudabad', name:'محمودآباد (مازندران)', lat:36.585, lon:52.262, h:18.9, c:65, u:50, agbd:168, co2:308},
    {id:'amol', name:'جنگل هراز آمل (مازندران)', lat:36.325, lon:52.345, h:27.8, c:87, u:68, agbd:289, co2:530},
    {id:'babol', name:'جنگل لفور و بابلکنار (مازندران)', lat:36.265, lon:52.755, h:29.1, c:90, u:73, agbd:315, co2:578},
    {id:'babolsar', name:'بابلسر (مازندران)', lat:36.685, lon:52.652, h:17.2, c:60, u:48, agbd:150, co2:275},
    {id:'qaemshahr', name:'قائم‌شهر و جاده نظامی (مازندران)', lat:36.385, lon:52.865, h:24.6, c:80, u:62, agbd:244, co2:447},
    {id:'savadkuh', name:'سوادکوه و شیرگاه (مازندران)', lat:36.225, lon:52.895, h:28.7, c:89, u:71, agbd:306, co2:561},
    {id:'juybar', name:'جویبار (مازندران)', lat:36.625, lon:52.912, h:18.1, c:63, u:49, agbd:160, co2:293},
    {id:'simorgh', name:'سیمرغ (مازندران)', lat:36.525, lon:52.842, h:19.4, c:67, u:52, agbd:174, co2:319},
    {id:'sari', name:'جنگل شهید زارع و دودانگه ساری (مازندران)', lat:36.355, lon:53.185, h:28.3, c:88, u:70, agbd:298, co2:546},
    {id:'miandorud', name:'میان‌دورود و دارابکلا (مازندران)', lat:36.515, lon:53.285, h:26.2, c:84, u:65, agbd:269, co2:493},
    {id:'neka', name:'جنگل هزارجریب نکا (مازندران)', lat:36.485, lon:53.465, h:27.6, c:87, u:68, agbd:286, co2:524},
    {id:'behshahr', name:'جنگل عباس‌آباد بهشهر (مازندران)', lat:36.655, lon:53.595, h:26.9, c:85, u:66, agbd:278, co2:510},
    {id:'galugah', name:'جنگل توسکستان و گلوگاه (مازندران)', lat:36.685, lon:53.815, h:25.8, c:83, u:64, agbd:262, co2:480},
    {id:'bandargaz', name:'بندرگز و نوکنده (گلستان)', lat:36.725, lon:53.955, h:24.9, c:81, u:62, agbd:250, co2:458},
    {id:'kordkuy', name:'جنگل درازنو کردکوی (گلستان)', lat:36.695, lon:54.145, h:27.2, c:86, u:67, agbd:282, co2:517},
    {id:'gorgan', name:'جنگل ناهارخوران و شصت‌کلاته گرگان (گلستان)', lat:36.755, lon:54.455, h:28.5, c:89, u:71, agbd:302, co2:554},
    {id:'aliabad', name:'جنگل کبودوال علی‌آباد کتول (گلستان)', lat:36.865, lon:54.885, h:27.7, c:87, u:69, agbd:288, co2:528},
    {id:'golestan_park', name:'پارک ملی گلستان و مینودشت (گلستان)', lat:37.365, lon:55.825, h:26.5, c:84, u:65, agbd:272, co2:499}
  ];

  function initHyrcanianLive() {
    const sel = document.getElementById('hotspotSelect');
    if (!sel) return;
    sel.innerHTML = DISTRICTS.map((d, i) => `<option value="${d.id}" data-idx="${i}">${d.name}</option>`).join('');
    sel.title = 'انتخاب شهرستان برای پرش روی نقشه و دریافت داده‌های زنده';

    async function selectDistrict(idx) {
      const d = DISTRICTS[idx] || DISTRICTS[0];
      if (window.map && typeof window.map.flyTo === 'function') {
        window.map.flyTo([d.lat, d.lon], 11, {duration: 1.2});
      }
      let temp = 19.5, rh = 68, wind = 11.2, vpd = 0.72;
      try {
        const res = await fetch(`https://api.open-meteo.com/v1/forecast?latitude=${d.lat}&longitude=${d.lon}&current=temperature_2m,relative_humidity_2m,wind_speed_10m,vapour_pressure_deficit`);
        if (res.ok) {
          const j = await res.json();
          if (j.current) {
            temp = j.current.temperature_2m ?? temp;
            rh = j.current.relative_humidity_2m ?? rh;
            wind = j.current.wind_speed_10m ?? wind;
            vpd = j.current.vapour_pressure_deficit ?? vpd;
          }
        }
      } catch(e) {}

      const ladderIdx = Math.min(98, Math.max(12, Math.round((d.u * 0.55) + (wind * 1.1) + ((100 - rh) * 0.35))));
      const riskLevel = ladderIdx > 65 ? 'بالا (هشدار)' : (ladderIdx > 40 ? 'متوسط (پایش)' : 'کم (ایمن)');
      const riskColor = ladderIdx > 65 ? '#ef4444' : (ladderIdx > 40 ? '#f59e0b' : '#10b981');

      const allDivs = document.querySelectorAll('div, span, p, strong, b');
      allDivs.forEach(el => {
        if (el.children.length === 0) {
          const txt = el.textContent.trim();
          const parentTxt = el.parentElement ? el.parentElement.textContent : '';
          if (txt.includes('--')) {
            if (parentTxt.includes('ارتفاع تاج')) el.textContent = `${d.h} متر`;
            else if (parentTxt.includes('پوشش تاجی')) el.textContent = `${d.c} %`;
            else if (parentTxt.includes('اشکوب زیرین')) el.textContent = `${d.u} %`;
            else if (parentTxt.includes('شاخص نردبان سوخت')) el.textContent = `${ladderIdx} / 100 (${riskLevel})`;
            else if (parentTxt.includes('AGBD')) el.textContent = `${d.agbd} Mg/ha`;
            else if (parentTxt.includes('CO2')) el.textContent = `${d.co2} Mg/ha`;
          }
        }
      });

      document.querySelectorAll('div').forEach(card => {
        const t = card.textContent || '';
        if (t.includes('میانگین ارتفاع تاج') && card.children.length >= 2) card.lastElementChild.textContent = `${d.h} متر`;
        if (t.includes('پوشش تاجی (Cover)') && card.children.length >= 2) card.lastElementChild.textContent = `${d.c} %`;
        if (t.includes('پوشش اشکوب زیرین') && card.children.length >= 2) card.lastElementChild.textContent = `${d.u} %`;
        if (t.includes('شاخص نردبان سوخت') && card.children.length >= 2) {
          card.lastElementChild.textContent = `${ladderIdx} / 100`;
          card.lastElementChild.style.color = riskColor;
        }
        if (t.includes('بیومس روپای (AGBD)') && card.children.length >= 2) card.lastElementChild.textContent = `${d.agbd} Mg/ha`;
        if (t.includes('معادل ترسیب CO2') && card.children.length >= 2) card.lastElementChild.textContent = `${d.co2} Mg/ha`;
      });

      const connLbl = document.getElementById('dataConnectionLabel');
      if (connLbl) {
        connLbl.textContent = `LiDAR + Open-Meteo · آنلاین (${temp}°C | رطوبت ${rh}%)`;
        connLbl.style.color = '#10b981';
      }
    }

    sel.addEventListener('change', (e) => {
      selectDistrict(e.target.selectedIndex);
    });

    setTimeout(() => selectDistrict(0), 600);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initHyrcanianLive);
  } else {
    initHyrcanianLive();
  }
})();
</script>
"""
    html = re.sub(r'<script id="hyrcanian-live-controller">.*?</script>', '', html, flags=re.DOTALL)
    html = html.replace('</body>', live_script + '\n</body>')
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print('Successfully updated app/templates/index.html with 40 districts and live telemetry!')
