from __future__ import annotations
from aiogram import Router, types
from aiogram.filters import CommandStart
from db import upsert_user

router = Router()

HELP = (
    "Привет! Я пришлю утреннюю сводку погоды с рекомендациями по одежде 👋\n\n"
    "Команды:\n"
    "/start — помощь\n"
    "/setcity <город> — установить город (например: /setcity Новосибирск)\n"
    "/time HH:MM — установить время рассылки (Asia/Novosibirsk)\n"
    "/subscribe — подписаться (по умолчанию 07:00)\n"
    "/unsubscribe — отписаться\n"
    "/now — прислать сводку сейчас\n"
    "/status — текущие настройки\n"
)

@router.message(CommandStart())
async def on_start(message: types.Message):
    upsert_user(message.from_user.id)
    await message.answer(HELP)
