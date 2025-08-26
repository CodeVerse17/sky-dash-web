# bot/main.py
import asyncio
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode


from .config import BOT_TOKEN
from .handlers import router
from . import db


async def main():
await db.init_db()


bot = Bot(BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()
dp.include_router(router)


print("Sky Dash bot ishga tushdi…")
await dp.start_polling(bot)


if __name__ == "__main__":
try:
asyncio.run(main())
except (KeyboardInterrupt, SystemExit):
print("Bot to'xtadi")

