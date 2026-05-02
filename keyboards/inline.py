from telebot import types

from trans import t


def language_keyboard():
    keyboard = types.InlineKeyboardMarkup()
    keyboard.add(
        types.InlineKeyboardButton("🇷🇺 Русский", callback_data="lang:ru"),
        types.InlineKeyboardButton("🇹🇯 Тоҷикӣ", callback_data="lang:tj"),
    )
    return keyboard


def categories_keyboard(language):
    keyboard = types.InlineKeyboardMarkup()
    keyboard.add(types.InlineKeyboardButton(t(language, "clothes"), callback_data="category:clothes"))
    keyboard.add(types.InlineKeyboardButton(t(language, "electronics"), callback_data="category:electronics"))
    keyboard.add(types.InlineKeyboardButton(t(language, "other"), callback_data="category:other"))
    return keyboard


def products_keyboard(products):
    keyboard = types.InlineKeyboardMarkup()
    for product in products:
        keyboard.add(
            types.InlineKeyboardButton(
                f"{product['name']} - {product['price']} сомони",
                callback_data=f"product:{product['id']}",
            )
        )
    return keyboard


def product_keyboard(language, product_id, category):
    keyboard = types.InlineKeyboardMarkup()
    keyboard.add(types.InlineKeyboardButton(t(language, "add_to_cart"), callback_data=f"cart_add:{product_id}"))
    keyboard.add(types.InlineKeyboardButton(t(language, "buy_now"), callback_data=f"order_product:{product_id}"))
    keyboard.add(types.InlineKeyboardButton(t(language, "back"), callback_data=f"category:{category}"))
    return keyboard


def cart_keyboard(language):
    keyboard = types.InlineKeyboardMarkup()
    keyboard.add(types.InlineKeyboardButton(t(language, "pay"), callback_data="order_cart"))
    return keyboard


def paid_keyboard(language):
    keyboard = types.InlineKeyboardMarkup()
    keyboard.add(types.InlineKeyboardButton(t(language, "paid"), callback_data="paid"))
    return keyboard
