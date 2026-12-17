import asyncio

from aiogram import Bot, Dispatcher

from config import BOT_TOKEN
from routers import start, game


async def main():

    bot = Bot(token=BOT_TOKEN)

    dp = Dispatcher()

    dp.include_router(start.router)
    dp.include_router(game.router)

    print("Бот запущений!")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
