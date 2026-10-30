// app/static/js/main.js
document.addEventListener('DOMContentLoaded', function() {
    // 1. Init Map
    if (typeof window.initMap === 'function') {
        window.initMap();
    }

    // 2. Init Transect Tool
    if (typeof window.initTransect === 'function') {
        window.initTransect();
    }

    // 3. Hotspot dropdown change
    const hotspotSelect = document.getElementById('hotspot-select');
    if (hotspotSelect) {
        hotspotSelect.addEventListener('change', function(e) {
            if (typeof window.clearTransectMapGraphics === 'function') {
                window.clearTransectMapGraphics();
            }
            if (typeof window.loadHotspotData === 'function') {
                window.loadHotspotData(e.target.value);
            }
        });
    }

    // 4. Mode Switchers (Field vs Advanced)
    const btnAdv = document.getElementById('btn-mode-adv');
    const btnField = document.getElementById('btn-mode-field');
    const sidebar = document.getElementById('sidebar-panel');

    if (btnAdv && btnField && sidebar) {
        btnAdv.addEventListener('click', function() {
            sidebar.style.display = 'flex';
            btnAdv.className = "px-3 py-1 rounded bg-cyan-600 text-white font-medium transition cursor-pointer";
            btnField.className = "px-3 py-1 rounded text-slate-400 hover:text-white transition cursor-pointer";
            setTimeout(() => { if (window.pulseMap) window.pulseMap.invalidateSize(); }, 150);
        });

        btnField.addEventListener('click', function() {
            sidebar.style.display = 'none';
            btnField.className = "px-3 py-1 rounded bg-emerald-600 text-white font-medium transition cursor-pointer";
            btnAdv.className = "px-3 py-1 rounded text-slate-400 hover:text-white transition cursor-pointer";
            setTimeout(() => { if (window.pulseMap) window.pulseMap.invalidateSize(); }, 150);
        });
    }

    // 5. Language Switch Button
    const langBtn = document.getElementById('lang-switch-btn');
    if (langBtn) {
        langBtn.addEventListener('click', function() {
            const nextLang = (window.currentLang === 'fa') ? 'en' : 'fa';
            if (typeof window.setLanguage === 'function') {
                window.setLanguage(nextLang);
            }
        });
    }

    // 6. Export Buttons
    const btnCsv = document.getElementById('btn-export-csv');
    const btnGeo = document.getElementById('btn-export-geojson');
    if (btnCsv) {
        btnCsv.addEventListener('click', function() {
            const spot = hotspotSelect ? hotspotSelect.value : 'shastkolate';
            window.location.href = `/api/export/csv?hotspot_id=${spot}`;
        });
    }
    if (btnGeo) {
        btnGeo.addEventListener('click', function() {
            const spot = hotspotSelect ? hotspotSelect.value : 'shastkolate';
            window.location.href = `/api/export/geojson?hotspot_id=${spot}`;
        });
    }
});
