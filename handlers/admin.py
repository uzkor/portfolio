from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from config import ADMIN_IDS
from database import (get_all_pending, get_all_approved, update_user_status,
                      add_lesson, get_all_lessons, delete_lesson)
from keyboards import admin_menu_kb, admin_lessons_kb

router = Router()

def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS

class AddLessonState(StatesGroup):
    waiting_video = State()
    waiting_title = State()
    waiting_description = State()
    waiting_number = State()

class BroadcastState(StatesGroup):
    waiting_message = State()

# ── Admin panel ──────────────────────────────────────────────────
@router.message(Command("admin"))
async def admin_panel(message: Message):
    if not is_admin(message.from_user.id):
        return
    await message.answer("🔧 <b>Admin panel</b>", parse_mode="HTML", reply_markup=admin_menu_kb())

# ── Kutayotganlar ────────────────────────────────────────────────
@router.message(F.text == "👥 Kutayotganlar")
async def pending_users(message: Message):
    if not is_admin(message.from_user.id):
        return
    users = await get_all_pending()
    if not users:
        await message.answer("✅ Kutayotgan foydalanuvchi yo'q.")
        return
    text = f"⏳ <b>Kutayotganlar ({len(users)} ta):</b>\n\n"
    for u in users:
        text += f"👤 {u[2]} | ID: <code>{u[0]}</code> | @{u[1] or 'yoq'}\n"
    await message.answer(text, parse_mode="HTML")

# ── Tasdiqlangan foydalanuvchilar ────────────────────────────────
@router.message(F.text == "✅ Tasdiqlangan")
async def approved_users(message: Message):
    if not is_admin(message.from_user.id):
        return
    users = await get_all_approved()
    if not users:
        await message.answer("📭 Tasdiqlangan foydalanuvchi yo'q.")
        return
    text = f"✅ <b>Tasdiqlangan ({len(users)} ta):</b>\n\n"
    for u in users:
        text += f"👤 {u[2]} | ID: <code>{u[0]}</code>\n"
    await message.answer(text, parse_mode="HTML")

# ── Approve / Reject callback ────────────────────────────────────
@router.callback_query(F.data.startswith("approve_"))
async def approve_user(callback: CallbackQuery, bot: Bot):
    if not is_admin(callback.from_user.id):
        return
    user_id = int(callback.data.split("_")[1])
    await update_user_status(user_id, "approved")
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(f"✅ Foydalanuvchi <code>{user_id}</code> tasdiqlandi.", parse_mode="HTML")

    try:
        from keyboards import approved_menu_kb
        await bot.send_message(
            user_id,
            "🎉 <b>Tabriklaymiz!</b>\n\nObunangiz tasdiqlandi! Endi darslarni ko'rishingiz mumkin. 📚",
            parse_mode="HTML",
            reply_markup=approved_menu_kb()
        )
    except Exception:
        pass
    await callback.answer()

@router.callback_query(F.data.startswith("reject_"))
async def reject_user(callback: CallbackQuery, bot: Bot):
    if not is_admin(callback.from_user.id):
        return
    user_id = int(callback.data.split("_")[1])
    await update_user_status(user_id, "rejected")
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(f"❌ Foydalanuvchi <code>{user_id}</code> rad etildi.", parse_mode="HTML")

    try:
        from keyboards import main_menu_kb
        await bot.send_message(
            user_id,
            "❌ Afsuski, to'lovingiz tasdiqlanmadi.\n\nIltimos, qaytadan to'g'ri chek yuboring.",
            reply_markup=main_menu_kb()
        )
    except Exception:
        pass
    await callback.answer()

# ── Dars qo'shish ────────────────────────────────────────────────
@router.message(F.text == "🎬 Dars qo'shish")
async def add_lesson_start(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await message.answer("📹 Dars videosini yuboring:")
    await state.set_state(AddLessonState.waiting_video)

@router.message(AddLessonState.waiting_video, F.video)
async def got_video(message: Message, state: FSMContext):
    await state.update_data(file_id=message.video.file_id)
    await message.answer("📝 Dars nomini kiriting (masalan: Python o'zgaruvchilar):")
    await state.set_state(AddLessonState.waiting_title)

@router.message(AddLessonState.waiting_title)
async def got_title(message: Message, state: FSMContext):
    await state.update_data(title=message.text)
    await message.answer("📄 Dars tavsifini kiriting (yoki /skip bosing):")
    await state.set_state(AddLessonState.waiting_description)

@router.message(AddLessonState.waiting_description)
async def got_description(message: Message, state: FSMContext):
    desc = "" if message.text == "/skip" else message.text
    await state.update_data(description=desc)
    await message.answer("🔢 Dars raqamini kiriting (masalan: 1, 2, 3...):")
    await state.set_state(AddLessonState.waiting_number)

@router.message(AddLessonState.waiting_number)
async def got_number(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("❗ Faqat raqam kiriting!")
        return
    data = await state.get_data()
    await add_lesson(data["title"], data["description"], data["file_id"], int(message.text))
    await state.clear()
    await message.answer(
        f"✅ <b>{message.text}-dars qo'shildi!</b>\n\n"
        f"📹 Nom: {data['title']}",
        parse_mode="HTML",
        reply_markup=admin_menu_kb()
    )

# ── Darslar ro'yxati ─────────────────────────────────────────────
@router.message(F.text == "📋 Darslar ro'yxati")
async def list_lessons(message: Message):
    if not is_admin(message.from_user.id):
        return
    lessons = await get_all_lessons()
    if not lessons:
        await message.answer("📭 Hozircha darslar yo'q.")
        return
    await message.answer(
        f"📋 <b>Darslar ({len(lessons)} ta):</b>\n🗑 o'chirish uchun belgiga bosing",
        parse_mode="HTML",
        reply_markup=admin_lessons_kb(lessons)
    )

@router.callback_query(F.data.startswith("del_"))
async def delete_lesson_cb(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    lesson_id = int(callback.data.split("_")[1])
    await delete_lesson(lesson_id)
    lessons = await get_all_lessons()
    await callback.message.edit_text(
        f"📋 <b>Darslar ({len(lessons)} ta):</b>",
        parse_mode="HTML",
        reply_markup=admin_lessons_kb(lessons) if lessons else None
    )
    await callback.answer("🗑 O'chirildi!")

# ── Xabar yuborish (broadcast) ───────────────────────────────────
@router.message(F.text == "📢 Xabar yuborish")
async def broadcast_start(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await message.answer("📢 Barcha foydalanuvchilarga yuboriladigan xabarni yozing:")
    await state.set_state(BroadcastState.waiting_message)

@router.message(BroadcastState.waiting_message)
async def broadcast_send(message: Message, state: FSMContext, bot: Bot):
    await state.clear()
    users = await get_all_approved()
    sent, failed = 0, 0
    for user in users:
        try:
            await bot.send_message(user[0], f"📢 <b>Yangi xabar:</b>\n\n{message.text}", parse_mode="HTML")
            sent += 1
        except Exception:
            failed += 1
    await message.answer(
        f"📢 Xabar yuborildi!\n✅ Yuborildi: {sent}\n❌ Xatolik: {failed}",
        reply_markup=admin_menu_kb()
    )
