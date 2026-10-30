from app.services.ecophys_synoptic_service import (
    compute_synoptic_foehn_index,
    compute_topographic_hazard,
    compute_ecophys_layers
)

def test_synoptic_foehn_active():
    res = compute_synoptic_foehn_index(temp_c=30.0, rh_pct=18.0, wind_kmh=35.0)
    assert res["is_foehn_active"] is True
    assert res["atmospheric_dryness"] == "Critical"
    assert res["foehn_risk_index"] >= 50.0

def test_topographic_chimney_effect():
    res = compute_topographic_hazard(elevation_m=1200.0, slope_deg=35.0, aspect_deg=180.0)
    assert res["chimney_effect_hazard"] == "Severe"
    assert res["slope_spread_multiplier"] > 1.5
    assert res["solar_insolation_factor"] == 1.0

def test_compute_ecophys_layers_structure():
    res = compute_ecophys_layers(lat=36.55, lon=51.50, elevation=600.0)
    assert res["status"] == "success"
    assert "composite_fhi" in res
    assert "layer_1_moisture" in res
    assert "layer_2_thermal" in res
    assert "layer_3_synoptic" in res
    assert "layer_4_topography" in res

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_ecophys_api_endpoint():
    response = client.get("/api/v1/ecophys-layers?lat=36.6&lon=51.4&elevation=850")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["layer_4_topography"]["elevation_m"] == 850.0
