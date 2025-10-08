from __future__ import annotations
import logging
from typing import Optional
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from config import settings
from db import get_user, iter_subscribed
from weather.service import get_weather_report

logger = logging.getLogger(__name__)
scheduler: Optional[AsyncIOScheduler] = None

def setup_scheduler() -> AsyncIOScheduler:
    global scheduler
    if scheduler is None:
        scheduler = AsyncIOScheduler(timezone=settings.tz)
        scheduler.start()
    return scheduler

def job_id_for(user_id: int) -> str:
    return f"daily_{user_id}"

async def send_daily(bot, user_id: int):
    user = get_user(user_id)
    if not user or not user["is_subscribed"]:
        return
    if not user["city"] or user["lat"] is None or user["lon"] is None:
        return
    try:
        text = await get_weather_report(city=user["city"], lat=float(user["lat"]), lon=float(user["lon"]))
        await bot.send_message(chat_id=user_id, text=text)
    except Exception as e:
        logger.exception("Ошибка при отправке сводки пользователю %s: %s", user_id, e)

async def schedule_for_user(bot, user_id: int):
    s = setup_scheduler()
    user = get_user(user_id)
    if not user or not user["send_time"]:
        return
    await unschedule_for_user(bot, user_id)
    hh, mm = user["send_time"].split(":")
    s.add_job(send_daily, "cron", id=job_id_for(user_id), hour=int(hh), minute=int(mm), args=[bot, user_id], replace_existing=True)
    logging.info("Запланирована рассылка %s в %s (%s)", user_id, user["send_time"], settings.TIMEZONE)

async def reschedule_for_user(bot, user_id: int):
    await schedule_for_user(bot, user_id)

async def unschedule_for_user(bot, user_id: int):
    s = setup_scheduler()
    jid = job_id_for(user_id)
    try:
        s.remove_job(jid)
        logging.info("Удалена задача %s", jid)
    except Exception:
        pass

async def schedule_all_on_start(bot):
    s = setup_scheduler()
    for row in iter_subscribed():
        try:
            hh, mm = (row["send_time"] or "07:00").split(":")
            s.add_job(send_daily, "cron", id=job_id_for(row["user_id"]), hour=int(hh), minute=int(mm), args=[bot, row["user_id"]], replace_existing=True)
            logging.info("Стартовая задача для %s на %s добавлена", row["user_id"], row["send_time"] or "07:00")
        except Exception as e:
            logging.exception("Не удалось запланировать для %s: %s", row["user_id"], e)
