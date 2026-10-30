// app/static/js/map_view.js
let pulseMap = null;
let footprintLayerGroup = null;
let boundaryLayerGroup = null;
let fireLayerGroup = null;
let cachedBoundariesGeoJSON = null;
let vcpChartInstance = null;

async function initMap() {
    try {
        pulseMap = L.map('map', {
            zoomControl: true,
            attributionControl: true
        }).setView([36.75, 54.38], 11);

        L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
            attribution: 'Tiles &copy; Esri, Maxar | Canopy Boundary: ESA WorldCover 10m v200',
            maxZoom: 18
        }).addTo(pulseMap);

        boundaryLayerGroup = L.layerGroup().addTo(pulseMap);
        footprintLayerGroup = L.layerGroup().addTo(pulseMap);
        fireLayerGroup = L.layerGroup().addTo(pulseMap);
        window.pulseMap = pulseMap;

        pulseMap.on('click', function(e) {
            if (typeof window.handleTransectClick === 'function') {
                window.handleTransectClick(e);
            }
        });

        await fetchVerifiedBoundaries();

        const select = document.getElementById('hotspot-select');
        const initialSpot = select ? select.value : 'shastkolate';
        await loadHotspotData(initialSpot);
    } catch (err) {
        console.error("Map init error:", err);
    }
}

async function fetchVerifiedBoundaries() {
    try {
        const res = await fetch('/api/regions/boundaries');
        if (!res.ok) return null;
        cachedBoundariesGeoJSON = await res.json();
        return cachedBoundariesGeoJSON;
    } catch (err) {
        console.error("Boundaries fetch error:", err);
        return null;
    }
}

function renderRegionBoundary(hotspotId) {
    if (!pulseMap || !boundaryLayerGroup || !cachedBoundariesGeoJSON) return null;
    boundaryLayerGroup.clearLayers();

    const features = cachedBoundariesGeoJSON.features || [];
    const match = features.find(f => {
        const p = f.properties || {};
        return f.id === hotspotId || p.region_id === hotspotId || p.id === hotspotId;
    });

    if (!match) return null;

    const layer = L.geoJSON(match, {
        style: {
            color: '#10b981',
            weight: 2.2,
            opacity: 0.95,
            fillColor: '#10b981',
            fillOpacity: 0.18
        }
    });

    const props = match.properties || {};
    const isEn = (window.currentLang === 'en');
    const title = isEn ? (props.name_en || hotspotId) : (props.name_fa || hotspotId);
    layer.bindTooltip(
        `<div style="font-family: inherit; font-size: 11px;">
            <b>${title}</b><br/>
            <span>Source: ${props.source || 'ESA WorldCover 10m'}</span>
        </div>`,
        { sticky: true }
    );

    boundaryLayerGroup.addLayer(layer);
    const bounds = layer.getBounds();
    if (bounds && bounds.isValid()) {
        pulseMap.fitBounds(bounds, { padding: [28, 28], maxZoom: 14 });
    }
    return match;
}

async function loadHotspotData(hotspotId) {
    try {
        if (!cachedBoundariesGeoJSON) {
            await fetchVerifiedBoundaries();
        }
        const matchedFeature = renderRegionBoundary(hotspotId);

        if (matchedFeature && matchedFeature.properties) {
            const p = matchedFeature.properties;
            const isEn = (window.currentLang === 'en');
            const sub = document.getElementById('header-subtitle');
            if (sub) {
                sub.innerText = isEn
                    ? `${p.name_en || hotspotId} — Verified ESA WorldCover 10m Canopy Boundary`
                    : `${p.name_fa || hotspotId} — مرز واقعی تاج‌پوشش ماهواره‌ای (ESA WorldCover 10m)`;
            }
        }

        // Load live NASA FIRMS active fire detections for this verified forest polygon
        await loadFireDetections(hotspotId);

        // Try loading verified metrics & footprints if available
        const mRes = await fetch(`/api/regions/${hotspotId}/metrics`);
        if (mRes.ok) {
            const data = await mRes.json();
            updateSidebarMetrics(data);
            if (data.vertical_profile) {
                renderVerticalProfileChart(data.vertical_profile);
            }
        }

        await loadFootprints(hotspotId);
    } catch (err) {
        console.error("Hotspot load error:", err);
    }
}

async function loadFireDetections(hotspotId) {
    try {
        if (!fireLayerGroup) return;
        fireLayerGroup.clearLayers();

        const res = await fetch(`/api/regions/${hotspotId}/fire-detections?days=7`);
        if (!res.ok) return;
        const data = await res.json();
        const detections = data.detections || [];

        detections.forEach(d => {
            const m = L.circleMarker([d.latitude, d.longitude], {
                radius: 7,
                fillColor: '#ef4444',
                color: '#fde047',
                weight: 2,
                opacity: 1,
                fillOpacity: 0.9
            });
            m.bindTooltip(`
                <div style="font-family: inherit; font-size: 11px; text-align: left;">
                    <b>🔥 NASA FIRMS Active Fire</b><br/>
                    <b>Date:</b> ${d.acq_date} ${d.acq_time || ''}<br/>
                    <b>FRP:</b> ${d.frp ?? 'N/A'} MW<br/>
                    <b>Sensor:</b> ${d.instrument || d.source || 'VIIRS'}
                </div>
            `, { direction: 'top', sticky: true });
            fireLayerGroup.addLayer(m);
        });
    } catch (err) {
        console.error("Fire detections load error:", err);
    }
}

