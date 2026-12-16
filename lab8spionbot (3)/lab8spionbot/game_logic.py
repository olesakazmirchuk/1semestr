import random
import string
from html import escape

from aiogram.types import InlineKeyboardMarkup
from aiogram.types import InlineKeyboardButton


lokacii = [
    "Лікарня",
    "Космічна станція",
    "Пляж",
    "Школа",
    "Піратський корабель",
    "Аеропорт",
    "Ресторан",
    "Поліцейська дільниця",
    "Кінотеатр",
    "Супермаркет",
    "Готель",
    "Банк",
    "Зоопарк",
    "Цирк",
    "Музей",
    "Стадіон",
    "Поїзд",
    "Замок"
]

zapytannya = [
    "Як часто ти тут буваєш?",
    "Який тут запах?",
    "Чи потрібен тут спеціальний одяг?",
    "Скільки людей тут зазвичай буває?",
    "Що ти тут зазвичай робиш?",
    "Чи безпечно тут перебувати?",
    "Яка тут температура?",
    "Чи подобається тобі це місце?",
    "Чи можна тут відпочивати?",
    "Що тут найцікавіше?"
]

igry = {}
kimnaty_gravciv = {}


def stvoryty_kod():

    while True:

        kod = "".join(
            random.choices(
                string.ascii_uppercase + string.digits,
                k=6
            )
        )

        if kod not in igry:
            return kod


def tekst_lobi(kod):

    kimnata = igry[kod]

    tekst = (
        "🎮 <b>ГРА «ШПИГУН»</b>\n\n"
        f"🔑 Код кімнати: <b>{kod}</b>\n"
        f"👥 Гравців: {len(kimnata['gravci'])}\n\n"
        "<b>Учасники:</b>\n"
    )

    for gravets in kimnata["gravci"].values():
        tekst += f"• {escape(gravets['name'])}\n"

    tekst += "\nМінімум для гри — 3 гравці."

    return tekst


def knopky_lobi(kod):

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="➕ Приєднатися",
                    callback_data=f"join:{kod}"
                )
            ],
            [
                InlineKeyboardButton(
                    text="▶️ Почати гру",
                    callback_data=f"start:{kod}"
                )
            ]
        ]
    )


def knopka_pidkazky():

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="💡 Підказка запитання",
                    callback_data="hint"
                )
            ]
        ]
    )


def knopka_vgaduvannya():

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🕵️ Вгадати локацію",
                    callback_data="guess"
                )
            ]
        ]
    )


def knopky_lokaciy(kod):

    kimnata = igry[kod]

    spysok = random.sample(lokacii, 9)

    if kimnata["lokaciya"] not in spysok:

        nomer = random.randrange(9)

        spysok[nomer] = kimnata["lokaciya"]

    kimnata["varianti"] = spysok

    buttons = []

    for i, lokaciya in enumerate(spysok):

        buttons.append([
            InlineKeyboardButton(
                text=lokaciya,
                callback_data=f"guess:{i}"
            )
        ])

    return InlineKeyboardMarkup(
        inline_keyboard=buttons
    )


def knopky_golosuvannya(kod):

    buttons = []

    for id_gravcya, gravets in igry[kod]["gravci"].items():

        buttons.append([
            InlineKeyboardButton(
                text=gravets["name"],
                callback_data=f"vote:{id_gravcya}"
            )
        ])

    return InlineKeyboardMarkup(
        inline_keyboard=buttons
    )
