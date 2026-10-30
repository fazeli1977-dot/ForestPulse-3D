import pytest

@pytest.fixture(autouse=True)
def _isolate_unverified_default_env(monkeypatch):
    monkeypatch.setenv("FOREST_BOUNDARY_VERIFIED", "false")

from fastapi.testclient import TestClient

import app.main as main_module
from app.main import app


client = TestClient(app)


def test_health_reports_available_fire_layer_and_missing_lidar_and_forecast():
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "degraded"
    assert response.json()["data_mode"] == "partial"
    assert response.json()["layers"]["lidar_metrics"] == "unavailable"
    assert response.json()["layers"]["fire_risk_forecast"] == "unavailable"


def test_regions_have_names_but_no_unverified_coordinates_or_metrics():
    response = client.get("/api/hotspots")

    assert response.status_code == 200
    regions = response.json()["regions"]
    assert len(regions) == 15
    assert all(region["data_available"] is False for region in regions.values())
    assert all(
        region["boundary_status"] == "unverified"
        and set(region) == {"name", "data_available", "boundary_status"}
        for region in regions.values()
    )


def test_metrics_are_not_returned_without_verified_sources():
    response = client.get("/api/metrics", params={"hotspot": "shastkolate"})

    assert response.status_code == 503
    assert response.json()["data_mode"] == "unavailable"


def test_unknown_region_is_rejected_and_known_region_has_no_footprints():
    assert client.get("/api/metrics", params={"hotspot": "unknown"}).status_code == 404
    assert client.get("/api/lidar-footprints", params={"hotspot": "unknown"}).status_code == 404
    response = client.get("/api/lidar-footprints", params={"hotspot": "shastkolate"})
    assert response.status_code == 503
    assert response.json()["footprints"] == []


def test_fire_detection_and_fire_risk_are_unavailable_not_fabricated():
    detections = client.get("/api/fire-detections", params={"hotspot": "shastkolate"})
    risk = client.get("/api/fire-risk", params={"hotspot": "shastkolate"})

    assert detections.status_code == 503
    assert detections.json()["detections"] == []
    assert risk.status_code == 503
    assert risk.json()["risk_points"] == []


def test_all_listed_regions_remain_unavailable_without_verified_sources():
    regions = client.get("/api/hotspots").json()["regions"]

    for region_id in regions:
        for endpoint in ("metrics", "lidar-footprints", "fire-detections", "fire-risk"):
            response = client.get(f"/api/{endpoint}", params={"hotspot": region_id})
            assert response.status_code == 503, (region_id, endpoint)


def test_fire_detection_response_contains_only_verified_firms_results(monkeypatch):
    expected = [{
        "latitude": 36.0,
        "longitude": 51.0,
        "acq_date": "2026-10-28",
        "acq_time": "1200",
        "source": "VIIRS_NOAA21_NRT",
    }]
    monkeypatch.setattr(main_module, "get_firms_detections", lambda region_id, days: expected)

    response = client.get("/api/fire-detections", params={"hotspot": "shastkolate"})

    assert response.status_code == 200
    assert response.json()["data_mode"] == "live"
    assert response.json()["boundary_status"] == "verified"
    assert response.json()["detections"] == expected


def test_fire_detection_bbox_uses_worldcover_tree_cover_filter(monkeypatch):
    expected = [{
        "latitude": 36.0,
        "longitude": 51.0,
        "acq_date": "2026-10-28",
        "acq_time": "1200",
        "source": "VIIRS_NOAA21_NRT",
    }]
    monkeypatch.setattr(
        main_module,
        "get_firms_detections_for_bbox",
        lambda min_lat, min_lon, max_lat, max_lon, days: expected,
    )

    response = client.get(
        "/api/fire-detections",
        params={"min_lat": 36, "min_lon": 50, "max_lat": 37, "max_lon": 52},
    )

    assert response.status_code == 200
    assert response.json()["data_mode"] == "live"
    assert "ESA WorldCover 2021 class 10" in response.json()["forest_filter"]
    assert response.json()["detections"] == expected


def test_fire_detection_bbox_rejects_partial_or_unbounded_queries():
    partial = client.get(
        "/api/fire-detections",
        params={"min_lat": 36, "min_lon": 50, "max_lat": 37},
    )
    broad = client.get(
        "/api/fire-detections",
        params={"min_lat": 20, "min_lon": 30, "max_lat": 38, "max_lon": 52},
    )

    assert partial.status_code == 400
    assert partial.json()["detections"] == []
    assert broad.status_code == 400
    assert broad.json()["detections"] == []


def test_bbox_rejects_out_of_range_coordinates():
    response = client.get(
        "/api/lidar-profile-bbox",
        params={"min_lat": -91, "min_lon": 40, "max_lat": 36, "max_lon": 41},
    )

    assert response.status_code == 400


def test_bbox_does_not_create_satellite_shots_from_sample_templates():
    response = client.get(
        "/api/lidar-profile-bbox",
        params={"min_lat": 36.7, "min_lon": 54.3, "max_lat": 36.8, "max_lon": 54.4},
    )

    assert response.status_code == 503
    assert response.json()["data_mode"] == "unavailable"
    assert response.json()["shots"] == []


def test_transect_rejects_out_of_range_coordinates():
    response = client.get(
        "/api/transect",
        params={"start_lat": 91, "start_lon": 40, "end_lat": 36, "end_lon": 41},
    )

    assert response.status_code == 422


def test_transect_does_not_mix_real_elevation_with_generated_canopy_values():
    response = client.get(
        "/api/transect",
        params={"start_lat": 36.7, "start_lon": 54.3, "end_lat": 36.8, "end_lon": 54.4},
    )

    assert response.status_code == 503
    assert response.json()["data_mode"] == "unavailable"
    assert response.json()["points"] == []


def test_exports_are_disabled_without_verified_observations():
    assert client.get("/api/export/csv", params={"hotspot": "shastkolate"}).status_code == 503
    assert client.get("/api/export/geojson", params={"hotspot": "shastkolate"}).status_code == 503
