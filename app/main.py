from __future__ import annotations

import ipaddress
import os
import time
from datetime import datetime
from typing import Any

import httpx
from fastapi import FastAPI, Query, Request, Response
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="iPad Mini Dashboard API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

NO_STORE_PATHS = {
    "/",
    "/index.html",
    "/manifest.webmanifest",
    "/version.json",
}
CACHEABLE_ICON_PATHS = {
    "/favicon.svg",
    "/icon-192.png",
    "/icon-512.png",
    "/apple-touch-icon.png",
}


@app.middleware("http")
async def set_cache_headers(request: Request, call_next):
    response = await call_next(request)
    path = request.url.path

    if path.startswith("/api/") or path in NO_STORE_PATHS:
        response.headers["Cache-Control"] = "no-store"
    elif path.startswith("/assets/"):
        if response.status_code < 400:
            response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
    elif path in CACHEABLE_ICON_PATHS and response.status_code < 400:
        response.headers["Cache-Control"] = "public, max-age=86400"

    return response


WEATHER_CACHE_TTL_SECONDS = int(os.getenv("WEATHER_CACHE_TTL", "600"))
GEO_CACHE_TTL_SECONDS = int(os.getenv("GEO_CACHE_TTL", "3600"))

DEFAULT_LOCATION = {
    "lat": float(os.getenv("DASH_LAT", "37.5665")),
    "lon": float(os.getenv("DASH_LON", "126.9780")),
    "city": os.getenv("DASH_CITY", "서울"),
    "source": "default",
}

_weather_cache: dict[tuple[float, float], tuple[float, dict[str, Any]]] = {}
_geo_cache: dict[str, tuple[float, dict[str, Any]]] = {}

WMO_CODE_MAP: dict[int, tuple[str, str]] = {
    0: ("맑음", "clear"),
    1: ("대체로 맑음", "mostly_clear"),
    2: ("구름 조금", "partly_cloudy"),
    3: ("흐림", "cloudy"),
    45: ("안개", "fog"),
    48: ("짙은 안개", "fog"),
    51: ("가벼운 이슬비", "drizzle"),
    53: ("이슬비", "drizzle"),
    55: ("강한 이슬비", "drizzle"),
    56: ("진눈깨비", "sleet"),
    57: ("강한 진눈깨비", "sleet"),
    61: ("약한 비", "rain"),
    63: ("비", "rain"),
    65: ("강한 비", "heavy_rain"),
    66: ("어는 비", "sleet"),
    67: ("강한 어는 비", "sleet"),
    71: ("약한 눈", "snow"),
    73: ("눈", "snow"),
    75: ("강한 눈", "heavy_snow"),
    77: ("싸락눈", "snow"),
    80: ("약한 소나기", "rain"),
    81: ("소나기", "rain"),
    82: ("강한 소나기", "heavy_rain"),
    85: ("약한 눈보라", "snow"),
    86: ("강한 눈보라", "heavy_snow"),
    95: ("뇌우", "thunder"),
    96: ("우박을 동반한 뇌우", "thunder"),
    99: ("강한 우박 뇌우", "thunder"),
}


def describe_wmo_code(code: int | None) -> tuple[str, str]:
    if code is None:
        return ("정보 없음", "cloudy")
    return WMO_CODE_MAP.get(code, ("흐림", "cloudy"))


def _is_public_ip(ip_str: str | None) -> bool:
    if not ip_str:
        return False
    try:
        ip_obj = ipaddress.ip_address(ip_str)
        return not (ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_reserved or ip_obj.is_link_local)
    except ValueError:
        return False


def _extract_client_ip(request: Request) -> str | None:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        candidate = forwarded.split(",")[0].strip()
        if _is_public_ip(candidate):
            return candidate
    if request.client and _is_public_ip(request.client.host):
        return request.client.host
    return None


async def resolve_location_by_ip(client_ip: str | None) -> dict[str, Any]:
    if os.getenv("DASH_LAT") and os.getenv("DASH_LON"):
        return {
            "lat": float(os.environ["DASH_LAT"]),
            "lon": float(os.environ["DASH_LON"]),
            "city": os.getenv("DASH_CITY", "설정된 위치"),
            "source": "env",
        }

    cache_key = client_ip or "server_public_ip"
    now = time.time()
    cached = _geo_cache.get(cache_key)
    if cached and (now - cached[0]) < GEO_CACHE_TTL_SECONDS:
        return cached[1]

    url = f"http://ip-api.com/json/{client_ip}" if client_ip else "http://ip-api.com/json/"
    params = {"fields": "status,country,regionName,city,lat,lon,timezone", "lang": "ko"}

    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
            if data.get("status") == "success" and data.get("lat") is not None and data.get("lon") is not None:
                city = data.get("city") or data.get("regionName") or data.get("country") or "현재 지역"
                result = {
                    "lat": float(data["lat"]),
                    "lon": float(data["lon"]),
                    "city": city,
                    "source": "ip",
                }
                _geo_cache[cache_key] = (now, result)
                return result
    except Exception:
        pass

    return DEFAULT_LOCATION.copy()


async def reverse_geocode_city(lat: float, lon: float) -> str:
    url = "https://api.bigdatacloud.net/data/reverse-geocode-client"
    params = {"latitude": lat, "longitude": lon, "localityLanguage": "ko"}
    try:
        async with httpx.AsyncClient(timeout=4.0) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
            city = data.get("city") or data.get("locality") or data.get("principalSubdivision")
            if city:
                return str(city)
    except Exception:
        pass
    return "현재 위치"