async function loadFootprints(hotspotId) {
    try {
        if (!footprintLayerGroup) return;
        footprintLayerGroup.clearLayers();

        const res = await fetch(`/api/regions/${hotspotId}/lidar-footprints`);
        if (!res.ok) return;
        const data = await res.json();
        const fps = data.footprints || [];

        fps.forEach(fp => {
            let color = '#10b981';
            if (fp.rh100 < 20) color = '#f43f5e';
            else if (fp.rh100 < 30) color = '#f59e0b';

            const m = L.circleMarker([fp.lat, fp.lon], {
                radius: 5,
                fillColor: color,
                color: '#ffffff',
                weight: 1,
                opacity: 0.9,
                fillOpacity: 0.8
            });

            m.bindTooltip(`
                <div style="font-family: inherit; font-size: 11px; text-align: left;">
                    <b>ID:</b> ${fp.id}<br/>
                    <b>RH100:</b> ${fp.rh100} m<br/>
                    <b>Cover:</b> ${fp.canopy_cover}%<br/>
                    <b>Elev:</b> ${fp.elev_dem} m
                </div>
            `, { direction: 'top', sticky: true });

            footprintLayerGroup.addLayer(m);
        });
    } catch (err) {
        console.error("Footprints load error:", err);
    }
}

function updateSidebarMetrics(data) {
    const isEn = (window.currentLang === 'en');
    const safeText = (id, text) => {
        const el = document.getElementById(id);
        if (el) el.innerText = text;
    };
    const safeHtml = (id, html) => {
        const el = document.getElementById(id);
        if (el) el.innerHTML = html;
    };

    if (data.description_en || data.description_fa) {
        safeText('header-subtitle', isEn ? data.description_en : data.description_fa);
    }

    if (data.metrics) {
        safeHtml('val-canopy-height', `${data.metrics.mean_rh100} <span class="text-xs text-slate-400">m</span>`);
        safeHtml('val-canopy-cover', `${data.metrics.canopy_cover_pct} <span class="text-xs text-slate-400">%</span>`);
        safeText('val-agbd', data.metrics.agbd_mg_ha);
        safeText('val-carbon', `${data.metrics.carbon_stock_mg_c_ha} Mg C/ha`);
        safeText('val-co2', `${data.metrics.co2_equivalent_mg_ha} Mg CO₂/ha`);
        safeText('val-fhd', data.metrics.fhd_index);
    }

    if (data.fire_ladder_analysis) {
        safeText('val-understory-cover', `${data.fire_ladder_analysis.understory_cover_pct}%`);
        safeText('val-fuel-ratio', data.fire_ladder_analysis.fuel_ladder_ratio);
        safeText('lbl-fire-interpretation', isEn ? data.fire_ladder_analysis.interpretation_en : data.fire_ladder_analysis.interpretation_fa);

        const badge = document.getElementById('badge-fire-risk');
        if (badge) {
            badge.innerText = isEn ? data.fire_ladder_analysis.risk_level_en : data.fire_ladder_analysis.risk_level_fa;
            if (data.fire_ladder_analysis.risk_level_en === 'High Hazard') {
                badge.className = "text-[10px] px-2 py-0.5 rounded-full font-bold bg-rose-950 text-rose-400 border border-rose-500/30";
            } else if (data.fire_ladder_analysis.risk_level_en === 'Moderate Hazard') {
                badge.className = "text-[10px] px-2 py-0.5 rounded-full font-bold bg-amber-950 text-amber-400 border border-amber-500/30";
            } else {
                badge.className = "text-[10px] px-2 py-0.5 rounded-full font-bold bg-emerald-950 text-emerald-400 border border-emerald-500/30";
            }
        }
    }
}

function renderVerticalProfileChart(vcp) {
    if (!vcp) return;
    const canvas = document.getElementById('verticalProfileChart');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    const isEn = (window.currentLang === 'en');

    const labels = isEn 
        ? ['0-3m (Understory)', '3-10m (Mid)', '10-20m (Sub-canopy)', '20-35m+ (Canopy)']
        : ['۰-۳ متر (اشکوب کف)', '۳-۱۰ متر (میانی)', '۱۰-۲۰ متر (زیرتاج)', '۲۰-۳۵+ متر (تاج اصلی)'];

    const values = [vcp.strata_0_3m, vcp.strata_3_10m, vcp.strata_10_20m, vcp.strata_20_35m_plus];

    if (vcpChartInstance) {
        vcpChartInstance.destroy();
    }

    vcpChartInstance = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                data: values,
                backgroundColor: ['#f43f5e', '#06b6d4', '#10b981', '#059669'],
                borderRadius: 4
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                x: {
                    grid: { color: 'rgba(255,255,255,0.05)' },
                    ticks: { color: '#94a3b8', font: { size: 9 } },
                    max: 100
                },
                y: {
                    grid: { display: false },
                    ticks: { color: '#cbd5e1', font: { family: 'Vazirmatn, Inter', size: 9 } }
                }
            }
        }
    });
}

window.initMap = initMap;
window.loadHotspotData = loadHotspotData;

