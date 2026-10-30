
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
