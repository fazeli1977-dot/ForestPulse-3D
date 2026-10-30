import json

import pytest
from shapely.geometry import shape

import app.services.firms_service as firms_service
from app.services.firms_service import (
    FirmsNotConfigured,
    FirmsServiceError,
    _parse_detections,
    _read_boundaries,
    _worldcover_tile_name,
    _filter_to_worldcover_tree_cover,
)


def test_firms_detections_are_filtered_to_verified_forest_polygon():
    forest = shape({
        "type": "Polygon",
        "coordinates": [[[50, 35], [52, 35], [52, 37], [50, 37], [50, 35]]],
    })
    csv_text = (
        "latitude,longitude,bright_ti4,bright_ti5,confidence,acq_date,acq_time,"
        "satellite,instrument,frp,daynight\n"
        "36,51,330,290,high,2026-10-28,1200,N,VIIRS,12.5,D\n"
        "36,53,330,290,high,2026-10-28,1200,N,VIIRS,12.5,D\n"
        "not-a-coordinate,51,330,290,low,2026-10-28,1200,N,VIIRS,1,D\n"
    )

    detections = _parse_detections(csv_text, forest, "VIIRS_NOAA21_NRT")

    assert len(detections) == 1
    assert detections[0]["latitude"] == 36
    assert detections[0]["longitude"] == 51
    assert detections[0]["frp"] == 12.5
    assert detections[0]["source"] == "VIIRS_NOAA21_NRT"


def test_boundary_requires_explicit_verification_and_provenance(tmp_path, monkeypatch):
    boundary_path = tmp_path / "forest.geojson"
    boundary_path.write_text(json.dumps({
        "type": "FeatureCollection",
        "features": [{
            "type": "Feature",
            "properties": {"region_id": "shastkolate"},
            "geometry": {
                "type": "Polygon",
                "coordinates": [[[50, 35], [52, 35], [52, 37], [50, 37], [50, 35]]],
            },
        }],
    }), encoding="utf-8")
    monkeypatch.setenv("FOREST_BOUNDARY_GEOJSON", str(boundary_path))
    monkeypatch.setenv("FOREST_BOUNDARY_SOURCE", "test authoritative source")
    monkeypatch.setenv("FOREST_BOUNDARY_VERSION", "2026")
    monkeypatch.setenv("FOREST_BOUNDARY_VERIFIED", "false")

    with pytest.raises(FirmsNotConfigured, match="not approved"):
        _read_boundaries()

    monkeypatch.setenv("FOREST_BOUNDARY_VERIFIED", "true")
    geometries, _ = _read_boundaries()
    assert set(geometries) == {"shastkolate"}
    assert geometries["shastkolate"].covers(shape({"type": "Point", "coordinates": [51, 36]}))


def test_invalid_or_unexpected_firms_response_fails_closed():
    forest = shape({
        "type": "Polygon",
        "coordinates": [[[50, 35], [52, 35], [52, 37], [50, 37], [50, 35]]],
    })

    with pytest.raises(FirmsServiceError, match="unexpected response"):
        _parse_detections("NASA FIRMS returned an error", forest, "VIIRS_NOAA21_NRT")


def test_worldcover_tile_name_uses_lower_left_three_degree_grid():
    assert _worldcover_tile_name(37.2, 51.3) == "N36E051"
    assert _worldcover_tile_name(-2.1, -74.5) == "S03W075"


def test_worldcover_filter_keeps_only_class_10_tree_cover(monkeypatch):
    detections = [
        {"latitude": 36.0, "longitude": 51.0},
        {"latitude": 36.0, "longitude": 53.0},
    ]

    class FakeDataset:
        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

        def sample(self, coordinates):
            return ([10] if longitude == 51.0 else [40] for longitude, _latitude in coordinates)

    monkeypatch.setattr(firms_service.rasterio, "open", lambda _path: FakeDataset())

    result = _filter_to_worldcover_tree_cover(detections)

    assert result == [detections[0]]


def test_worldcover_read_failure_withholds_all_fire_points(monkeypatch):
    def fail_open(_path):
        raise firms_service.rasterio.errors.RasterioIOError("Unavailable tile")

    monkeypatch.setattr(firms_service.rasterio, "open", fail_open)

    with pytest.raises(FirmsServiceError, match="detections were withheld"):
        _filter_to_worldcover_tree_cover([{"latitude": 36.0, "longitude": 51.0}])


def test_invalid_firms_key_is_reported_without_echoing_credential(monkeypatch):
    class FakeResponse:
        status_code = 400
        text = "Invalid MAP_KEY."

        def raise_for_status(self):
            request = firms_service.httpx.Request("GET", "https://firms.example.invalid")
            response = firms_service.httpx.Response(
                self.status_code,
                request=request,
                text=self.text,
            )
            raise firms_service.httpx.HTTPStatusError(
                "HTTP 400", request=request, response=response
            )

    class FakeClient:
        def __init__(self, **_kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

        def get(self, _url):
            return FakeResponse()

    monkeypatch.setattr(firms_service.httpx, "Client", FakeClient)

    with pytest.raises(FirmsNotConfigured, match="latest emailed key"):
        firms_service._request_firms_csv(
            "a" * 32,
            "51,36,52,37",
            1,
            ("VIIRS_NOAA21_NRT",),
        )
