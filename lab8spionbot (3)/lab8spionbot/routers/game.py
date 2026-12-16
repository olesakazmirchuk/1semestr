import random
import asyncio

from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.exceptions import TelegramForbiddenError

from game_logic import igry, kimnaty_gravciv
from game_logic import lokacii, zapytannya
from game_logic import knopky_gravcya, knopky_hosta
from game_logic import knopky_lokaciy
from game_logic import spysok_gravciv, knopka_start

from game_process import CHAS_GRY
from game_process import timery, tekst_hodu
from game_process import timer_game, finish_game
from game_process import start_voting

router = Router()


@router.callback_query(F.data == "start_game")
async def pochaty_gru(callback: CallbackQuery):
    id_g = callback.from_user.id

    if id_g not in kimnaty_gravciv:
        await callback.answer("Кімнату не знайдено!", show_alert=True)
        return

    kod = kimnaty_gravciv[id_g]
    kimnata = igry[kod]

    if kimnata["host"] != id_g:
        await callback.answer(
            "Тільки хост може почати гру!",
            show_alert=True
        )
        return

    if kimnata["status"] != "lobby":
        await callback.answer("Гра вже почалася!", show_alert=True)
        return

    if len(kimnata["gravci"]) < 3:
        await callback.answer(
            "Потрібно мінімум 3 гравці!",
            show_alert=True
        )
        return

    kimnata["lokaciya"] = random.choice(lokacii)
    spysok_id = list(kimnata["gravci"].keys())
    kimnata["shpygun"] = random.choice(spysok_id)

    kimnata["status"] = "game"
    kimnata["turn"] = 0
    kimnata["remaining"] = CHAS_GRY
    kimnata["paused"] = False
    kimnata["votes"] = {}

    await callback.answer("Гра почалася!")

    for id_uchasnyka in kimnata["gravci"]:
        try:
            if id_uchasnyka == kimnata["shpygun"]:
                rol = (
                    "🕵️ ТИ — ШПИГУН!\n\n"
                    "Твоє завдання — вгадати локацію "
                    "та не видати себе."
                )
            else:
                rol = (
                    f"📍 Твоя локація: {kimnata['lokaciya']}\n\n"
                    "Ти — мирний житель. Знайди шпигуна!"
                )

            await callback.bot.send_message(
                id_uchasnyka,
                "🎮 ГРА ПОЧАЛАСЯ!\n\n"
                "Задавайте один одному запитання по черзі.\n\n"
                f"{rol}\n\n"
                "⏱ Час гри: 6 хвилин.",
                reply_markup=knopky_gravcya()
            )

        except TelegramForbiddenError:
            pass

    await callback.message.edit_text(
        "🎮 ГРА ТРИВАЄ!\n\n"
        f"{tekst_hodu(kod)}\n\n"
        "⏱ Залишилося 6 хвилин.",
        reply_markup=knopky_hosta()
    )

    timery[kod] = asyncio.create_task(
        timer_game(callback.bot, kod)
    )


@router.callback_query(F.data == "hint")
async def pidkazka(callback: CallbackQuery):
    id_g = callback.from_user.id

    if id_g not in kimnaty_gravciv:
        await callback.answer("Гру не знайдено!", show_alert=True)
        return

    kod = kimnaty_gravciv[id_g]

    if igry[kod]["status"] != "game":
        await callback.answer("Гра не триває!", show_alert=True)
        return

    await callback.answer()

    await callback.message.answer(
        f"💡 ПІДКАЗКА:\n\n❓ {random.choice(zapytannya)}"
    )


@router.callback_query(F.data == "guess")
async def vgadaty_lokaciyu(callback: CallbackQuery):
    id_g = callback.from_user.id

    if id_g not in kimnaty_gravciv:
        await callback.answer("Гру не знайдено!", show_alert=True)
        return

    kod = kimnaty_gravciv[id_g]
    kimnata = igry[kod]

    if kimnata["status"] != "game":
        await callback.answer("Гра не триває!", show_alert=True)
        return

    if id_g != kimnata["shpygun"]:
        await callback.answer("Ти не шпигун!", show_alert=True)
        return

    await callback.answer()

    await callback.message.answer(
        "🕵️ Обери правильну локацію:",
        reply_markup=knopky_lokaciy()
    )


