(function () {
  'use strict';

  let scannerLayerGroup = null;
  let lastScanData = null;
  let currentMode = 'belt';

  function findLeafletMap() {
    if (window.map && typeof window.map.setView === 'function') return window.map;
    if (window.pulseMap && typeof window.pulseMap.setView === 'function') return window.pulseMap;
    for (const k of Object.keys(window)) {
      try {
        const v = window[k];
        if (v && typeof v === 'object' && typeof v.setView === 'function' && typeof v.eachLayer === 'function') {
          return v;
        }
      } catch (e) {}
    }
    return null;
  }

  function riskColor(f) {
    if (f >= 0.75) return '#ef4444';
    if (f >= 0.55) return '#f97316';
    if (f >= 0.34) return '#facc15';
    return '#22c55e';
  }

  function ensureLayer(map) {
    if (scannerLayerGroup) return scannerLayerGroup;
    scannerLayerGroup = L.layerGroup().addTo(map);
    return scannerLayerGroup;
  }

  function renderZones(data) {
    const map = findLeafletMap();
    if (!map) return;
    const layer = ensureLayer(map);
    layer.clearLayers();
    const zones = (data && data.scanned_zones) || [];
    zones.forEach((z) => {
      const area = z.area_ha || 100;
      const radiusM = Math.sqrt((area * 10000) / Math.PI);
      const m = L.circle([z.lat, z.lon], {
        radius: radiusM,
        fillColor: riskColor(z.f_eco || 0),
        color: riskColor(z.f_eco || 0),
        weight: 1,
        opacity: 0.8,
        fillOpacity: 0.35,
      });
      m.bindPopup(
        `<div style="font-size:12px">
          <b>Zone ${z.id}</b><br/>
          Risk (F_eco): ${(z.f_eco || 0).toFixed(3)}<br/>
          Level: ${z.risk_level || '—'}<br/>
          Area: ${area} ha<br/>
          Elev: ${z.elevation_m || '—'} m
        </div>`
      );
      layer.addLayer(m);
    });
  }

  async function runSatelliteScan(mode, fitView) {
    currentMode = mode || 'belt';
    const map = findLeafletMap();
    let url = `/api/v1/belt-scan?mode=${encodeURIComponent(currentMode)}&threshold=0.34`;
    if (currentMode === 'viewport' && map && typeof map.getBounds === 'function') {
      const b = map.getBounds();
      url += `&min_lat=${b.getSouth().toFixed(4)}&max_lat=${b.getNorth().toFixed(4)}&min_lon=${b.getWest().toFixed(4)}&max_lon=${b.getEast().toFixed(4)}`;
    }
    try {
      const resp = await fetch(url);
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const data = await resp.json();
      lastScanData = data;
      renderZones(data);
      const dot = document.getElementById('scanStatusDot');
      if (dot) {
        dot.textContent = (data.critical_count || 0) + ' CRIT / ' + (data.high_count || 0) + ' HIGH';
      }
      if (fitView && map && data.scanned_zones && data.scanned_zones.length) {
        const zs = data.scanned_zones.filter((z) => (z.f_eco || 0) >= 0.55);
        if (zs.length) {
          const lats = zs.map((z) => z.lat);
          const lons = zs.map((z) => z.lon);
          map.fitBounds([
            [Math.min(...lats), Math.min(...lons)],
            [Math.max(...lats), Math.max(...lons)],
          ], { padding: [40, 40], maxZoom: 9 });
        }
      }
    } catch (err) {
      console.error('Belt scanner error:', err);
    }
  }

  function init() {
    const map = findLeafletMap();
    if (map) {
      setTimeout(() => runSatelliteScan('belt', true), 800);
    } else {
      setTimeout(init, 500);
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }

  window.runSatelliteScan = runSatelliteScan;
})();
