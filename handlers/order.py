from config import ADMIN_CHAT_ID, PAYMENT_DETAILS
from db import clear_cart, create_order, get_cart, get_language, get_product
from trans import t
from keyboards.inline import paid_keyboard
from states.order_state import clear_order_state, get_order_state, set_order_state


def register(bot):
    @bot.callback_query_handler(func=lambda call: call.data.startswith("order_product:"))
    def order_product(call):
        lang = get_language(call.from_user.id)
        product_id = int(call.data.split(":", 1)[1])
        product = get_product(product_id)
        bot.answer_callback_query(call.id)
        if not product:
            bot.send_message(call.message.chat.id, t(lang, "product_not_found"))
            return
        set_order_state(call.from_user.id, {"mode": "single", "product_id": product_id})
        bot.send_message(call.message.chat.id, t(lang, "enter_quantity"))

    @bot.callback_query_handler(func=lambda call: call.data == "order_cart")
    def order_cart(call):
        lang = get_language(call.from_user.id)
        rows = get_cart(call.from_user.id)
        bot.answer_callback_query(call.id)
        if not rows:
            bot.send_message(call.message.chat.id, t(lang, "cart_empty"))
            return
        total = sum(row["price"] * row["quantity"] for row in rows)
        products = ", ".join(f"{row['name']} x {row['quantity']}" for row in rows)
        set_order_state(
            call.from_user.id,
            {"mode": "cart", "product": products, "quantity": 1, "total": total},
        )
        send_payment(bot, call.message.chat.id, lang, total)

    @bot.message_handler(func=lambda message: get_order_state(message.from_user.id) is not None)
    def quantity_input(message):
        lang = get_language(message.from_user.id)
        state = get_order_state(message.from_user.id)
        if state.get("mode") != "single":
            return
        try:
            quantity = int(message.text.strip())
        except (ValueError, AttributeError):
            bot.send_message(message.chat.id, t(lang, "bad_quantity"))
            return
        if quantity <= 0:
            bot.send_message(message.chat.id, t(lang, "bad_quantity"))
            return

        product = get_product(state["product_id"])
        if not product:
            clear_order_state(message.from_user.id)
            bot.send_message(message.chat.id, t(lang, "product_not_found"))
            return
        if quantity > product["stock"]:
            bot.send_message(message.chat.id, t(lang, "not_enough_stock", stock=product["stock"]))
            return

        total = product["price"] * quantity
        set_order_state(
            message.from_user.id,
            {"mode": "single", "product": product["name"], "quantity": quantity, "total": total},
        )
        send_payment(bot, message.chat.id, lang, total)

    @bot.callback_query_handler(func=lambda call: call.data == "paid")
    def paid(call):
        lang = get_language(call.from_user.id)
        state = get_order_state(call.from_user.id)
        bot.answer_callback_query(call.id)
        if not state:
            bot.send_message(call.message.chat.id, t(lang, "order_cancelled"))
            return

        order_id = create_order(
            call.from_user.id,
            state["product"],
            state["quantity"],
            state["total"],
            "paid",
        )
        if state.get("mode") == "cart":
            clear_cart(call.from_user.id)
        clear_order_state(call.from_user.id)

        username = f"@{call.from_user.username}" if call.from_user.username else "без username"
        admin_text = (
            f"🆕 Новый заказ #{order_id}\n\n"
            f"👤 Пользователь: {username} / {call.from_user.id}\n"
            f"🛍 Товар: {state['product']}\n"
            f"🔢 Количество: {state['quantity']}\n"
            f"💰 Сумма: {state['total']} сомони\n"
            f"📌 Статус: paid"
        )
        bot.send_message(call.message.chat.id, t(lang, "order_saved"))
        try:
            bot.send_message(ADMIN_CHAT_ID, admin_text)
        except Exception as exc:
            migrated_chat_id = get_migrated_chat_id(exc)
            if migrated_chat_id:
                print(
                    "Admin group was upgraded to a supergroup. "
                    f"Set ADMIN_CHAT_ID = {migrated_chat_id} in config.py"
                )
                try:
                    bot.send_message(migrated_chat_id, admin_text)
                except Exception as e:
                    print(f"Could not send order #{order_id} to migrated admin group: {e}")
            else:
                print(f"Could not send order #{order_id} to admin group: {exc}")


def send_payment(bot, chat_id, language, total):
    bot.send_message(
        chat_id,
        t(
            language,
            "payment_info",
            total=total,
            visa=PAYMENT_DETAILS["visa"],
            mastercard=PAYMENT_DETAILS["mastercard"],
            phone=PAYMENT_DETAILS["phone"],
        ),
        reply_markup=paid_keyboard(language),
    )


def get_migrated_chat_id(exc):
    result_json = getattr(exc, "result_json", None)
    if not result_json:
        return None
    parameters = result_json.get("parameters") or {}
    return parameters.get("migrate_to_chat_id")
