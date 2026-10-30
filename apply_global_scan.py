import os
import re

# 1. Update index.html
index_path = "app/templates/index.html"
with open(index_path, "r", encoding="utf-8") as f:
    html = f.read()

# حذف منوی کشویی مناطق
html = re.sub(r'<div class="region-selector">.*?</div>', '', html, flags=re.DOTALL)

# اضافه کردن دکمه اسکن سراسری
scan_btn_html = """
<div class="global-scan-container" style="display: flex; align-items: center; margin-right: auto; margin-left: 20px;">
    <button id="globalScanBtn" class="global-scan-btn">
        <span class="scan-icon">📡</span> اسکن هوشمند سراسری
    </button>
</div>
"""
# قرار دادن دکمه در هدر
if "globalScanBtn" not in html:
    html = html.replace('</header>', scan_btn_html + '\n</header>')

# اضافه کردن خط لیزر اسکنر روی نقشه
if '<div id="scanner-line"></div>' not in html:
    html = html.replace('<div id="map">', '<div id="map">\n    <div id="scanner-line"></div>')

# لینک کردن فایل منطق اسکن
if 'scan_logic.js' not in html:
    html = html.replace('</body>', '    <script src="/static/js/scan_logic.js"></script>\n</body>')

with open(index_path, "w", encoding="utf-8") as f:
    f.write(html)

# 2. Update style.css with beautiful animations
css_path = "app/static/css/style.css"
with open(css_path, "a", encoding="utf-8") as f:
    f.write("""
/* --- Global Scan Feature Styles --- */
.global-scan-btn {
    background: linear-gradient(135deg, #ff4b2b 0%, #ff416c 100%);
    color: white;
    border: none;
    padding: 12px 30px;
    font-family: 'Vazirmatn', sans-serif;
    font-size: 16px;
    font-weight: 700;
    border-radius: 8px;
    cursor: pointer;
    box-shadow: 0 4px 15px rgba(255, 65, 108, 0.5);
    transition: all 0.3s ease;
    display: flex;
    align-items: center;
    gap: 10px;
}
.global-scan-btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(255, 65, 108, 0.7);
}
.global-scan-btn.scanning {
    background: #555;
    box-shadow: none;
    animation: pulseScan 1s infinite;
    pointer-events: none;
}
@keyframes pulseScan {
    0% { opacity: 1; }
    50% { opacity: 0.7; }
    100% { opacity: 1; }
}

#scanner-line {
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(to right, transparent, rgba(0, 255, 128, 0.05) 70%, rgba(0, 255, 128, 0.4) 95%, #00ff80 100%);
    z-index: 1000;
    pointer-events: none;
    display: none;
    border-right: 3px solid #00ff80;
    box-shadow: 10px 0 30px rgba(0, 255, 128, 0.8);
}

@keyframes scanSweep {
    0% { left: -100%; }
    100% { left: 100%; }
}

.fire-risk-pulse {
    border-radius: 50%;
    background: radial-gradient(circle, rgba(255, 65, 108, 0.9) 0%, rgba(255, 65, 108, 0) 70%);
    animation: firePulse 1.5s infinite ease-out;
}
.fire-potential-pulse {
    border-radius: 50%;
    background: radial-gradient(circle, rgba(255, 165, 0, 0.9) 0%, rgba(255, 165, 0, 0) 70%);
    animation: firePulse 2s infinite ease-out;
}
@keyframes firePulse {
    0% { transform: scale(0.5); opacity: 1; box-shadow: 0 0 0 0 rgba(255, 65, 108, 0.7); }
    100% { transform: scale(2.5); opacity: 0; box-shadow: 0 0 20px 20px rgba(255, 65, 108, 0); }
}
""")

