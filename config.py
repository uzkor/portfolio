import os

BOT_TOKEN = os.environ.get("8661822300:AAG0epifmA0C_6OeMuPh9Ll-yD6LQZihyvU")
ADMIN_IDS = [int(x) for x in os.environ.get("ADMIN_IDS", "988635477").split(",")]
COURSE_PRICE = "99,000 so'm"
DB_FILE = "course_bot.db"
