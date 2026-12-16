from aiogram import Router, F
from aiogram.types import CallbackQuery

from game_logic import igry, kimnaty_gravciv
from game_process import finish_game

router = Router()


@router.callback_query(F.data.startswith("vote:"))
async def vote(callback: CallbackQuery):
    id_g = callback.from_user.id

    if id_g not in kimnaty_gravciv:
        await callback.answer("Гру не знайдено!", show_alert=True)
        return

    kod = kimnaty_gravciv[id_g]
    kimnata = igry[kod]

    if kimnata["status"] != "voting":
        await callback.answer(
            "Голосування не активне!",
            show_alert=True
        )
        return

    if id_g in kimnata["votes"]:
        await callback.answer(
            "Ти вже проголосував!",
            show_alert=True
        )
        return

    id_pidozryuvanogo = int(callback.data.split(":")[1])

    if id_pidozryuvanogo not in kimnata["gravci"]:
        await callback.answer("Такого гравця немає!", show_alert=True)
        return

    if id_pidozryuvanogo == id_g:
        await callback.answer(
            "Не можна голосувати за себе!",
            show_alert=True
        )
        return

    kimnata["votes"][id_g] = id_pidozryuvanogo

    await callback.answer("Голос зараховано!")

    await callback.message.edit_text(
        "✅ Твій голос зараховано!\n\n"
        "Очікуємо голоси інших гравців."
    )

    if len(kimnata["votes"]) == len(kimnata["gravci"]):
        kilkist = {}

        for id_vybranoho in kimnata["votes"].values():
            kilkist[id_vybranoho] = (
                kilkist.get(id_vybranoho, 0) + 1
            )

        max_golosiv = max(kilkist.values())

        peremozhci = []

        for id_g, count in kilkist.items():
            if count == max_golosiv:
                peremozhci.append(id_g)

        if (
            len(peremozhci) == 1
            and peremozhci[0] == kimnata["shpygun"]
        ):
            await finish_game(
                callback.bot,
                kod,
                "Мирні жителі",
                "🗳 Гравці правильно знайшли шпигуна!"
            )
        else:
            await finish_game(
                callback.bot,
                kod,
                "Шпигун",
                "🗳 Гравці не змогли правильно "
                "визначити шпигуна!"
            )
