import asyncio
import os

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from dotenv import load_dotenv

from routers.start import router as start_router
from routers.lobby import router as lobby_router
from routers.gameplay import router as game_router


load_dotenv()

miy_token = os.getenv("MIY_TOKEN")

if not miy_token:
    raise ValueError("Не знайдено токен бота!")

bot = Bot(
    token=miy_token,
    default=DefaultBotProperties(
        parse_mode=ParseMode.HTML
    )
)

dp = Dispatcher()

dp.include_router(start_router)
dp.include_router(lobby_router)
dp.include_router(game_router)


async def main():

    print("Бот запущено!")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
