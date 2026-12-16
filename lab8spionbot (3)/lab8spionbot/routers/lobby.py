
from aiogram import Router
from aiogram import F
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.types import CallbackQuery

from game_logic import igry
from game_logic import kimnaty_gravciv
from game_logic import stvoryty_kod
from game_logic import tekst_lobi
from game_logic import knopky_lobi

from routers.gameplay import pochaty_raund


router = Router()


@router.message(Command("newgame"))
async def nova_gra(message: Message):

    if message.chat.type not in ("group", "supergroup"):

        await message.answer(
            "Створювати гру потрібно в групі!"
        )
        return

    id_gravcya = message.from_user.id

    if id_gravcya in kimnaty_gravciv:

        await message.answer(
            "Ти вже береш участь в іншій грі!"
        )
        return

    kod = stvoryty_kod()

    igry[kod] = {
        "host": id_gravcya,
        "chat_id": message.chat.id,
        "gravci": {
            id_gravcya: {
                "name": message.from_user.full_name,
                "username": message.from_user.username
            }
        },
        "status": "lobby",
        "lokaciya": None,
        "shpygun": None,
        "votes": {},
        "turn": 0,
        "rounds": 0,
        "phase": None,
        "phase_token": 0,
        "timer_task": None,
        "message_id": None,
        "vote_message": None
    }

    kimnaty_gravciv[id_gravcya] = kod

    msg = await message.answer(
        tekst_lobi(kod),
        reply_markup=knopky_lobi(kod)
    )

    igry[kod]["message_id"] = msg.message_id


@router.callback_query(F.data.startswith("join:"))
async def pryyednatisya(callback: CallbackQuery):

    kod = callback.data.split(":")[1]

    if kod not in igry:

        await callback.answer(
            "Кімнату не знайдено!",
            show_alert=True
        )
        return

    kimnata = igry[kod]

    if kimnata["status"] != "lobby":

        await callback.answer(
            "Гра вже почалася!",
            show_alert=True
        )
        return

    id_gravcya = callback.from_user.id

    if id_gravcya in kimnaty_gravciv:

        await callback.answer(
            "Ти вже береш участь в іншій грі!",
            show_alert=True
        )
        return

    kimnata["gravci"][id_gravcya] = {
        "name": callback.from_user.full_name,
        "username": callback.from_user.username
    }

    kimnaty_gravciv[id_gravcya] = kod

    await callback.answer("Ти приєднався до гри!")

    await callback.message.edit_text(
        tekst_lobi(kod),
        reply_markup=knopky_lobi(kod)
    )

    try:

        await callback.bot.send_message(
            id_gravcya,
            "Ти приєднався до гри!\n\n"
            "Натисни /start у приватному чаті "
            "з ботом, щоб отримувати ролі."
        )

    except Exception:

        pass


@router.callback_query(F.data.startswith("start:"))
async def start_gri(callback: CallbackQuery):

    kod = callback.data.split(":")[1]

    if kod not in igry:

        await callback.answer(
            "Кімнату не знайдено!",
            show_alert=True
        )
        return

    kimnata = igry[kod]

    if callback.from_user.id != kimnata["host"]:

        await callback.answer(
            "Почати гру може тільки хост!",
            show_alert=True
        )
        return

    if len(kimnata["gravci"]) < 3:

        await callback.answer(
            "Потрібно мінімум 3 гравці!",
            show_alert=True
        )
        return

    nevidkryti = []

    for id_gravcya in kimnata["gravci"]:

        try:

            await callback.bot.send_message(
                id_gravcya,
                "🎮 Перевірка підключення до гри."
            )

        except Exception:

            nevidkryti.append(
                kimnata["gravci"][id_gravcya]["name"]
            )

    if nevidkryti:

        await callback.answer(
            "Не всі відкрили приватний чат!",
            show_alert=True
        )

        await callback.message.answer(
            "⚠️ Ці гравці повинні відкрити бота "
            "та натиснути /start:\n\n"
            + "\n".join(nevidkryti)
        )
        return

    await callback.answer("Гра починається!")

    await pochaty_raund(callback.bot, kod)

    await callback.message.edit_text(
        "🎮 <b>ГРА РОЗПОЧАЛАСЯ!</b>\n\n"
        "Ролі надіслані в особисті повідомлення.\n\n"
        "Спілкуйтеся та шукайте шпигуна!"
    )
