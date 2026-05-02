from db import get_language, get_products_by_category
from trans import t
from keyboards.inline import categories_keyboard, products_keyboard


def register(bot):
    @bot.message_handler(func=lambda message: message.text in ("🛍 Каталог",))
    def catalog(message):
        lang = get_language(message.from_user.id)
        bot.send_message(message.chat.id, t(lang, "categories"), reply_markup=categories_keyboard(lang))

    @bot.callback_query_handler(func=lambda call: call.data.startswith("category:"))
    def category(call):
        lang = get_language(call.from_user.id)
        category_name = call.data.split(":", 1)[1]
        products = get_products_by_category(category_name)
        bot.answer_callback_query(call.id)
        if not products:
            bot.send_message(call.message.chat.id, t(lang, "empty_category"))
            return
        bot.send_message(call.message.chat.id, t(lang, "products"), reply_markup=products_keyboard(products))
