
import asyncio
import random
from html import escape

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery

from game_logic import igry
from game_logic import kimnaty_gravciv
from game_logic import lokacii, zapytannya
from game_logic import knopka_vgaduvannya
from game_logic import knopka_pidkazky
from game_logic import knopky_lokaciy
from game_logic import knopky_golosuvannya


router = Router()

CHAS_HODU = 45
CHAS_GOLOSUVANNYA = 45


def imya_gravcya(kimnata, id_gravcya):

    gravets = kimnata["gravci"][id_gravcya]

    if gravets["username"]:
        return "@" + escape(gravets["username"])

    return (
        f'<a href="tg://user?id={id_gravcya}">'
        f'{escape(gravets["name"])}</a>'
    )


def zupynyty_timer(kimnata):

    task = kimnata["timer_task"]

    if task and not task.done():

        if task != asyncio.current_task():
            task.cancel()

    kimnata["timer_task"] = None


def zapustyty_timer(bot, kod):

    kimnata = igry[kod]

    zupynyty_timer(kimnata)

    kimnata["phase_token"] += 1

    token = kimnata["phase_token"]

    kimnata["timer_task"] = asyncio.create_task(
        timer_hodu(bot, kod, token)
    )


async def pochaty_raund(bot, kod):

    kimnata = igry[kod]

    kimnata["lokaciya"] = random.choice(lokacii)

    kimnata["shpygun"] = random.choice(
        list(kimnata["gravci"].keys())
    )

    kimnata["status"] = "game"
    kimnata["phase"] = "question"
    kimnata["turn"] = 0
    kimnata["rounds"] = 0

    for id_gravcya in kimnata["gravci"]:

        if id_gravcya == kimnata["shpygun"]:

            await bot.send_message(
                id_gravcya,
                "🕵️ <b>ТИ — ШПИГУН!</b>\n\n"
                "Твоя мета — вирахувати локацію "
                "та не видати себе.\n\n"
                "Ти можеш вгадати локацію "
                "в будь-який момент.",
                reply_markup=knopka_vgaduvannya()
            )

        else:

            await bot.send_message(
                id_gravcya,
                "🎭 <b>ТИ — МИРНИЙ ЖИТЕЛЬ!</b>\n\n"
                f"📍 Локація: <b>{escape(kimnata['lokaciya'])}</b>\n\n"
                "Твоє завдання — знайти шпигуна!"
            )

    await pochaty_hid(bot, kod)


async def pochaty_hid(bot, kod):

    if kod not in igry:
        return

    kimnata = igry[kod]

    if kimnata["status"] != "game":
        return

    gravci = list(kimnata["gravci"].keys())

    nomer = kimnata["turn"] % len(gravci)

    asker = gravci[nomer]
    responder = gravci[(nomer + 1) % len(gravci)]

    kimnata["asker"] = asker
    kimnata["responder"] = responder
    kimnata["phase"] = "question"

    tekst = (
        f"🎤 <b>Хід {kimnata['turn'] + 1}</b>\n\n"
        f"{imya_gravcya(kimnata, asker)}, "
        f"постав запитання "
        f"{imya_gravcya(kimnata, responder)}!\n\n"
        f"⏱ У тебе є {CHAS_HODU} секунд."
    )

    await bot.send_message(
        kimnata["chat_id"],
        tekst,
        reply_markup=knopka_pidkazky()
    )

    zapustyty_timer(bot, kod)


async def pochaty_vidpovid(bot, kod):

    kimnata = igry[kod]

    kimnata["phase"] = "answer"

    tekst = (
        f"💬 {imya_gravcya(kimnata, kimnata['responder'])}, "
        "твоя черга відповідати!\n\n"
        f"⏱ У тебе є {CHAS_HODU} секунд."
    )

    await bot.send_message(
        kimnata["chat_id"],
        tekst
    )

    zapustyty_timer(bot, kod)


async def nastupnyy_hid(bot, kod):

    kimnata = igry[kod]

    kimnata["turn"] += 1

    gravci = len(kimnata["gravci"])

    if kimnata["turn"] % gravci == 0:

        kimnata["rounds"] += 1

        if kimnata["rounds"] >= 2:

            await start_voting(bot, kod)
            return

    await pochaty_hid(bot, kod)


async def timer_hodu(bot, kod, token):

    try:

        await asyncio.sleep(CHAS_HODU)

        if kod not in igry:
            return

        kimnata = igry[kod]

        if kimnata["phase_token"] != token:
            return

        if kimnata["status"] != "game":
            return

        if kimnata["phase"] == "question":

            await bot.send_message(
                kimnata["chat_id"],
                "⌛ Час на запитання вийшов!"
            )

            await pochaty_vidpovid(bot, kod)

        elif kimnata["phase"] == "answer":

            await bot.send_message(
                kimnata["chat_id"],
                "⌛ Час на відповідь вийшов!"
            )

            await nastupnyy_hid(bot, kod)

    except asyncio.CancelledError:
        pass


