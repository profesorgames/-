from __future__ import annotations
import re

TIME_RE = re.compile(r"^(?:[01]\d|2[0-3]):[0-5]\d$")

def validate_time_hhmm(s: str) -> bool:
    return bool(TIME_RE.match(s.strip()))

def parse_time_hhmm(s: str) -> tuple[int, int]:
    hh, mm = s.strip().split(":")
    return int(hh), int(mm)

def wind_dir_to_ru_short(code: str | None) -> str:
    mapping = {
        "n":"С", "ne":"СВ", "e":"В", "se":"ЮВ",
        "s":"Ю", "sw":"ЮЗ", "w":"З", "nw":"СЗ"
    }
    if not code:
        return "—"
    return mapping.get(code.lower(), code.upper())

def degrees_to_ru_short(deg: float | None) -> str:
    if deg is None:
        return "—"
    xs = ["С", "ССВ", "СВ", "ВСВ", "В", "ВЮВ", "ЮВ", "ЮЮВ", "Ю", "ЮЮЗ", "ЮЗ", "ЗЮЗ", "З", "ЗСЗ", "СЗ", "ССЗ"]
    idx = int((deg % 360) / 22.5 + 0.5) % 16
    simplify = {"ССВ":"СВ","ВСВ":"В","ВЮВ":"ЮВ","ЮЮВ":"Ю","ЮЮЗ":"Ю","ЗЮЗ":"З","ЗСЗ":"СЗ","ССЗ":"СЗ"}
    base = xs[idx]
    return simplify.get(base, base)

def emoji_for_condition(condition: str | None, precip_prob: int | None) -> str:
    c = (condition or "").lower()
    if "snow" in c or c == "light_snow" or c == "snowfall" or "снег" in c:
        return "❄️"
    if "rain" in c or "дожд" in c:
        return "🌧️"
    if "thunder" in c:
        return "⛈️"
    if "cloud" in c or "overcast" in c or "пасмур" in c:
        return "☁️"
    if (precip_prob or 0) >= 60:
        return "🌦️"
    return "☀️"
