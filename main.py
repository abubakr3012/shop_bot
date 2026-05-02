import telebot
import asyncio
from config import BOT_TOKEN
from db import init_db
from handlers import about, admin, cart, catalog, contacts, help, language, order, product, search, start


def create_bot():
    bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")

    start.register(bot)
    language.register(bot)
    catalog.register(bot)
    product.register(bot)
    cart.register(bot)
    order.register(bot)
    contacts.register(bot)
    help.register(bot)
    about.register(bot),
    admin.register(bot)
    search.register(bot)
    return bot

def main():
    init_db()
    bot=  create_bot()
    print('Shop bot is running...')
    bot.infinity_polling(skip_pending=True)

main()