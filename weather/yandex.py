from __future__ import annotations
from dataclasses import dataclass
from typing import Optional
import aiohttp
from config import settings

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

YANDEX_URL = "https://api.weather.yandex.ru/v2/informers"

async def fetch_yandex(lat: float, lon: float, city: str) -> Optional[NormalizedWeather]:
    if not settings.YANDEX_WEATHER_API_KEY:
        return None
    headers = {"X-Yandex-API-Key": settings.YANDEX_WEATHER_API_KEY}
    params = {"lat": lat, "lon": lon, "lang": "ru_RU"}
    timeout = aiohttp.ClientTimeout(total=10)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        try:
            async with session.get(YANDEX_URL, headers=headers, params=params) as resp:
                if resp.status != 200:
                    return None
                data = await resp.json()
        except Exception:
            return None

    fact = data.get("fact", {}) if isinstance(data, dict) else {}
    temp = float(fact.get("temp")) if fact.get("temp") is not None else 0.0
    feels_like = float(fact.get("feels_like")) if fact.get("feels_like") is not None else temp
    wind_speed = float(fact.get("wind_speed") or 0.0)
    wind_gust = float(fact["wind_gust"]) if fact.get("wind_gust") is not None else None
    wind_dir_code = fact.get("wind_dir")
    condition = fact.get("condition")
    pressure_mm = int(fact["pressure_mm"]) if fact.get("pressure_mm") is not None else None
    humidity = int(fact["humidity"]) if fact.get("humidity") is not None else None

    precip_type = None
    if condition:
        if "snow" in condition:
            precip_type = "snow"
        elif "rain" in condition:
            precip_type = "rain"

    return NormalizedWeather(
        source="Яндекс.Погода",
        city=city,
        temp=temp,
        feels_like=feels_like,
        wind_speed=wind_speed,
        wind_gust=wind_gust,
        wind_dir_code=wind_dir_code,
        wind_dir_deg=None,
        condition=condition,
        precip_type=precip_type,
        precip_prob=None,
        pressure_mm=pressure_mm,
        humidity=humidity,
        uv_index=None,
    )
