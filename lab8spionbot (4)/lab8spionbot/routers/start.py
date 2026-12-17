from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

router = Router()


@router.message(Command("start"))
async def start_command(message: Message):
    await message.answer(
        "Привіт! 👋\n\n"
        "Я бот для гри «Шпигун» 🕵️\n\n"
        "Щоб грати, потрібно:\n"
        "1. Додати мене в групу.\n"
        "2. Написати /newgame.\n"
        "3. Приєднатися до гри.\n\n"
        "Після цього організатор зможе "
        "запустити гру командою /startgame."
    )