@router.message(
    F.chat.type.in_({"group", "supergroup"}),
    F.text,
    ~F.text.startswith("/")
)
async def obrobka_povidomlen(message: Message):

    if not message.from_user:
        return

    id_gravcya = message.from_user.id

    if id_gravcya not in kimnaty_gravciv:
        return

    kod = kimnaty_gravciv[id_gravcya]

    if kod not in igry:
        return

    kimnata = igry[kod]

    if message.chat.id != kimnata["chat_id"]:
        return

    if kimnata["status"] != "game":
        return

    if kimnata["phase"] == "question":

        if id_gravcya != kimnata["asker"]:
            return

        await pochaty_vidpovid(message.bot, kod)

    elif kimnata["phase"] == "answer":

        if id_gravcya != kimnata["responder"]:
            return

        await nastupnyy_hid(message.bot, kod)


@router.callback_query(F.data == "hint")
async def pidkazka(callback: CallbackQuery):

    id_gravcya = callback.from_user.id

    if id_gravcya not in kimnaty_gravciv:

        await callback.answer(
            "Ти не береш участі в грі!"
        )
        return

    kod = kimnaty_gravciv[id_gravcya]

    kimnata = igry[kod]

    if kimnata["status"] != "game":

        await callback.answer("Гра не триває!")
        return

    if kimnata["phase"] != "question":

        await callback.answer("Зараз не час для запитання!")
        return

    if kimnata["asker"] != id_gravcya:

        await callback.answer(
            "Зараз не твій хід!",
            show_alert=True
        )
        return

    tekst = random.choice(zapytannya)

    await callback.answer("Підказку надіслано!")

    await callback.bot.send_message(
        id_gravcya,
        f"💡 <b>Підказка для запитання:</b>\n\n{tekst}"
    )


@router.callback_query(F.data == "guess")
async def vgadaty_lokaciyu(callback: CallbackQuery):

    id_gravcya = callback.from_user.id

    if callback.message.chat.type != "private":

        await callback.answer(
            "Вгадувати можна тільки в особистих повідомленнях!",
            show_alert=True
        )
        return

    if id_gravcya not in kimnaty_gravciv:

        await callback.answer("Гру не знайдено!")
        return

    kod = kimnaty_gravciv[id_gravcya]

    kimnata = igry[kod]

    if kimnata["status"] != "game":

        await callback.answer("Гра вже завершилася!")
        return

    if id_gravcya != kimnata["shpygun"]:

        await callback.answer(
            "Тільки шпигун може вгадувати!",
            show_alert=True
        )
        return

    await callback.answer()

    await callback.message.answer(
        "🕵️ <b>Обери правильну локацію:</b>",
        reply_markup=knopky_lokaciy(kod)
    )


@router.callback_query(F.data.startswith("guess:"))
async def pereviryty_vidpovid(callback: CallbackQuery):

    id_gravcya = callback.from_user.id

    if id_gravcya not in kimnaty_gravciv:

        await callback.answer("Гру не знайдено!")
        return

    kod = kimnaty_gravciv[id_gravcya]

    kimnata = igry[kod]

    if kimnata["status"] != "game":

        await callback.answer("Гра вже завершилася!")
        return

    if id_gravcya != kimnata["shpygun"]:

        await callback.answer(
            "Ти не шпигун!",
            show_alert=True
        )
        return

    nomer = int(callback.data.split(":")[1])

    if nomer < 0 or nomer >= len(kimnata["varianti"]):

        await callback.answer("Неправильний варіант!")
        return

    vybrana = kimnata["varianti"][nomer]

    await callback.answer("Відповідь прийнята!")

    if vybrana == kimnata["lokaciya"]:

        prychyna = "🎯 Шпигун правильно вгадав локацію!"

        peremozhec = "Шпигун"

    else:

        prychyna = "❌ Шпигун неправильно вгадав локацію!"

        peremozhec = "Мирні жителі"

    await callback.bot.send_message(
        kimnata["chat_id"],
        "🚨 <b>УВАГА!</b>\n\n"
        f"Шпигун {imya_gravcya(kimnata, id_gravcya)} "
        "спробував вгадати локацію.\n\n"
        f"Обрано: <b>{escape(vybrana)}</b>\n\n"
        f"{prychyna}"
    )

    await finish_game(
        callback.bot,
        kod,
        peremozhec,
        prychyna
    )


async def start_voting(bot, kod):

    if kod not in igry:
        return

    kimnata = igry[kod]

    if kimnata["status"] != "game":
        return

    zupynyty_timer(kimnata)

    kimnata["status"] = "voting"
    kimnata["votes"] = {}

    msg = await bot.send_message(
        kimnata["chat_id"],
        "🗳 <b>ГОЛОСУВАННЯ!</b>\n\n"
        "Хто, на твою думку, є шпигуном?\n\n"
        "Натисни на ім'я гравця.\n"
        "⏱ Час — 45 секунд.",
        reply_markup=knopky_golosuvannya(kod)
    )

    kimnata["vote_message"] = msg.message_id

    kimnata["phase_token"] += 1

    token = kimnata["phase_token"]

    kimnata["timer_task"] = asyncio.create_task(
        timer_golosuvannya(bot, kod, token)
    )


