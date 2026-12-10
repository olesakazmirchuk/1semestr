import os

from dotenv import load_dotenv
from telegram.ext import Application, MessageHandler, filters


async def echo(update, context):
    await update.message.reply_text(update.message.text)


def main():
    load_dotenv()
    token = os.getenv("BOT_TOKEN")

    if not token:
        raise ValueError("Немає токена!")

    bot = Application.builder().token(token).build()
    bot.add_handler(MessageHandler(filters.TEXT, echo))

    print("Бот працює!")
    bot.run_polling()


if __name__ == "__main__":
    main()
