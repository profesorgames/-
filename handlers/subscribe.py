from __future__ import annotations
from aiogram import Router, types
from aiogram.filters import Command
from db import get_user, set_subscribed, upsert_user
from scheduler import schedule_for_user, unschedule_for_user

router = Router()

@router.message(Command("subscribe"))
async def subscribe_cmd(message: types.Message):
    upsert_user(message.from_user.id)
    user = get_user(message.from_user.id)
    if not user or not user["city"] or user["lat"] is None or user["lon"] is None:
        await message.answer("Сначала укажи город: /setcity <город>")
        return
    if not user["send_time"]:
        from db import set_time
        set_time(message.from_user.id, "07:00")
        user = get_user(message.from_user.id)
    set_subscribed(message.from_user.id, 1)
    await schedule_for_user(message.bot, message.from_user.id)
    await message.answer(f"Подписка активирована ✅. Буду присылать сводку в {user['send_time']}.")

@router.message(Command("unsubscribe"))
async def unsubscribe_cmd(message: types.Message):
    upsert_user(message.from_user.id)
    set_subscribed(message.from_user.id, 0)
    await unschedule_for_user(message.bot, message.from_user.id)
    await message.answer("Подписка отключена. Чтобы включить — /subscribe")
