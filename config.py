import os


BOT_TOKEN = os.getenv("BOT_TOKEN", "8729279945:AAH7tp18LOlbJmlS8y7WziXrKZxZsvWUyvI")

# Your personal Telegram ID. Only this user can run admin commands.
ADMIN_ID = int(os.getenv("ADMIN_ID", "8352677859"))

# Orders will be sent to this Telegram group. The bot must be an admin there.
ADMIN_CHAT_ID = int(os.getenv("ADMIN_CHAT_ID", "-1003502060196"))

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "shop.db")

DEFAULT_LANGUAGE = "ru"

PAYMENT_DETAILS = {
    "visa": "VISA: 4444 8888 1242 4145 ",
    "mastercard": "MasterCard: 5413 5252 0023 4520",
    "phone": "+992 003 993 162",
}

# Optional AI search. Use "groq", "gemini", or "off".
AI_PROVIDER = os.getenv("AI_PROVIDER", "gemini").lower()
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "AIzaSyCRPUp3o7KtarpHjmVKx578sBwoIleC2YU")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
