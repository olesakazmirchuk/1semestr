import asyncio
from aiogram.exceptions import TelegramForbiddenError
from game_logic import igry, kimnaty_gravciv
from game_logic import knopky_golosuvannya
from game_logic import knopka_repeat, golovne_menu


CHAS_GRY = 360
timery = {}


def tekst_hodu(kod):
    kimnata = igry[kod]
    gravci = list(kimnata["gravci"].items())

    nomer = kimnata["turn"] % len(gravci)

    imya1 = gravci[nomer][1]
    imya2 = gravci[(nomer + 1) % len(gravci)][1]

    return f"🎤 {imya1} запитує {imya2}!"


async def finish_game(bot, kod, peremozhec, prychyna):
    if kod not in igry:
        return

    kimnata = igry[kod]

    if kimnata["status"] == "finished":
        return

    kimnata["status"] = "finished"

    timer = timery.pop(kod, None)

    if timer is not None:
        if timer != asyncio.current_task():
            timer.cancel()

    id_shpyguna = kimnata["shpygun"]
    imya_shpyguna = kimnata["gravci"][id_shpyguna]

    tekst = (
        "🏆 ГРУ ЗАВЕРШЕНО!\n\n"
        f"📍 Локація: {kimnata['lokaciya']}\n"
        f"🕵️ Шпигун: {imya_shpyguna}\n\n"
        f"{prychyna}\n\n"
        f"🏅 Переможці: {peremozhec}"
    )

    for id_g in kimnata["gravci"]:
        try:
            if id_g == kimnata["host"]:
                message = await bot.send_message(
                    id_g,
                    tekst,
                    reply_markup=knopka_repeat()
                )
                kimnata["message_id"] = message.message_id
            else:
                await bot.send_message(
                    id_g,
                    tekst,
                    reply_markup=golovne_menu()
                )
        except TelegramForbiddenError:
            pass

    for id_g in kimnata["gravci"]:
        kimnaty_gravciv.pop(id_g, None)


async def start_voting(bot, kod):
    if kod not in igry:
        return

    kimnata = igry[kod]

    if kimnata["status"] != "game":
        return

    kimnata["status"] = "voting"
    kimnata["votes"] = {}

    timer = timery.pop(kod, None)

    if timer is not None and timer != asyncio.current_task():
        timer.cancel()

    for id_g in kimnata["gravci"]:
        try:
            await bot.send_message(
                id_g,
                "🗳 ЧАС ГОЛОСУВАТИ!\n\n"
                "Хто, на твою думку, є шпигуном?",
                reply_markup=knopky_golosuvannya(kod, id_g)
            )
        except TelegramForbiddenError:
            pass

    try:
        await bot.send_message(
            kimnata["host"],
            "🗳 Голосування розпочалося!"
        )
    except TelegramForbiddenError:
        pass


async def timer_game(bot, kod):
    try:
        while kod in igry:
            kimnata = igry[kod]

            if kimnata["status"] != "game":
                break

            if not kimnata["paused"]:
                kimnata["remaining"] -= 1

                if kimnata["remaining"] % 60 == 0:
                    hvylyny = kimnata["remaining"] // 60

                    try:
                        await bot.send_message(
                            kimnata["host"],
                            f"⏱ Залишилося {hvylyny} хвилин."
                        )
                    except TelegramForbiddenError:
                        pass

            if kimnata["remaining"] <= 0:
                await start_voting(bot, kod)
                break

            await asyncio.sleep(1)

    except asyncio.CancelledError:
        pass

    finally:
        if timery.get(kod) == asyncio.current_task():
            del timery[kod]