def _build_weather_payload(raw: dict[str, Any], location: dict[str, Any]) -> dict[str, Any]:
    current_raw = raw.get("current", {})
    current_code = current_raw.get("weather_code")
    current_label, current_icon = describe_wmo_code(current_code)

    hourly_raw = raw.get("hourly", {})
    hourly_times = hourly_raw.get("time", [])
    hourly_temps = hourly_raw.get("temperature_2m", [])
    hourly_codes = hourly_raw.get("weather_code", [])
    hourly_precip = hourly_raw.get("precipitation_probability", [])

    now_iso = current_raw.get("time") or datetime.now().strftime("%Y-%m-%dT%H:00")
    now_hour_prefix = now_iso[:13]

    start_idx = 0
    for idx, t in enumerate(hourly_times):
        if str(t)[:13] >= now_hour_prefix:
            start_idx = idx
            break

    hourly_items: list[dict[str, Any]] = []
    for idx in range(start_idx, min(start_idx + 12, len(hourly_times))):
        code = hourly_codes[idx] if idx < len(hourly_codes) else None
        label, icon = describe_wmo_code(code)
        time_str = str(hourly_times[idx])
        hour_label = time_str[11:16] if len(time_str) >= 16 else time_str
        hourly_items.append(
            {
                "time": time_str,
                "hour": hour_label,
                "temp": round(hourly_temps[idx]) if idx < len(hourly_temps) and hourly_temps[idx] is not None else None,
                "precip_prob": hourly_precip[idx] if idx < len(hourly_precip) else 0,
                "code": code,
                "label": label,
                "icon": icon,
            }
        )

    daily_raw = raw.get("daily", {})
    daily_times = daily_raw.get("time", [])
    daily_max = daily_raw.get("temperature_2m_max", [])
    daily_min = daily_raw.get("temperature_2m_min", [])
    daily_codes = daily_raw.get("weather_code", [])
    daily_precip = daily_raw.get("precipitation_probability_max", [])

    daily_items: list[dict[str, Any]] = []
    for idx, date_str in enumerate(daily_times[:7]):
        code = daily_codes[idx] if idx < len(daily_codes) else None
        label, icon = describe_wmo_code(code)
        daily_items.append(
            {
                "date": date_str,
                "temp_max": round(daily_max[idx]) if idx < len(daily_max) and daily_max[idx] is not None else None,
                "temp_min": round(daily_min[idx]) if idx < len(daily_min) and daily_min[idx] is not None else None,
                "precip_prob": daily_precip[idx] if idx < len(daily_precip) else 0,
                "code": code,
                "label": label,
                "icon": icon,
            }
        )

    return {
        "location": location,
        "updated_at": datetime.now().isoformat(timespec="seconds"),
        "timezone": raw.get("timezone", "Asia/Seoul"),
        "current": {
            "temp": round(current_raw["temperature_2m"]) if current_raw.get("temperature_2m") is not None else None,
            "apparent_temp": round(current_raw["apparent_temperature"]) if current_raw.get("apparent_temperature") is not None else None,
            "humidity": current_raw.get("relative_humidity_2m"),
            "wind_speed": current_raw.get("wind_speed_10m"),
            "wind_direction": current_raw.get("wind_direction_10m"),
            "is_day": bool(current_raw.get("is_day", 1)),
            "code": current_code,
            "label": current_label,
            "icon": current_icon,
        },
        "hourly": hourly_items,
        "daily": daily_items,
    }


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/weather")
async def get_weather(
    request: Request,
    response: Response,
    lat: float | None = Query(default=None, ge=-90.0, le=90.0),
    lon: float | None = Query(default=None, ge=-180.0, le=180.0),
) -> dict[str, Any]:
    response.headers["Cache-Control"] = "no-store"
    if lat is not None and lon is not None:
        city = await reverse_geocode_city(lat, lon)
        location = {"lat": lat, "lon": lon, "city": city, "source": "gps"}
    else:
        client_ip = _extract_client_ip(request)
        location = await resolve_location_by_ip(client_ip)

    cache_key = (round(location["lat"], 2), round(location["lon"], 2))
    now = time.time()
    cached = _weather_cache.get(cache_key)
    if cached and (now - cached[0]) < WEATHER_CACHE_TTL_SECONDS:
        payload = dict(cached[1])
        payload["cached"] = True
        return payload

    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": location["lat"],
        "longitude": location["lon"],
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,is_day,weather_code,wind_speed_10m,wind_direction_10m",
        "hourly": "temperature_2m,weather_code,precipitation_probability",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
        "timezone": "auto",
        "wind_speed_unit": "ms",
        "forecast_days": 7,
    }

    async with httpx.AsyncClient(timeout=8.0) as client:
        resp = await client.get(url, params=params)
        resp.raise_for_status()
        raw = resp.json()

    payload = _build_weather_payload(raw, location)
    payload["cached"] = False
    _weather_cache[cache_key] = (now, payload)
    return payload


# Vite builds the SPA into `dist/` at the project root. Registering it as a
# low-priority frontend keeps API routes first and lets Vercel promote the same
# build to its CDN in production. `check_dir=False` keeps local API-only runs
# working before the first frontend build.
app.frontend("/", directory="dist", check_dir=False)
