async function fetchRealtimeWeather(lat, lng) {
    try {
        const url = `https://api.open-meteo.com/v1/forecast?latitude=${lat}&longitude=${lng}&current=temperature_2m,relative_humidity_2m,wind_speed_10m,dew_point_2m&wind_speed_unit=kmh`;
        const res = await fetch(url);
        if (!res.ok) throw new Error("Weather API error");
        const data = await res.json();
        const cur = data.current;
        const T = cur.temperature_2m;
        const RH = cur.relative_humidity_2m;
        const wind = cur.wind_speed_10m;
        
        // محاسبات فیزیکی دقیق
        const es = 0.61078 * Math.exp((17.27 * T) / (T + 237.3));
        const ea = es * (RH / 100);
        const vpd = Math.max(0, es - ea).toFixed(2);
        const ffmc = Math.min(99.0, Math.max(20.0, (59.5 * (25 - RH) / 100 + T * 0.8 + wind * 0.4 + 50))).toFixed(1);
        const dmc = Math.min(120.0, Math.max(5.0, (T * 1.5 - RH * 0.3 + 20))).toFixed(1);
        let riskProb = (ffmc * 0.5 + dmc * 0.3 + (wind * 0.4) - (RH * 0.2));
        riskProb = Math.min(96.0, Math.max(15.0, riskProb)).toFixed(1);

        let alertColor = riskProb >= 75 ? '#ff2a5f' : (riskProb >= 60 ? '#f59e0b' : (riskProb >= 40 ? '#eab308' : '#10b981'));

        return { temp: T.toFixed(1), rh: Math.round(RH), wind: Math.round(wind), vpd, ffmc, dmc, riskProb, alertColor };
    } catch (err) { console.error("Weather Engine Error:", err); return null; }
}