async def timer_golosuvannya(bot, kod, token):

    try:

        await asyncio.sleep(CHAS_GOLOSUVANNYA)

        if kod not in igry:
            return

        kimnata = igry[kod]

        if kimnata["status"] != "voting":
            return

        if kimnata["phase_token"] != token:
            return

        await finish_voting(bot, kod)

    except asyncio.CancelledError:
        pass


@router.callback_query(F.data.startswith("vote:"))
async def golosuvannya(callback: CallbackQuery):

    id_gravcya = callback.from_user.id

    if id_gravcya not in kimnaty_gravciv:

        await callback.answer("Ти не береш участі в грі!")
        return

    kod = kimnaty_gravciv[id_gravcya]

    kimnata = igry[kod]

    if kimnata["status"] != "voting":

        await callback.answer("Голосування завершено!")
        return

    if id_gravcya in kimnata["votes"]:

        await callback.answer(
            "Ти вже проголосував!",
            show_alert=True
        )
        return

    id_pidozryuvanogo = int(callback.data.split(":")[1])

    if id_pidozryuvanogo not in kimnata["gravci"]:

        await callback.answer("Такого гравця немає!")
        return

    kimnata["votes"][id_gravcya] = id_pidozryuvanogo

    await callback.answer("Голос зараховано!")

    kilkist = len(kimnata["votes"])
    vsi = len(kimnata["gravci"])

    try:

        await callback.bot.edit_message_text(
            chat_id=kimnata["chat_id"],
            message_id=kimnata["vote_message"],
            text=(
                "🗳 <b>ГОЛОСУВАННЯ!</b>\n\n"
                f"Проголосували: {kilkist}/{vsi}\n"
                "Голоси залишаються таємними."
            ),
            reply_markup=knopky_golosuvannya(kod)
        )

    except Exception:
        pass

    if kilkist == vsi:

        await finish_voting(callback.bot, kod)


async def finish_voting(bot, kod):

    if kod not in igry:
        return

    kimnata = igry[kod]

    if kimnata["status"] != "voting":
        return

    zupynyty_timer(kimnata)

    kilkist = {}

    for id_vybranoho in kimnata["votes"].values():

        kilkist[id_vybranoho] = (
            kilkist.get(id_vybranoho, 0) + 1
        )

    if not kilkist:

        peremozhec = "Шпигун"
        prychyna = "Ніхто не проголосував!"

    else:

        max_golosiv = max(kilkist.values())

        naybilshe = [
            id_gravcya
            for id_gravcya, count in kilkist.items()
            if count == max_golosiv
        ]

        if (
            len(naybilshe) == 1
            and naybilshe[0] == kimnata["shpygun"]
        ):

            peremozhec = "Мирні жителі"
            prychyna = "🎯 Гравці правильно знайшли шпигуна!"

        else:

            peremozhec = "Шпигун"
            prychyna = "❌ Гравці не знайшли шпигуна!"

    await finish_game(
        bot,
        kod,
        peremozhec,
        prychyna
    )


async def finish_game(
    bot,
    kod,
    peremozhec,
    prychyna=""
):

    if kod not in igry:
        return

    kimnata = igry[kod]

    if kimnata["status"] == "finished":
        return

    kimnata["status"] = "finished"

    zupynyty_timer(kimnata)

    id_shpyguna = kimnata["shpygun"]

    imya_shpyguna = kimnata["gravci"][id_shpyguna]["name"]

    tekst = (
        "🏆 <b>ГРУ ЗАВЕРШЕНО!</b>\n\n"
        f"📍 Локація: <b>{escape(kimnata['lokaciya'])}</b>\n"
        f"🕵️ Шпигун: <b>{escape(imya_shpyguna)}</b>\n\n"
        f"{prychyna}\n\n"
        f"🏅 Переможці: <b>{peremozhec}</b>"
    )

    await bot.send_message(
        kimnata["chat_id"],
        tekst
    )

    for id_gravcya in kimnata["gravci"]:

        kimnaty_gravciv.pop(id_gravcya, None)


@router.message(
    Command("vote"),
    F.chat.type.in_({"group", "supergroup"})
)
async def ruchne_golosuvannya(message: Message):

    id_gravcya = message.from_user.id

    if id_gravcya not in kimnaty_gravciv:
        return

    kod = kimnaty_gravciv[id_gravcya]

    kimnata = igry[kod]

    if kimnata["host"] != id_gravcya:

        await message.answer(
            "Почати голосування може тільки хост!"
        )
        return

    if kimnata["status"] != "game":

        await message.answer(
            "Зараз голосування недоступне!"
        )
        return

    await start_voting(message.bot, kod)
