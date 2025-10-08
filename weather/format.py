from __future__ import annotations
from datetime import datetime
from zoneinfo import ZoneInfo
from .dressing import clothing_advice
from utils.text import wind_dir_to_ru_short, degrees_to_ru_short, emoji_for_condition

def format_report(nw, tz: ZoneInfo) -> str:
    now = datetime.now(tz)
    dow = ["Пн","Вт","Ср","Чт","Пт","Сб","Вс"][now.weekday()]
    hhmm = now.strftime("%H:%M")

    if nw.wind_dir_code:
        wind_dir = wind_dir_to_ru_short(nw.wind_dir_code)
    else:
        wind_dir = degrees_to_ru_short(nw.wind_dir_deg)

    precip_line = "—"
    if nw.precip_type == "rain":
        precip_line = "дождь"
    elif nw.precip_type == "snow":
        precip_line = "снег"
    if nw.precip_prob is not None:
        precip_line = (precip_line if precip_line != "—" else "осадки") + f", вер. {nw.precip_prob}%"

    emj = emoji_for_condition(nw.condition, nw.precip_prob)

    advice = clothing_advice(
        feels_like=nw.feels_like,
        precip_type=nw.precip_type,
        precip_prob=nw.precip_prob,
        wind_speed_ms=nw.wind_speed,
        uv_index=nw.uv_index
    )

    def fmt_t(v: float) -> str:
        s = f"{int(round(v))}"
        if v > 0:
            s = "+" + s
        return s + "°"

    wind_gust_txt = f" (порывы до {int(round(nw.wind_gust))})" if nw.wind_gust else ""
    pressure_txt = f"{nw.pressure_mm} мм рт. ст." if nw.pressure_mm is not None else "—"
    humidity_txt = f"{nw.humidity}%" if nw.humidity is not None else "—"

    text = (
        f"{nw.city} — {dow}, {now.strftime('%d %b')} {hhmm} ({tz.key})\n"
        f"{emj} Темп: {fmt_t(nw.temp)} (ощущается как {fmt_t(nw.feels_like)})\n"
        f"💨 Ветер: {nw.wind_speed:.1f} м/с{wind_gust_txt}, {wind_dir}\n"
        f"🌧️ Осадки: {precip_line}\n"
        f"🌡️ Давление: {pressure_txt}, влажн.: {humidity_txt}\n"
        f"👕 Рекомендация: {advice}\n"
        f"🪪 Источник: {nw.source}"
    )
    return text
