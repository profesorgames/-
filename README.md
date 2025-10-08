# Telegram Weather Bot (Aiogram 3 + APScheduler)

Ежедневная сводка погоды с рекомендациями по одежде. TZ: **Asia/Novosibirsk**. 
Источник: Яндекс.Погода (если задан ключ) или Open-Meteo (фолбэк).

## Команды
- `/start` — помощь
- `/setcity <город>` — установить город (пример: `/setcity Новосибирск`)
- `/time HH:MM` — время рассылки (в TZ Asia/Novosibirsk, формат 24ч)
- `/subscribe` — подписаться на ежедневную рассылку (по умолчанию 07:00)
- `/unsubscribe` — отписаться
- `/now` — прислать сводку сейчас
- `/status` — текущие настройки

## Быстрый старт (VPS без Docker)
```bash
# на сервере
sudo apt update && sudo apt -y install python3 python3-venv git
git clone <ВАШ_РЕПОЗИТОРИЙ> /opt/weather_bot
cd /opt/weather_bot
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env && nano .env   # заполните (BOT_TOKEN и т.д.)
python bot.py  # пробный запуск
```

### Автозапуск через systemd
```bash
sudo cp systemd/telegram-weather.service /etc/systemd/system/telegram-weather.service
sudo systemctl daemon-reload
sudo systemctl enable telegram-weather
sudo systemctl start telegram-weather
sudo systemctl status telegram-weather
```

## Docker
```bash
cp .env.example .env && nano .env
docker compose up -d --build
```

## API
- Яндекс.Погода: `GET https://api.weather.yandex.ru/v2/informers?lat=<lat>&lon=<lon>&lang=ru_RU`, заголовок: `X-Yandex-API-Key: <ключ>`
- Open-Meteo: `GET https://api.open-meteo.com/v1/forecast?...`

## Тест-кейсы
- `/setcity Новосибирск` → координаты сохраняются
- `/subscribe` → задача на 07:00 создаётся
- `/time 08:30` → задача переносится
- `/now` → актуальная сводка приходит
- без `YANDEX_WEATHER_API_KEY` → используется Open-Meteo
- неверный город → дружелюбная ошибка
- нет сети → дружелюбная ошибка, повтор позже (кэш на 10 минут)

## Как добавить второго бота на тот же сервер
1. Скопируйте проект:
   ```bash
   cp -r /opt/weather_bot /opt/weather_bot2
   ```
2. Создайте новый `.env` со вторым `BOT_TOKEN` (и при желании другим `DATABASE_PATH`).  
3. Скопируйте unit и измените пути/название:
   ```bash
   sudo cp /etc/systemd/system/telegram-weather.service /etc/systemd/system/telegram-weather-2.service
   sudo nano /etc/systemd/system/telegram-weather-2.service
   # поменяйте WorkingDirectory=/opt/weather_bot2 и EnvironmentFile=/opt/weather_bot2/.env
   sudo systemctl daemon-reload
   sudo systemctl enable telegram-weather-2
   sudo systemctl start telegram-weather-2
   ```
