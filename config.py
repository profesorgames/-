from __future__ import annotations
import os
from dataclasses import dataclass
from dotenv import load_dotenv
from zoneinfo import ZoneInfo

load_dotenv()

@dataclass(frozen=True)
class Settings:
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
    TIMEZONE: str = os.getenv("TIMEZONE", "Asia/Novosibirsk")
    YANDEX_WEATHER_API_KEY: str = os.getenv("YANDEX_WEATHER_API_KEY", "")
    GEOCODER_USER_AGENT: str = os.getenv("GEOCODER_USER_AGENT", "weather-bot/1.0")
    DATABASE_PATH: str = os.getenv("DATABASE_PATH", "weather.db")

    @property
    def tz(self) -> ZoneInfo:
        return ZoneInfo(self.TIMEZONE)

settings = Settings()
