# 🎓 Kurs Telegram Boti

Obuna/to'lov orqali video darslarni tarqatuvchi Telegram boti.

## 📁 Fayl tuzilmasi

```
course_bot/
├── bot.py              # Asosiy fayl
├── config.py           # Sozlamalar
├── database.py         # Ma'lumotlar bazasi
├── keyboards.py        # Tugmalar
├── requirements.txt    # Kutubxonalar
└── handlers/
    ├── user.py         # Foydalanuvchi handlerlari
    └── admin.py        # Admin handlerlari
```

## 🚀 O'rnatish va ishga tushirish

### 1. Bot tokeni olish
1. Telegramda [@BotFather](https://t.me/BotFather) ga yozing
2. `/newbot` buyrug'ini yuboring
3. Bot nomini va username'ini kiriting
4. Berilgan tokenni nusxa oling

### 2. Admin ID olish
1. Telegramda [@userinfobot](https://t.me/userinfobot) ga yozing
2. U sizning ID raqamingizni ko'rsatadi

### 3. config.py ni sozlash
```python
BOT_TOKEN = "bu yerga tokeningizni qo'ying"
ADMIN_IDS = [sizning_id_raqamingiz]
COURSE_PRICE = "50,000 so'm"
```

### 4. Kutubxonalarni o'rnatish
```bash
pip install -r requirements.txt
```

### 5. Botni ishga tushirish
```bash
python bot.py
```

---

## 👤 Foydalanuvchi uchun qanday ishlaydi

1. `/start` — Botni ishga tushiradi
2. **Obuna bo'lish** — To'lov ma'lumotlarini ko'rsatadi
3. Chek (screenshot) yuboradi
4. Admin tasdiqlashini kutadi
5. ✅ Tasdiqlangach darslarni ko'ra oladi

## 🔧 Admin uchun buyruqlar

- `/admin` — Admin panelni ochish
- **👥 Kutayotganlar** — Obuna so'ragan foydalanuvchilar
- **✅ Tasdiqlangan** — Faol foydalanuvchilar ro'yxati
- **🎬 Dars qo'shish** — Yangi video dars yuklash
- **📋 Darslar ro'yxati** — Darslarni ko'rish/o'chirish
- **📢 Xabar yuborish** — Barcha foydalanuvchilarga xabar

## ☁️ Server (Hosting) da ishlatish

### VPS/Server uchun (systemd service):
```bash
# /etc/systemd/system/coursebot.service fayl yarating
[Unit]
Description=Course Telegram Bot
After=network.target

[Service]
WorkingDirectory=/home/ubuntu/course_bot
ExecStart=/usr/bin/python3 bot.py
Restart=always
User=ubuntu

[Install]
WantedBy=multi-user.target
```
```bash
systemctl enable coursebot
systemctl start coursebot
```

### Render.com (bepul hosting):
1. GitHub'ga yuklang
2. render.com da "Web Service" yarating
3. Build command: `pip install -r requirements.txt`
4. Start command: `python bot.py`
5. Environment variables da `BOT_TOKEN` ni qo'shing
