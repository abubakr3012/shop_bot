from db import get_language
from trans import t


def register(bot):
    @bot.message_handler(func=lambda message: message.text in ("📞 Контакты", "📞 Тамос"))
    def contacts(message):
        lang = get_language(message.from_user.id)
        bot.send_message(message.chat.id, t(lang, "contacts_text"))