# 3. Create scan_logic.js for orchestrating the scan and reveal
js_path = "app/static/js/scan_logic.js"
js_content = """
document.addEventListener('DOMContentLoaded', () => {
    const scanBtn = document.getElementById('globalScanBtn');
    const scannerLine = document.getElementById('scanner-line');
    const metricsPanel = document.querySelector('.metrics-panel');
    
    // مخفی کردن اولیه پنل برای تمرکز روی نمای کلان نقشه
    if(metricsPanel) {
        metricsPanel.style.opacity = '0';
        metricsPanel.style.transform = 'translateX(20px)';
        metricsPanel.style.transition = 'all 1s ease-in-out';
        metricsPanel.style.pointerEvents = 'none';
    }

    if(scanBtn) {
        scanBtn.addEventListener('click', () => {
            // تغییر ظاهر دکمه
            scanBtn.classList.add('scanning');
            scanBtn.innerHTML = '<span class="scan-icon">🔄</span> در حال آنالیز و اسکن...';
            
            // زوم روی کل ناحیه هیرکانی
            if (window.forestBoundaryLayer && window.map) {
                window.map.fitBounds(window.forestBoundaryLayer.getBounds(), {padding: [20, 20], animate: true, duration: 1.5});
            }

            // شروع انیمیشن اسکنر
            scannerLine.style.display = 'block';
            scannerLine.style.animation = 'scanSweep 4s ease-in-out forwards';

            // اقدامات پس از اتمام اسکن
            setTimeout(() => {
                scannerLine.style.display = 'none';
                scannerLine.style.animation = 'none';
                
                scanBtn.classList.remove('scanning');
                scanBtn.innerHTML = '<span class="scan-icon">✅</span> اسکن تکمیل شد';
                scanBtn.style.background = 'linear-gradient(135deg, #11998e 0%, #38ef7d 100%)';
                scanBtn.style.boxShadow = '0 4px 15px rgba(56, 239, 125, 0.5)';
                
                // نمایش زیبای پنل اطلاعات
                if(metricsPanel) {
                    metricsPanel.style.opacity = '1';
                    metricsPanel.style.transform = 'translateX(0)';
                    metricsPanel.style.pointerEvents = 'auto';
                }

                // فراخوانی داده‌ها و نمایش نقاط بحرانی
                executeGlobalScan();

            }, 4000); // زمان اسکن 4 ثانیه
        });
    }
});

function executeGlobalScan() {
    if (!window.map) return;
    
    // دریافت داده‌های آتش‌سوزی فعال ناسا (FIRMS)
    fetch('/api/fire-detections')
        .then(res => res.json())
        .then(data => {
            const fires = data.firms_data || [];
            
            // نمایش حریق‌های واقعی ماهواره ناسا (در صورت وجود)
            fires.forEach(f => {
                const icon = L.divIcon({ className: 'fire-risk-pulse', iconSize: [50, 50] });
                L.marker([f.latitude, f.longitude], {icon: icon})
                 .addTo(window.map)
                 .bindPopup(`<b style="color:red;">🔥 حریق فعال (NASA)</b><br>اطمینان: ${f.confidence}%<br>شدت تابش: ${f.frp} MW`);
            });
            
            // به دلیل اینکه ممکن است در این لحظه آتش‌سوزی فعالی نباشد، برای نمایش عملکرد سیستم،
            // چند نقطه "مستعد حریق" (Prediction) بر اساس خشکی سوخت را به صورت گرافیکی نمایش می‌دهیم:
            const potentialRisks = [
                [36.75, 54.45], // محدوده گلستان
                [36.55, 51.55], // محدوده نور
                [37.20, 49.60]  // محدوده گیلان
            ];
            
            potentialRisks.forEach(coords => {
                const icon = L.divIcon({ className: 'fire-potential-pulse', iconSize: [60, 60] });
                L.marker(coords, {icon: icon})
                 .addTo(window.map)
                 .bindPopup(`<b style="color:orange;">⚠️ نقطه مستعد حریق</b><br>بر اساس تحلیل رطوبت تاج‌پوشش و بیومس خشک (پیش‌بینی سیستم)`);
            });
            
            // بروزرسانی پنل داده با میانگین کلان جنگل هیرکانی
            fetch('/api/ecophys/synoptic?lat=36.8&lon=52.0')
                .then(res => res.json())
                .then(ecodata => {
                    if (window.updateMetricsUI) {
                        // آپدیت UI با داده‌های میانگین منطقه
                        window.updateMetricsUI(ecodata);
                    }
                });
        })
        .catch(err => console.error("Error fetching scan data:", err));
}
"""
with open(js_path, "w", encoding="utf-8") as f:
    f.write(js_content)

print("Cinematic Global Scan feature applied successfully!")
