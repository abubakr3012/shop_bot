from telebot import types

from trans import t


def main_menu(language):
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.row(t(language, "catalog"), t(language, "cart"))
    keyboard.row(t(language, "contacts"), t(language, "about"))
    keyboard.row(t(language, "help"), t(language, "language"))
    return keyboard
