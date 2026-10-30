// app/static/js/transect.js
let transectActive = false;
let transectPoints = [];
let transectMarkers = [];
let transectLine = null;
let transectChartInstance = null;

function clearTransectMapGraphics() {
    if (transectLine && window.pulseMap) {
        window.pulseMap.removeLayer(transectLine);
        transectLine = null;
    }
    if (transectMarkers.length > 0 && window.pulseMap) {
        transectMarkers.forEach(m => window.pulseMap.removeLayer(m));
        transectMarkers = [];
    }
    transectPoints = [];
}

function deactivateTransect() {
    transectActive = false;
    const btn = document.getElementById('btn-transect');
    const panel = document.getElementById('transect-panel');
    
    if (btn) {
        btn.classList.remove('bg-amber-500', 'text-slate-950');
        btn.classList.add('bg-amber-500/20', 'text-amber-300');
    }
    if (panel) {
        panel.classList.add('hidden');
    }
    clearTransectMapGraphics();
    if (window.pulseMap && window.pulseMap.getContainer()) {
        window.pulseMap.getContainer().style.cursor = '';
    }
}

function initTransect() {
    const btn = document.getElementById('btn-transect');
    const panel = document.getElementById('transect-panel');
    const btnClose = document.getElementById('btn-close-transect');

    if (btn) {
        btn.addEventListener('click', function(e) {
            e.stopPropagation();
            transectActive = !transectActive;
            if (transectActive) {
                btn.classList.add('bg-amber-500', 'text-slate-950');
                btn.classList.remove('bg-amber-500/20', 'text-amber-300');
                if (panel) panel.classList.remove('hidden');
                clearTransectMapGraphics();
                if (window.pulseMap && window.pulseMap.getContainer()) {
                    window.pulseMap.getContainer().style.cursor = 'crosshair';
                }
            } else {
                deactivateTransect();
            }
        });
    }

    if (btnClose) {
        btnClose.addEventListener('click', function(e) {
            e.stopPropagation();
            deactivateTransect();
        });
    }
}

function handleTransectClick(e) {
    if (!transectActive || !window.pulseMap) return;

    // If already 2 points were drawn, start a new transect
    if (transectPoints.length >= 2) {
        clearTransectMapGraphics();
    }

    const latlng = e.latlng;
    transectPoints.push([latlng.lat, latlng.lng]);

    const marker = L.circleMarker([latlng.lat, latlng.lng], {
        radius: 6,
        fillColor: '#f59e0b',
        color: '#ffffff',
        weight: 2,
        fillOpacity: 1
    }).addTo(window.pulseMap);
    transectMarkers.push(marker);

    if (transectPoints.length === 2) {
        transectLine = L.polyline(transectPoints, {
            color: '#f59e0b',
            dashArray: '6, 6',
            weight: 3
        }).addTo(window.pulseMap);

        fetchTransectProfile(transectPoints[0], transectPoints[1]);
    }
}

async function fetchTransectProfile(pt1, pt2) {
    try {
        const res = await fetch('/api/transect', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                start_lat: pt1[0],
                start_lon: pt1[1],
                end_lat: pt2[0],
                end_lon: pt2[1],
                steps: 30
            })
        });
        if (!res.ok) return;
        const json = await res.json();
        renderTransectChart(json.profile);
    } catch (err) {
        console.error("Transect fetch error:", err);
    }
}

function renderTransectChart(data) {
    const canvas = document.getElementById('transectChart');
    if (!canvas || !data) return;
    const ctx = canvas.getContext('2d');
    const isEn = (window.currentLang === 'en');

    const labels = data.map(d => `${(d.distance_m / 1000).toFixed(1)} km`);
    const demData = data.map(d => d.dem_elev_m);
    const canopyData = data.map(d => d.dem_elev_m + d.canopy_height_m);

    const lblDem = isEn ? 'Ground Elevation (DEM)' : 'سطح عوارض زمین (DEM)';
    const lblCanopy = isEn ? 'Canopy Top Elevation' : 'ارتفاع تاج پوشش (Canopy)';

    if (transectChartInstance) {
        transectChartInstance.destroy();
    }

    transectChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [
                {
                    label: lblCanopy,
                    data: canopyData,
                    borderColor: '#10b981',
                    backgroundColor: 'rgba(16, 185, 129, 0.2)',
                    fill: '-1',
                    borderWidth: 2,
                    pointRadius: 2,
                    tension: 0.25
                },
                {
                    label: lblDem,
                    data: demData,
                    borderColor: '#d97706',
                    backgroundColor: 'rgba(217, 119, 6, 0.45)',
                    fill: 'origin',
                    borderWidth: 2,
                    pointRadius: 1,
                    tension: 0.25
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: { mode: 'index', intersect: false },
            plugins: {
                legend: {
                    labels: { color: '#cbd5e1', font: { family: 'Vazirmatn, Inter', size: 11 } }
                }
            },
            scales: {
                y: {
                    grid: { color: 'rgba(255,255,255,0.06)' },
                    ticks: { color: '#94a3b8', callback: v => `${v} m` }
                },
                x: {
                    grid: { color: 'rgba(255,255,255,0.06)' },
                    ticks: { color: '#94a3b8', font: { size: 10 } }
                }
            }
        }
    });
}

window.initTransect = initTransect;
window.handleTransectClick = handleTransectClick;
window.clearTransectMapGraphics = clearTransectMapGraphics;
