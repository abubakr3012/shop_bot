from telebot import types

from config import ADMIN_ID
from db import add_product, cancel_order, delete_order, get_language, get_order, get_orders
from states.admin_state import clear_admin_state, get_admin_state, set_admin_state
from trans import t


def is_admin(user_id):
    return ADMIN_ID and user_id == ADMIN_ID


def register(bot):
    @bot.message_handler(commands=["admin"])
    def admin_panel(message):
        lang = get_language(message.from_user.id)
        if not is_admin(message.from_user.id):
            bot.send_message(message.chat.id, t(lang, "admin_only"))
            return
        bot.send_message(message.chat.id, "👑 Админ-панель", reply_markup=admin_keyboard())

    @bot.callback_query_handler(func=lambda call: call.data == "admin:add_product")
    def add_product_from_panel(call):
        lang = get_language(call.from_user.id)
        if not is_admin(call.from_user.id):
            bot.answer_callback_query(call.id)
            bot.send_message(call.message.chat.id, t(lang, "admin_only"))
            return
        bot.answer_callback_query(call.id)
        start_add_product(bot, call.message.chat.id, call.from_user.id)

    @bot.callback_query_handler(func=lambda call: call.data == "admin:orders")
    def orders_from_panel(call):
        lang = get_language(call.from_user.id)
        if not is_admin(call.from_user.id):
            bot.answer_callback_query(call.id)
            bot.send_message(call.message.chat.id, t(lang, "admin_only"))
            return
        bot.answer_callback_query(call.id)
        send_orders(bot, call.message.chat.id, lang)

    @bot.message_handler(commands=["add_product"])
    def add_product_command(message):
        lang = get_language(message.from_user.id)
        if not is_admin(message.from_user.id):
            bot.send_message(message.chat.id, t(lang, "admin_only"))
            return
        start_add_product(bot, message.chat.id, message.from_user.id)

    @bot.message_handler(commands=["cancel_add_product"])
    def cancel_add_product_command(message):
        lang = get_language(message.from_user.id)
        if not is_admin(message.from_user.id):
            bot.send_message(message.chat.id, t(lang, "admin_only"))
            return
        clear_admin_state(message.from_user.id)
        bot.send_message(message.chat.id, "Добавление товара отменено.")

    @bot.message_handler(
        func=lambda message: (
            get_admin_state(message.from_user.id) is not None
            and not (message.text or "").startswith("/")
        )
    )
    def add_product_steps(message):
        lang = get_language(message.from_user.id)
        if not is_admin(message.from_user.id):
            bot.send_message(message.chat.id, t(lang, "admin_only"))
            return

        state = get_admin_state(message.from_user.id)
        step = state["step"]
        data = state["data"]
        text = (message.text or "").strip()

        if not text:
            bot.send_message(message.chat.id, "Введите текстовое значение.")
            return

        if step == "name":
            data["name"] = text
            set_admin_state(message.from_user.id, {"step": "description", "data": data})
            bot.send_message(message.chat.id, "Введите описание товара:")
            return

        if step == "description":
            data["description"] = text
            set_admin_state(message.from_user.id, {"step": "price", "data": data})
            bot.send_message(message.chat.id, "Введите цену товара числом:")
            return

        if step == "price":
            try:
                price = int(text)
            except ValueError:
                bot.send_message(message.chat.id, "Цена должна быть числом. Например: 250")
                return
            if price <= 0:
                bot.send_message(message.chat.id, "Цена должна быть больше 0.")
                return
            data["price"] = price
            set_admin_state(message.from_user.id, {"step": "stock", "data": data})
            bot.send_message(message.chat.id, "Введите остаток на складе числом:")
            return

        if step == "stock":
            try:
                stock = int(text)
            except ValueError:
                bot.send_message(message.chat.id, "Остаток должен быть числом. Например: 10")
                return
            if stock < 0:
                bot.send_message(message.chat.id, "Остаток не может быть меньше 0.")
                return
            data["stock"] = stock
            set_admin_state(message.from_user.id, {"step": "category", "data": data})
            bot.send_message(message.chat.id, "Введите категорию: clothes, electronics или other")
            return

        if step == "category":
            if text not in ("clothes", "electronics", "other"):
                bot.send_message(message.chat.id, "Категория должна быть: clothes, electronics или other")
                return
            data["category"] = text
            set_admin_state(message.from_user.id, {"step": "photo", "data": data})
            bot.send_message(message.chat.id, "Отправьте фото товара, ссылку на фото или напишите - если фото нет:")
            return

        if step == "photo":
            photo = "" if text == "-" else text
            save_product_from_admin_state(bot, message, data, photo)

    @bot.message_handler(
        content_types=["photo"],
        func=lambda message: get_admin_state(message.from_user.id) is not None,
    )
    def add_product_photo(message):
        lang = get_language(message.from_user.id)
        if not is_admin(message.from_user.id):
            bot.send_message(message.chat.id, t(lang, "admin_only"))
            return

        state = get_admin_state(message.from_user.id)
        if state["step"] != "photo":
            bot.send_message(message.chat.id, "Сейчас нужно отправить текстовый ответ.")
            return

        photo_file_id = message.photo[-1].file_id
        save_product_from_admin_state(bot, message, state["data"], photo_file_id)

    @bot.message_handler(commands=["orders"])
    def orders(message):
        lang = get_language(message.from_user.id)
        if not is_admin(message.from_user.id):
            bot.send_message(message.chat.id, t(lang, "admin_only"))
            return
        send_orders(bot, message.chat.id, lang)

    @bot.message_handler(commands=["delete_order"])
    def delete_order_command(message):
        lang = get_language(message.from_user.id)
        if not is_admin(message.from_user.id):
            bot.send_message(message.chat.id, t(lang, "admin_only"))
            return
        order_id = parse_order_id(message.text)
        if order_id is None:
            bot.send_message(message.chat.id, t(lang, "bad_command"))
            return
        order = get_order(order_id)
        if not order:
            bot.send_message(message.chat.id, t(lang, "order_not_found"))
            return
        if delete_order(order_id):
            bot.send_message(message.chat.id, t(lang, "order_deleted", order_id=order_id))
            notify_order_changed(bot, message.chat.id, order, "order_deleted_client")
        else:
            bot.send_message(message.chat.id, t(lang, "order_not_found"))

    @bot.message_handler(commands=["cancel_order"])
    def cancel_order_command(message):
        lang = get_language(message.from_user.id)
        if not is_admin(message.from_user.id):
            bot.send_message(message.chat.id, t(lang, "admin_only"))
            return
        order_id = parse_order_id(message.text)
        if order_id is None:
            bot.send_message(message.chat.id, t(lang, "bad_command"))
            return
        order = get_order(order_id)
        if not order:
            bot.send_message(message.chat.id, t(lang, "order_not_found"))
            return
        if cancel_order(order_id):
            bot.send_message(message.chat.id, t(lang, "order_cancel_admin", order_id=order_id))
            notify_order_changed(bot, message.chat.id, order, "order_cancelled_client")
        else:
            bot.send_message(message.chat.id, t(lang, "order_not_found"))


