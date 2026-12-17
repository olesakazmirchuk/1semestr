from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def join_keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Приєднатися до гри",
                    callback_data="join_game"
                )
            ]
        ]
    )

    return keyboard
