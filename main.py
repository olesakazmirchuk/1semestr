import os

from dotenv import load_dotenv
from telegram.ext import Application, CommandHandler, MessageHandler, filters

from decorator import check_result


@check_result
def calculate(number):
    return int(float(number))


async def start(update, context):
    await update.message.reply_text(
        "Привіт! Надішли число, і я перетворю його на ціле."
    )


async def message(update, context):
    try:
        result = calculate(update.message.text)
        await update.message.reply_text(result)

    except ValueError:
        await update.message.reply_text("Введи правильне число!")


def main():
    load_dotenv()

    try:
        token = os.getenv("BOT_TOKEN")

        if not token:
            raise ValueError("Немає токена!")

        bot = Application.builder().token(token).build()

        bot.add_handler(CommandHandler("start", start))
        bot.add_handler(
            MessageHandler(filters.TEXT & ~filters.COMMAND, message)
        )

        print("Бот працює!")
        bot.run_polling()

    except Exception as error:
        print("Помилка:", error)

    finally:
        print("Завершення роботи.")


if __name__ == "__main__":
    main()