def parse_order_id(text):
    parts = text.split()
    if len(parts) != 2:
        return None
    try:
        return int(parts[1])
    except ValueError:
        return None


def notify_order_changed(bot, admin_chat_id, order, text_key):
    language = order["language"] or "ru"
    try:
        bot.send_message(
            order["telegram_id"],
            t(
                language,
                text_key,
                order_id=order["id"],
                product=order["product"],
                total=order["total_price"],
            ),
        )
    except Exception as exc:
        print(f"Could not notify customer about order #{order['id']}: {exc}")
        bot.send_message(admin_chat_id, t(language, "client_notify_failed"))


def admin_keyboard():
    keyboard = types.InlineKeyboardMarkup()
    keyboard.add(types.InlineKeyboardButton("➕ Добавить товар", callback_data="admin:add_product"))
    keyboard.add(types.InlineKeyboardButton("📦 Заказы", callback_data="admin:orders"))
    return keyboard


def start_add_product(bot, chat_id, user_id):
    set_admin_state(user_id, {"step": "name", "data": {}})
    bot.send_message(chat_id, "Введите название товара:")


def send_orders(bot, chat_id, language):
    rows = get_orders()
    if not rows:
        bot.send_message(chat_id, t(language, "orders_empty"))
        return
    lines = []
    for row in rows:
        lines.append(
            f"#{row['id']} | {row['product']} | {row['quantity']} шт. | "
            f"{row['total_price']} сомони | {row['status']} | {row['telegram_id']}"
        )
    bot.send_message(chat_id, t(language, "orders_title", orders="\n".join(lines)))


def save_product_from_admin_state(bot, message, data, photo):
    product_id = add_product(
        data["name"],
        data["description"],
        data["price"],
        data["stock"],
        data["category"],
        photo,
    )
    clear_admin_state(message.from_user.id)
    bot.send_message(
        message.chat.id,
        f"✅ Товар добавлен.\n\nID: {product_id}\nНазвание: {data['name']}\nКатегория: {data['category']}",
    )
