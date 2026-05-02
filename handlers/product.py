from db import get_language, get_product
from trans import t
from keyboards.inline import product_keyboard


REVIEWS_TEXT = "4.8/5, 128 отзывов"


def register(bot):
    @bot.callback_query_handler(func=lambda call: call.data.startswith("product:"))
    def product(call):
        lang = get_language(call.from_user.id)
        product_id = int(call.data.split(":", 1)[1])
        item = get_product(product_id)
        bot.answer_callback_query(call.id)
        if not item:
            bot.send_message(call.message.chat.id, t(lang, "product_not_found"))
            return

        caption = t(
            lang,
            "product_card",
            name=item["name"],
            description=item["description"],
            price=item["price"],
            stock=item["stock"],
            reviews=REVIEWS_TEXT,
        )
        keyboard = product_keyboard(lang, item["id"], item["category"])
        if item["photo"]:
            try:
                bot.send_photo(call.message.chat.id, item["photo"], caption=caption, reply_markup=keyboard)
                return
            except Exception as exc:
                print(f"Could not send product photo for product #{item['id']}: {exc}")
        bot.send_message(call.message.chat.id, caption, reply_markup=keyboard)
