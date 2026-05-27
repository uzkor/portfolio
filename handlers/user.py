from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from config import ADMIN_IDS, COURSE_PRICE
from database import add_user, get_user, get_all_lessons, get_lesson
from keyboards import main_menu_kb, approved_menu_kb, lessons_kb, approve_kb

router = Router()

class SubscribeState(StatesGroup):
    waiting_receipt = State()

# ── /start ──────────────────────────────────────────────────────
@router.message(CommandStart())
async def start(message: Message):
    await add_user(message.from_user.id, message.from_user.username, message.from_user.full_name)
    user = await get_user(message.from_user.id)
    status = user[3] if user else "pending"

    if status == "approved":
        await message.answer(
            f"👋 Xush kelibsiz, {message.from_user.first_name}!\n\n"
            "✅ Sizning obunangiz faol. Darslarni ko'rishingiz mumkin!",
            reply_markup=approved_menu_kb()
        )
    else:
        await message.answer(
            f"👋 Assalomu alaykum, {message.from_user.first_name}!\n\n"
            "🎓 Kurs botiga xush kelibsiz!\n\n"
            f"💰 Kurs narxi: <b>{COURSE_PRICE}</b>\n\n"
            "Obuna bo'lish uchun pastdagi tugmani bosing.",
            parse_mode="HTML",
            reply_markup=main_menu_kb()
        )

# ── Men haqimda ─────────────────────────────────────────────────
@router.message(F.text == "ℹ️ Men haqimda")
async def my_info(message: Message):
    user = await get_user(message.from_user.id)
    status_text = {
        "pending": "⏳ Ko'rib chiqilmoqda",
        "approved": "✅ Faol",
        "rejected": "❌ Rad etilgan"
    }.get(user[3] if user else "pending", "Noma'lum")

    await message.answer(
        f"👤 <b>Sizning ma'lumotlaringiz:</b>\n\n"
        f"🆔 ID: <code>{message.from_user.id}</code>\n"
        f"📛 Ism: {message.from_user.full_name}\n"
        f"📊 Holat: {status_text}",
        parse_mode="HTML"
    )

# ── Obuna bo'lish ────────────────────────────────────────────────
@router.message(F.text == "💳 Obuna bo'lish")
async def subscribe(message: Message, state: FSMContext):
    user = await get_user(message.from_user.id)
    if user and user[3] == "approved":
        await message.answer("✅ Siz allaqachon obuna bo'lgansiz!", reply_markup=approved_menu_kb())
        return
    if user and user[3] == "pending":
        await message.answer("⏳ Sizning arizangiz ko'rib chiqilmoqda. Iltimos kuting.")
        return

    await message.answer(
        f"💳 <b>To'lov ma'lumotlari:</b>\n\n"
        f"💰 Narx: <b>{COURSE_PRICE}</b>\n\n"
        "📱 <b>To'lov usullari:</b>\n"
        "• Click: +998 XX XXX XX XX\n"
        "• Payme: +998 XX XXX XX XX\n"
        "• Karta: 8600 XXXX XXXX XXXX\n\n"
        "✅ To'lovni amalga oshirgandan so'ng <b>chek (screenshot)</b> yuboring:",
        parse_mode="HTML"
    )
    await state.set_state(SubscribeState.waiting_receipt)

@router.message(SubscribeState.waiting_receipt, F.photo | F.document)
async def receipt_received(message: Message, state: FSMContext, bot: Bot):
    await state.clear()
    await add_user(message.from_user.id, message.from_user.username, message.from_user.full_name)

    # Adminlarga yuborish
    for admin_id in ADMIN_IDS:
        try:
            caption = (
                f"🔔 <b>Yangi obuna so'rovi!</b>\n\n"
                f"👤 Foydalanuvchi: {message.from_user.full_name}\n"
                f"🆔 ID: <code>{message.from_user.id}</code>\n"
                f"📱 Username: @{message.from_user.username or 'yoq'}"
            )
            if message.photo:
                await bot.send_photo(admin_id, message.photo[-1].file_id,
                                     caption=caption, parse_mode="HTML",
                                     reply_markup=approve_kb(message.from_user.id))
            else:
                await bot.send_document(admin_id, message.document.file_id,
                                        caption=caption, parse_mode="HTML",
                                        reply_markup=approve_kb(message.from_user.id))
        except Exception:
            pass

    await message.answer(
        "✅ Chekingiz qabul qilindi!\n\n"
        "⏳ Admin ko'rib chiqib, tez orada javob beradi."
    )

@router.message(SubscribeState.waiting_receipt)
async def receipt_wrong(message: Message):
    await message.answer("❗ Iltimos, to'lov cheki rasmini yoki faylini yuboring.")

# ── Darslar ──────────────────────────────────────────────────────
@router.message(F.text == "📚 Darslar")
async def show_lessons(message: Message):
    user = await get_user(message.from_user.id)
    if not user or user[3] != "approved":
        await message.answer("🔒 Darslarni ko'rish uchun avval obuna bo'lishingiz kerak!")
        return

    lessons = await get_all_lessons()
    if not lessons:
        await message.answer("📭 Hozircha darslar yo'q. Tez orada qo'shiladi!")
        return

    await message.answer(
        f"📚 <b>Kurs darslari ({len(lessons)} ta):</b>\n\nQuyidagi darslardan birini tanlang:",
        parse_mode="HTML",
        reply_markup=lessons_kb(lessons)
    )

@router.callback_query(F.data.startswith("lesson_"))
async def send_lesson(callback: CallbackQuery, bot: Bot):
    user = await get_user(callback.from_user.id)
    if not user or user[3] != "approved":
        await callback.answer("🔒 Ruxsat yo'q!", show_alert=True)
        return

    lesson_id = int(callback.data.split("_")[1])
    lesson = await get_lesson(lesson_id)
    if not lesson:
        await callback.answer("Dars topilmadi.", show_alert=True)
        return

    lesson_id, title, desc, file_id, number, created = lesson
    caption = f"📹 <b>{number}-dars: {title}</b>"
    if desc:
        caption += f"\n\n📝 {desc}"

    await bot.send_video(callback.from_user.id, file_id, caption=caption, parse_mode="HTML")
    await callback.answer()
