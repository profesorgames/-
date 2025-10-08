from __future__ import annotations
import asyncio
import time
from typing import Optional, Tuple
import aiohttp
from config import settings

_GEOCODE_CACHE: dict[str, tuple[float, float, float]] = {}

async def geocode_city(city: str) -> Optional[Tuple[float, float]]:
    city_key = city.strip().lower()
    now = time.time()
    if city_key in _GEOCODE_CACHE:
        lat, lon, ts = _GEOCODE_CACHE[city_key]
        if now - ts < 7 * 24 * 3600:
            return lat, lon

    url = "https://nominatim.openstreetmap.org/search"
    params = {"q": city, "format": "json", "limit": 1}
    headers = {"User-Agent": settings.GEOCODER_USER_AGENT}

    await asyncio.sleep(1.0)

    timeout = aiohttp.ClientTimeout(total=10)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.get(url, params=params, headers=headers) as resp:
            if resp.status != 200:
                return None
            data = await resp.json()
            if not data:
                return None
            try:
                lat = float(data[0]["lat"])
                lon = float(data[0]["lon"])
            except Exception:
                return None

    _GEOCODE_CACHE[city_key] = (lat, lon, now)
    return lat, lon
