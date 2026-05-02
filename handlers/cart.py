from db import add_to_cart, get_cart, get_language
from trans import t
from keyboards.inline import cart_keyboard


def cart_text(language, rows):
    total = 0
    lines = []
    for row in rows:
        line_total = row["price"] * row["quantity"]
        total += line_total
        lines.append(f"{row['name']} x {row['quantity']} = {line_total} сомони")
    return t(language, "cart_title", items="\n".join(lines), total=total)


def register(bot):
    @bot.callback_query_handler(func=lambda call: call.data.startswith("cart_add:"))
    def add_product(call):
        lang = get_language(call.from_user.id)
        product_id = int(call.data.split(":", 1)[1])
        add_to_cart(call.from_user.id, product_id)
        bot.answer_callback_query(call.id, t(lang, "cart_added"))

    @bot.message_handler(func=lambda message: message.text in ("🧺 Корзина", "🧺 Сабад"))
    def show_cart(message):
        lang = get_language(message.from_user.id)
        rows = get_cart(message.from_user.id)
        if not rows:
            bot.send_message(message.chat.id, t(lang, "cart_empty"))
            return
        bot.send_message(message.chat.id, cart_text(lang, rows), reply_markup=cart_keyboard(lang))
