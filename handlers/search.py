from ai_search import find_products_with_ai
from db import get_all_products, get_language, get_products_by_ids, search_products
from trans import t
from keyboards.inline import product_keyboard, products_keyboard


RESERVED_PREFIXES = ("/",)


def register(bot):
    @bot.message_handler(func=lambda message: bool(message.text) and not message.text.startswith(RESERVED_PREFIXES))
    def search(message):
        lang = get_language(message.from_user.id)
        query = message.text.strip()
        products = search_products(query)
        if not products:
            products = search_with_ai(query)
        if not products:
            bot.send_message(message.chat.id, t(lang, "search_not_found"))
            return
        bot.send_message(message.chat.id, t(lang, "search_results"), reply_markup=products_keyboard(products))
        send_product_cards(bot, message.chat.id, lang, products)


def search_with_ai(query):
    all_products = get_all_products()
    try:
        product_ids = find_products_with_ai(query, all_products)
    except Exception as exc:
        print(f"AI search failed: {exc}")
        return []
    return get_products_by_ids(product_ids)


def send_product_cards(bot, chat_id, language, products):
    for item in products[:10]:
        caption = (
            f"🛍 {item['name']}\n\n"
            f"{item['description']}\n\n"
            f"💰 {item['price']} сомони\n"
            f"📦 Остаток: {item['stock']}"
        )
        keyboard = product_keyboard(language, item["id"], item["category"])
        if item["photo"]:
            try:
                bot.send_photo(chat_id, item["photo"], caption=caption, reply_markup=keyboard)
                continue
            except Exception as exc:
                print(f"Could not send search product photo for product #{item['id']}: {exc}")
        bot.send_message(chat_id, caption, reply_markup=keyboard)
