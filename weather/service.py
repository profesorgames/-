from __future__ import annotations
import time
from dataclasses import dataclass
from typing import Optional

from config import settings
from .yandex import fetch_yandex
from .openmeteo import fetch_openmeteo
from .format import format_report

@dataclass
class CacheItem:
    ts: float
    data: object

_WEATHER_CACHE: dict[tuple[str, float, float], CacheItem] = {}
_CACHE_TTL = 600  # 10 мин

def _cache_get(key):
    item = _WEATHER_CACHE.get(key)
    if not item:
        return None
    if time.time() - item.ts > _CACHE_TTL:
        _WEATHER_CACHE.pop(key, None)
        return None
    return item.data

def _cache_set(key, data):
    _WEATHER_CACHE[key] = CacheItem(ts=time.time(), data=data)

async def fetch_weather(lat: float, lon: float, city: str):
    if settings.YANDEX_WEATHER_API_KEY:
        key = ("yandex", round(lat, 4), round(lon, 4))
        cached = _cache_get(key)
        if cached:
            return cached
        y = await fetch_yandex(lat, lon, city)
        if y:
            _cache_set(key, y)
            return y

    key = ("openmeteo", round(lat, 4), round(lon, 4))
    cached = _cache_get(key)
    if cached:
        return cached
    o = await fetch_openmeteo(lat, lon, city)
    if o:
        _cache_set(key, o)
        return o
    raise RuntimeError("Не удалось получить погоду ни из одного источника")

async def get_weather_report(city: str, lat: float, lon: float) -> str:
    nw = await fetch_weather(lat, lon, city)
    return format_report(nw, tz=settings.tz)
