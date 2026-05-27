import os

BOT_TOKEN = os.environ.get("5180876653:AAEqE2RC0Yq1v5vUfGx27BuKvEaJrxgoMcE")
ADMIN_IDS = [int(x) for x in os.environ.get("ADMIN_IDS", "988635477").split(",")]
COURSE_PRICE = "99,000 so'm"
DB_FILE = "course_bot.db"