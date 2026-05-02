from db import get_language, get_user, upsert_user
from trans import t
from keyboards.inline import language_keyboard
from keyboards.reply import main_menu


def register(bot):
    @bot.message_handler(commands=["start"])
    def start(message):
        name = message.from_user.full_name or message.from_user.username or "User"
        existing_user = get_user(message.from_user.id)
        upsert_user(message.from_user.id, name)
        if not existing_user or not existing_user["language"]:
            bot.send_message(message.chat.id, t("ru", "choose_language"), reply_markup=language_keyboard())
            return
        lang = get_language(message.from_user.id)
        bot.send_message(message.chat.id, t(lang, "welcome"), reply_markup=main_menu(lang))

    @bot.message_handler(commands=["menu"])
    def menu(message):
        lang = get_language(message.from_user.id)
        bot.send_message(message.chat.id, t(lang, "main_menu"), reply_markup=main_menu(lang))
