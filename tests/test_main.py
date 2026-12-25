import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import _build_weather_payload, app, describe_wmo_code


client = TestClient(app)

ROOT = Path(__file__).resolve().parent.parent


def test_health():
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}
    assert resp.headers["cache-control"] == "no-store"


def test_describe_wmo_code():
    assert describe_wmo_code(0) == ("맑음", "clear")
    assert describe_wmo_code(63) == ("비", "rain")
    assert describe_wmo_code(None) == ("정보 없음", "cloudy")


def test_build_weather_payload():
    sample_raw = {
        "timezone": "Asia/Seoul",
        "current": {
            "time": "2026-12-18T19:00",
            "temperature_2m": 3.4,
            "apparent_temperature": -0.2,
            "relative_humidity_2m": 55,
            "wind_speed_10m": 2.5,
            "wind_direction_10m": 315,
            "is_day": 0,
            "weather_code": 0,
        },
        "hourly": {
            "time": [f"2026-12-18T{h:02d}:00" for h in range(18, 24)]
            + [f"2026-12-19T{h:02d}:00" for h in range(0, 10)],
            "temperature_2m": [float(i) for i in range(16)],
            "weather_code": [0] * 16,
            "precipitation_probability": [10] * 16,
        },
        "daily": {
            "time": [f"2026-12-{18 + i}" for i in range(7)],
            "temperature_2m_max": [7.2] * 7,
            "temperature_2m_min": [-2.8] * 7,
            "weather_code": [1] * 7,
            "precipitation_probability_max": [20] * 7,
        },
    }
    loc = {"lat": 37.5665, "lon": 126.978, "city": "서울", "source": "ip"}
    payload = _build_weather_payload(sample_raw, loc)

    assert payload["location"]["city"] == "서울"
    assert payload["current"]["temp"] == 3
    assert payload["current"]["label"] == "맑음"
    assert payload["current"]["wind_direction"] == 315
    assert len(payload["hourly"]) == 12
    assert payload["hourly"][0]["hour"] == "19:00"
    assert len(payload["daily"]) == 7
    assert payload["daily"][0]["temp_max"] == 7
    assert payload["daily"][0]["temp_min"] == -3


@pytest.mark.skipif(
    not (ROOT / "dist" / "index.html").exists(),
    reason="frontend build not found (run `npm run build`)",
)
def test_serves_frontend_index():
    resp = client.get("/")
    assert resp.status_code == 200
    assert "nook-dash" in resp.text


@pytest.mark.skipif(
    not (ROOT / "dist" / "index.html").exists(),
    reason="frontend build not found (run `npm run build`)",
)
def test_frontend_cache_headers():
    for path in ("/", "/index.html", "/manifest.webmanifest", "/version.json"):
        resp = client.get(path)
        assert resp.status_code == 200, path
        assert resp.headers["cache-control"] == "no-store", path

    index_resp = client.get("/")
    asset_match = re.search(r'src="(/assets/[^"]+\.js)"', index_resp.text)
    assert asset_match is not None
    asset_resp = client.get(asset_match.group(1))
    assert asset_resp.status_code == 200
    assert asset_resp.headers["cache-control"] == "public, max-age=31536000, immutable"

    icon_resp = client.get("/favicon.svg")
    assert icon_resp.status_code == 200
    assert icon_resp.headers["cache-control"] == "public, max-age=86400"
