from __future__ import annotations
from aiogram import Router, types
from aiogram.filters import Command
from db import get_user, upsert_user
from weather.service import get_weather_report

router = Router()

@router.message(Command("now"))
async def now_cmd(message: types.Message):
    upsert_user(message.from_user.id)
    user = get_user(message.from_user.id)
    if not user or not user["city"] or user["lat"] is None or user["lon"] is None:
        await message.answer("Сначала укажи город: /setcity <город>")
        return
    try:
        text = await get_weather_report(city=user["city"], lat=float(user["lat"]), lon=float(user["lon"]))
        await message.answer(text)
    except Exception:
        await message.answer("Не удалось получить погоду. Попробуй позже 🙏")
