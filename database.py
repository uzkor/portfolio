import aiosqlite
from config import DB_FILE

async def init_db():
    async with aiosqlite.connect(DB_FILE) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                full_name TEXT,
                status TEXT DEFAULT 'pending',  -- pending, approved, rejected
                joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS lessons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                file_id TEXT NOT NULL,
                lesson_number INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.commit()

# ── Foydalanuvchilar ────────────────────────────────────────────
async def add_user(user_id: int, username: str, full_name: str):
    async with aiosqlite.connect(DB_FILE) as db:
        await db.execute(
            "INSERT OR IGNORE INTO users (user_id, username, full_name) VALUES (?, ?, ?)",
            (user_id, username, full_name)
        )
        await db.commit()

async def get_user(user_id: int):
    async with aiosqlite.connect(DB_FILE) as db:
        async with db.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)) as cur:
            return await cur.fetchone()

async def get_all_pending():
    async with aiosqlite.connect(DB_FILE) as db:
        async with db.execute("SELECT * FROM users WHERE status = 'pending'") as cur:
            return await cur.fetchall()

async def get_all_approved():
    async with aiosqlite.connect(DB_FILE) as db:
        async with db.execute("SELECT * FROM users WHERE status = 'approved'") as cur:
            return await cur.fetchall()

async def update_user_status(user_id: int, status: str):
    async with aiosqlite.connect(DB_FILE) as db:
        await db.execute("UPDATE users SET status = ? WHERE user_id = ?", (status, user_id))
        await db.commit()

# ── Darslar ─────────────────────────────────────────────────────
async def add_lesson(title: str, description: str, file_id: str, lesson_number: int):
    async with aiosqlite.connect(DB_FILE) as db:
        await db.execute(
            "INSERT INTO lessons (title, description, file_id, lesson_number) VALUES (?, ?, ?, ?)",
            (title, description, file_id, lesson_number)
        )
        await db.commit()

async def get_all_lessons():
    async with aiosqlite.connect(DB_FILE) as db:
        async with db.execute("SELECT * FROM lessons ORDER BY lesson_number") as cur:
            return await cur.fetchall()

async def get_lesson(lesson_id: int):
    async with aiosqlite.connect(DB_FILE) as db:
        async with db.execute("SELECT * FROM lessons WHERE id = ?", (lesson_id,)) as cur:
            return await cur.fetchone()

async def delete_lesson(lesson_id: int):
    async with aiosqlite.connect(DB_FILE) as db:
        await db.execute("DELETE FROM lessons WHERE id = ?", (lesson_id,))
        await db.commit()
