from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.exceptions import TelegramForbiddenError

from keyboards import join_keyboard
from locations import get_random_location, choose_spy

router = Router()

games = {}


@router.message(Command("newgame"))
async def new_game(message: Message):

    chat_id = message.chat.id

    if chat_id in games:
        await message.answer("Гра вже створена!")
        return

    games[chat_id] = {
        "players": {},
        "location": None,
        "spy": None,
        "started": False
    }

    await message.answer(
        "🕵️ Нова гра «Шпигун» створена!\n\n"
        "Натискайте кнопку нижче, щоб приєднатися.",
        reply_markup=join_keyboard()
    )


@router.callback_query(F.data == "join_game")
async def join_game(callback: CallbackQuery):

    chat_id = callback.message.chat.id
    user = callback.from_user

    if chat_id not in games:
        await callback.answer("Гру ще не створено!", show_alert=True)
        return

    game = games[chat_id]

    if game["started"]:
        await callback.answer("Гра вже почалася!", show_alert=True)
        return

    game["players"][user.id] = user.full_name

    await callback.answer("Ти приєднався до гри!")

    await callback.message.answer(
        f"✅ {user.full_name} приєднався!\n"
        f"Кількість гравців: {len(game['players'])}"
    )


@router.message(Command("startgame"))
async def start_game(message: Message, bot: Bot):

    chat_id = message.chat.id

    if chat_id not in games:
        await message.answer("Спочатку створи гру: /newgame")
        return

    game = games[chat_id]

    if game["started"]:
        await message.answer("Гра вже почалася!")
        return

    players = game["players"]

    if len(players) < 3:
        await message.answer("Для гри потрібно мінімум 3 гравці!")
        return

    location = get_random_location()
    spy = choose_spy(players)

    game["location"] = location
    game["spy"] = spy
    game["started"] = True

    failed_players = []

    for player_id, name in players.items():

        try:
            if player_id == spy:
                await bot.send_message(
                    player_id,
                    "🕵️ Ти ШПИГУН!\n\n"
                    "Тобі потрібно здогадатися, "
                    "яка локація випала іншим гравцям."
                )
            else:
                await bot.send_message(
                    player_id,
                    f"🎉 Ти звичайний гравець!\n\n"
                    f"Твоя локація: 📍 {location}\n\n"
                    "Не розповідай її шпигуну!"
                )

        except TelegramForbiddenError:
            failed_players.append(name)

    if failed_players:
        await message.answer(
            "⚠️ Не вдалося надіслати особисті повідомлення:\n"
            + ", ".join(failed_players)
            + "\n\nЦі гравці повинні спочатку написати боту /start."
        )

    await message.answer(
        "🎮 Гра почалася!\n\n"
        "Усі отримали свої ролі.\n"
        "Ставте запитання одне одному та спробуйте знайти шпигуна!\n\n"
        "Коли захочете завершити гру, напишіть /endgame."
    )


@router.message(Command("endgame"))
async def end_game(message: Message):

    chat_id = message.chat.id

    if chat_id not in games:
        await message.answer("Зараз немає активної гри.")
        return

    game = games[chat_id]

    if not game["started"]:
        await message.answer("Гра ще не почалася.")
        return

    spy_id = game["spy"]
    spy_name = game["players"][spy_id]
    location = game["location"]

    await message.answer(
        f"🏁 Гру завершено!\n\n"
        f"🕵️ Шпигун: {spy_name}\n"
        f"📍 Локація: {location}\n\n"
        "Дякую за гру! ❤️"
    )

    del games[chat_id]