@router.callback_query(F.data.startswith("location:"))
async def pereviryty_lokaciyu(callback: CallbackQuery):
    id_g = callback.from_user.id

    if id_g not in kimnaty_gravciv:
        await callback.answer("Гру не знайдено!", show_alert=True)
        return

    kod = kimnaty_gravciv[id_g]
    kimnata = igry[kod]

    if kimnata["status"] != "game":
        await callback.answer("Гра завершена!", show_alert=True)
        return

    if id_g != kimnata["shpygun"]:
        await callback.answer("Ти не шпигун!", show_alert=True)
        return

    nomer = int(callback.data.split(":")[1])

    if nomer < 0 or nomer >= len(lokacii):
        await callback.answer("Неправильна локація!", show_alert=True)
        return

    await callback.answer()

    if lokacii[nomer] == kimnata["lokaciya"]:
        await finish_game(
            callback.bot,
            kod,
            "Шпигун",
            "🎯 Шпигун правильно вгадав локацію!"
        )
    else:
        await finish_game(
            callback.bot,
            kod,
            "Мирні жителі",
            "❌ Шпигун неправильно вгадав локацію!"
        )


@router.callback_query(F.data == "next_turn")
async def nastupnyy_hid(callback: CallbackQuery):
    id_g = callback.from_user.id

    if id_g not in kimnaty_gravciv:
        await callback.answer("Кімнату не знайдено!", show_alert=True)
        return

    kod = kimnaty_gravciv[id_g]
    kimnata = igry[kod]

    if kimnata["host"] != id_g:
        await callback.answer("Тільки хост керує ходами!", show_alert=True)
        return

    if kimnata["status"] != "game":
        await callback.answer("Гра не триває!", show_alert=True)
        return

    if kimnata["paused"]:
        await callback.answer("Спочатку зніми паузу!", show_alert=True)
        return

    kimnata["turn"] += 1

    await callback.answer("Хід змінено!")

    await callback.message.edit_text(
        "🎮 ГРА ТРИВАЄ!\n\n"
        f"{tekst_hodu(kod)}\n\n"
        f"⏱ Залишилося {kimnata['remaining']} секунд.",
        reply_markup=knopky_hosta()
    )

    for id_uchasnyka in kimnata["gravci"]:
        await callback.bot.send_message(
            id_uchasnyka,
            f"🔄 ЗМІНА ХОДУ!\n\n{tekst_hodu(kod)}"
        )


@router.callback_query(F.data == "pause")
async def pauza(callback: CallbackQuery):
    id_g = callback.from_user.id

    if id_g not in kimnaty_gravciv:
        await callback.answer("Кімнату не знайдено!", show_alert=True)
        return

    kod = kimnaty_gravciv[id_g]
    kimnata = igry[kod]

    if kimnata["host"] != id_g:
        await callback.answer("Тільки хост керує таймером!", show_alert=True)
        return

    if kimnata["status"] != "game":
        await callback.answer("Гра не триває!", show_alert=True)
        return

    kimnata["paused"] = not kimnata["paused"]

    if kimnata["paused"]:
        tekst = "Гру поставлено на паузу."
    else:
        tekst = "Гру продовжено."

    await callback.answer(tekst, show_alert=True)


@router.callback_query(F.data == "vote_start")
async def golosuvannya(callback: CallbackQuery):
    id_g = callback.from_user.id

    if id_g not in kimnaty_gravciv:
        await callback.answer("Кімнату не знайдено!", show_alert=True)
        return

    kod = kimnaty_gravciv[id_g]

    if igry[kod]["host"] != id_g:
        await callback.answer(
            "Тільки хост може почати голосування!",
            show_alert=True
        )
        return

    await callback.answer("Голосування почалося!")

    await start_voting(callback.bot, kod)


@router.callback_query(F.data == "replay")
async def povtoryty_gru(callback: CallbackQuery):
    id_g = callback.from_user.id
    kod = kimnaty_gravciv.get(id_g)

    if kod is None or kod not in igry:
        await callback.answer("Кімнату не знайдено!", show_alert=True)
        return

    kimnata = igry[kod]

    if kimnata["host"] != id_g:
        await callback.answer("Тільки хост може почати нову гру!", show_alert=True)
        return

    if kimnata["status"] != "finished":
        await callback.answer("Гра ще не завершена!", show_alert=True)
        return

    for id_uchasnyka in kimnata["gravci"]:
        kimnaty_gravciv[id_uchasnyka] = kod

    kimnata["status"] = "lobby"
    kimnata["lokaciya"] = None
    kimnata["shpygun"] = None
    kimnata["turn"] = 0
    kimnata["votes"] = {}
    kimnata["paused"] = False
    kimnata["remaining"] = CHAS_GRY

    await callback.answer("Нова гра підготовлена!")

    await callback.message.edit_text(
        spysok_gravciv(kod),
        reply_markup=knopka_start()
    )

    kimnata["message_id"] = callback.message.message_id
