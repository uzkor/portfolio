from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton

# ── Foydalanuvchi klaviaturalari ────────────────────────────────
def main_menu_kb():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📚 Darslar"), KeyboardButton(text="💳 Obuna bo'lish")],
            [KeyboardButton(text="ℹ️ Men haqimda")]
        ],
        resize_keyboard=True
    )

def approved_menu_kb():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📚 Darslar")],
            [KeyboardButton(text="ℹ️ Men haqimda")]
        ],
        resize_keyboard=True
    )

# ── Admin klaviaturalari ────────────────────────────────────────
def admin_menu_kb():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="👥 Kutayotganlar"), KeyboardButton(text="✅ Tasdiqlangan")],
            [KeyboardButton(text="🎬 Dars qo'shish"), KeyboardButton(text="📋 Darslar ro'yxati")],
            [KeyboardButton(text="📢 Xabar yuborish")]
        ],
        resize_keyboard=True
    )

def approve_kb(user_id: int):
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"approve_{user_id}"),
            InlineKeyboardButton(text="❌ Rad etish", callback_data=f"reject_{user_id}")
        ]
    ])

def lessons_kb(lessons: list):
    buttons = []
    for lesson in lessons:
        lesson_id, title, desc, file_id, number, created = lesson
        buttons.append([InlineKeyboardButton(
            text=f"📹 {number}-dars: {title}",
            callback_data=f"lesson_{lesson_id}"
        )])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def admin_lessons_kb(lessons: list):
    buttons = []
    for lesson in lessons:
        lesson_id, title, desc, file_id, number, created = lesson
        buttons.append([
            InlineKeyboardButton(text=f"📹 {number}. {title}", callback_data=f"view_{lesson_id}"),
            InlineKeyboardButton(text="🗑", callback_data=f"del_{lesson_id}")
        ])
    return InlineKeyboardMarkup(inline_keyboard=buttons)
