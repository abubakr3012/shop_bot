from db import get_language, set_user_language, upsert_user
from trans import t
from keyboards.inline import language_keyboard
from keyboards.reply import main_menu


def register(bot):
    @bot.callback_query_handler(func=lambda call: call.data.startswith("lang:"))
    def set_language(call):
        language = call.data.split(":", 1)[1]
        name = call.from_user.full_name or call.from_user.username or "User"
        upsert_user(call.from_user.id, name, language)
        set_user_language(call.from_user.id, language)
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, t(language, "language_saved"), reply_markup=main_menu(language))

    @bot.message_handler(func=lambda message: message.text in ("🌐 Язык", "🌐 Забон"))
    def change_language(message):
        lang = get_language(message.from_user.id)
        bot.send_message(message.chat.id, t(lang, "choose_language"), reply_markup=language_keyboard())
