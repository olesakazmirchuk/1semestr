import os
import telebot
from dotenv import load_dotenv

load_dotenv()
miy_token = os.getenv("MIY_TOKEN")

bot = telebot.TeleBot(miy_token)

@bot.message_handler(commands=['start'])
def pryvitannya(povidomlennya):
    bot.send_message(povidomlennya.chat.id, "Привіт! Я ехо-бот. Напиши щось.")

@bot.message_handler(func=lambda message: True)
def eho(povidomlennya):
    bot.send_message(povidomlennya.chat.id, povidomlennya.text)

if __name__ == "__main__":
    bot.polling()