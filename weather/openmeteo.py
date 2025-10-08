from __future__ import annotations
from dataclasses import dataclass
from typing import Optional
import aiohttp
from datetime import datetime, timezone

@dataclass
class NormalizedWeather:
    source: str
    city: str
    temp: float
    feels_like: float
    wind_speed: float
    wind_gust: Optional[float]
    wind_dir_code: Optional[str]
    wind_dir_deg: Optional[float]
    condition: Optional[str]
    precip_type: Optional[str]
    precip_prob: Optional[int]
    pressure_mm: Optional[int]
    humidity: Optional[int]
    uv_index: Optional[int]

WindUnit = "kmh"

def kmh_to_ms(x: float | None) -> Optional[float]:
    if x is None:
        return None
    return round(x / 3.6, 1)

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

async def fetch_openmeteo(lat: float, lon: float, city: str) -> Optional[NormalizedWeather]:
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,apparent_temperature,wind_speed_10m,wind_gusts_10m,wind_direction_10m,relative_humidity_2m,pressure_msl,precipitation,weather_code,uv_index",
        "hourly": "precipitation_probability",
        "timezone": "auto",
    }
    timeout = aiohttp.ClientTimeout(total=10)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        try:
            async with session.get(OPEN_METEO_URL, params=params) as resp:
                if resp.status != 200:
                    return None
                data = await resp.json()
        except Exception:
            return None

    cur = data.get("current", {})
    hourly = data.get("hourly", {})

    temp = float(cur.get("temperature_2m") or 0.0)
    feels_like = float(cur.get("apparent_temperature") or temp)
    wind_speed = kmh_to_ms(cur.get("wind_speed_10m")) or 0.0
    wind_gust = kmh_to_ms(cur.get("wind_gusts_10m"))
    wind_dir_deg = float(cur.get("wind_direction_10m")) if cur.get("wind_direction_10m") is not None else None
    humidity = int(cur.get("relative_humidity_2m")) if cur.get("relative_humidity_2m") is not None else None
    pressure_hpa = cur.get("pressure_msl")
    pressure_mm = int(round((pressure_hpa or 0) * 0.75006)) if pressure_hpa is not None else None
    uv_index = int(cur["uv_index"]) if cur.get("uv_index") is not None else None

    code = int(cur.get("weather_code") or 0)
    condition = {
        0: "clear", 1: "mainly_clear", 2: "partly_cloudy", 3: "overcast",
        45: "fog", 48: "depositing_rime_fog",
        51: "light_drizzle", 53: "drizzle", 55: "dense_drizzle",
        56: "freezing_drizzle", 57: "freezing_drizzle_dense",
        61: "light_rain", 63: "rain", 65: "heavy_rain",
        66: "freezing_rain", 67: "freezing_rain_heavy",
        71: "light_snow", 73: "snow", 75: "heavy_snow",
        77: "snow_grains",
        80: "rain_showers_light", 81: "rain_showers", 82: "rain_showers_heavy",
        85: "snow_showers_light", 86: "snow_showers_heavy",
        95: "thunderstorm",
        96: "thunderstorm_hail", 99: "thunderstorm_heavy_hail"
    }.get(code, "unknown")

    precip_type = None
    if code in (71,73,75,77,85,86):
        precip_type = "snow"
    elif code in (51,53,55,56,57,61,63,65,66,67,80,81,82,95,96,99):
        precip_type = "rain"

    precip_prob = None
    try:
        times = hourly.get("time", [])
        probs = hourly.get("precipitation_probability", [])
        if times and probs:
            now = datetime.now(timezone.utc)
            idx = min(range(len(times)), key=lambda i: abs(datetime.fromisoformat(times[i]).replace(tzinfo=timezone.utc) - now))
            precip_prob = int(probs[idx]) if probs[idx] is not None else None
    except Exception:
        pass

    return NormalizedWeather(
        source="Open-Meteo",
        city=city,
        temp=temp,
        feels_like=feels_like,
        wind_speed=wind_speed,
        wind_gust=wind_gust,
        wind_dir_code=None,
        wind_dir_deg=wind_dir_deg,
        condition=condition,
        precip_type=precip_type,
        precip_prob=precip_prob,
        pressure_mm=pressure_mm,
        humidity=humidity,
        uv_index=uv_index
    )
