
from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message


router = Router()


@router.message(CommandStart())
async def pryvitannya(message: Message):

    await message.answer(
        "Привіт! 👋\n\n"
        "Я бот гри «Шпигун»!\n\n"
        "Додай мене до групового чату.\n\n"
        "У групі напиши /newgame.\n\n"
        "Тут ти отримуватимеш свої таємні ролі."
    )
