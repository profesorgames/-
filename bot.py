from __future__ import annotations
import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties

from config import settings
from utils.logging import setup_logging
from handlers import start as h_start, settings as h_settings, subscribe as h_sub, now as h_now
from scheduler import setup_scheduler, schedule_all_on_start

async def make_dispatcher() -> Dispatcher:
    dp = Dispatcher()
    dp.include_router(h_start.router)
    dp.include_router(h_settings.router)
    dp.include_router(h_sub.router)
    dp.include_router(h_now.router)
    return dp

async def main():
    setup_logging(logging.INFO)
    if not settings.BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN не задан в .env")

    bot = Bot(settings.BOT_TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
    dp = await make_dispatcher()

    setup_scheduler()
    await schedule_all_on_start(bot)

    logging.info("Бот запущен. Ожидаю сообщения…")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
