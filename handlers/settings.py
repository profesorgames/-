from __future__ import annotations
from aiogram import Router, types
from aiogram.filters import Command
from db import set_city, set_time, get_user, upsert_user
from weather.geocode import geocode_city
from utils.text import validate_time_hhmm
from scheduler import reschedule_for_user
from config import settings

router = Router()

@router.message(Command("setcity"))
async def set_city_cmd(message: types.Message):
    upsert_user(message.from_user.id)
    args = message.text.split(maxsplit=1)
    if len(args) < 2 or not args[1].strip():
        await message.answer("Укажи город: /setcity Новосибирск")
        return
    city = args[1].strip()
    await message.answer("Ищу координаты…")
    coords = await geocode_city(city)
    if not coords:
        await message.answer("Не удалось найти такой город. Попробуй точнее.")
        return
    lat, lon = coords
    set_city(message.from_user.id, city=city, lat=lat, lon=lon)
    await message.answer(f"Город сохранён: <b>{city}</b> (lat={lat:.4f}, lon={lon:.4f})", parse_mode="HTML")
    await reschedule_for_user(message.bot, message.from_user.id)

@router.message(Command("time"))
async def set_time_cmd(message: types.Message):
    upsert_user(message.from_user.id)
    args = message.text.split(maxsplit=1)
    if len(args) < 2 or not validate_time_hhmm(args[1]):
        await message.answer("Введи время в формате 24ч: /time HH:MM (например: /time 07:00)")
        return
    hhmm = args[1].strip()
    set_time(message.from_user.id, hhmm)
    await message.answer(f"Время рассылки сохранено: <b>{hhmm}</b> ({settings.TIMEZONE})", parse_mode="HTML")
    await reschedule_for_user(message.bot, message.from_user.id)

@router.message(Command("status"))
async def status_cmd(message: types.Message):
    user = get_user(message.from_user.id)
    if not user:
        await message.answer("Нет данных. Используй /setcity и /subscribe")
        return
    txt = (
        f"Настройки:\n"
        f"Город: {user['city'] or '—'}\n"
        f"Координаты: {user['lat'] or '—'}, {user['lon'] or '—'}\n"
        f"Время рассылки: {user['send_time'] or '07:00'} ({settings.TIMEZONE})\n"
        f"Подписка: {'активна' if user['is_subscribed'] else 'нет'}\n"
    )
    await message.answer(txt)
