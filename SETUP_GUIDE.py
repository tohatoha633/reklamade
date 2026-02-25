#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🤖 TELEGRAM REKLAMA TARQATISH BOTI
Sahifani tanishtirish va sozlamalar fayli

Ushbu fayl botning ishlash jarayonini tushuntirib beradi.
"""

# ============================================================
# 1. BOTNI ISHGA TUSHIRISH
# ============================================================

"""
Windows:
    cd c:\Users\Lenovo\Desktop\reklama
    .venv\Scripts\python.exe reklama.py

Linux/Mac:
    cd ~/Desktop/reklama
    source .venv/bin/activate
    python reklama.py
"""

# ============================================================
# 2. DASTLABKI SOZLAMALAR
# ============================================================

"""
reklama.py fayliga kirip o'rnatishlarni qutqaring:

BOT_TOKEN = "SIZNING_BOT_TOKENINGIZ"  # https://t.me/BotFather dan oling
ADMIN_ID = SIZNING_TELEGRAM_ID_RAQAMINGIZ  # Raqamni oling @userinfobot dan
"""

# ============================================================
# 3. BU BOTDA NIMA MAVJUD?
# ============================================================

"""
✨ BOTNING XUSUSIYATLARI:

1. MAJBURIY OBUNA TIZIMI
   - Botni ishlatish uchun foydalanuvchilar kanallarga obuna bo'lishlari kerak
   - Admin qo'shgan hamma kanal majburiy bo'ladi
   - Obunani tekshirish avtomatik

2. ADMIN PANELI (/admin)
   - Guruhlarni qo'shish va o'chirish
   - Majburiy kanallarni boshqarish
   - Har guruh uchun narx belgilash

3. REKLAMA TARQATISH
   - Foydalanuvchi guruhni tanlaydi
   - Barcha reklama turini yubora oladi (matn, rasm, video, fayl, GIF)
   - Bot avtomatik har daqiqada reklamani tanlangan guruhga yuboradi

4. TARIFLAR
   - Admin har bir guruh uchun 1 soatlik narxini belgilaydi
   - Foydalanuvchi ko'raydi:
     * Guruh nomi
     * Obunachilar soni
     * 1 soat narxi

5. FOYDALANUVCHI KABINETI
   - Balans ko'rish
   - Taklifnoma havolasi olish
   - Do'stni taklif qilish uchun 200 so'm olish
"""

# ============================================================
# 4. ASOSIY KOMANDALAR
# ============================================================

"""
FOYDALANUVCHILAR UCHUN:
- /start       : Botni ishga tushirish
- 📢 Knopka    : Reklama tarqatish bo'limi

ADMIN UCHUN:
- /admin       : Admin paneliga kirish

BARCHAGA:
- /cancel      : Jarayonni bekor qilish
"""

# ============================================================
# 5. DATABASE STRUKTURA
# ============================================================

"""
SQLite database (bot_database.db) quyidagi jadvallarni o'z ichiga oladi:

┌─ target_groups ─────────────────────┐
│ id (PRIMARY KEY)                    │
│ name (TEXT) - Guruh nomi            │
│ chat_id (INTEGER) - Telegram ID      │
│ price (REAL) - 1 soat narxi         │
└─────────────────────────────────────┘

┌─ mandatory_channels ────────────────┐
│ id (PRIMARY KEY)                    │
│ chat_id (INTEGER) - Kanal ID        │
│ title (TEXT) - Kanal nomi           │
│ invite_link (TEXT) - URL            │
└─────────────────────────────────────┘

┌─ users ─────────────────────────────┐
│ id (PRIMARY KEY)                    │
│ user_id (UNIQUE INTEGER)            │
│ username (TEXT)                     │
│ first_name (TEXT)                   │
│ joined_at (TIMESTAMP)               │
│ balance (REAL) - balans             │
│ referrer_id (INTEGER)               │
│ referral_status (TEXT)              │
└─────────────────────────────────────┘

┌─ active_ads ────────────────────────┐
│ id (PRIMARY KEY)                    │
│ target_chat_id (INTEGER)            │
│ from_chat_id (INTEGER)              │
│ message_id (INTEGER)                │
│ end_time (TIMESTAMP)                │
└─────────────────────────────────────┘
"""

# ============================================================
# 6. ISH JARAYONI
# ============================================================

"""
FOYDALANUVCHI REKLAMA YUBORADIGAN JARAYON:

1. /start komandasi yoki Botni tanlash
   ↓
2. Majburiy kanallarga a'zo bo'lish tekshiriladi
   ↓
3. Menu ko'rsatiladi (Reklama Tarqatish | Kabinet)
   ↓
4. "📢 Reklama Tarqatish" tugmasini bosish
   ↓
5. Avaliyo mumkin bo'lgan guruhlar ro'yxati:
   - Nomi
   - Obunachilar soni
   - 1 soat narxi
   ↓
6. Foydalanuvchi guruh raqamini yozadi
   ↓
7. Bot: "Reklama xabarini yuboring"
   ↓
8. Foydalanuvchi, rasm, video, fayl yuboradi
   ↓
9. Bot: "Necha soat davom etsin?"
   ↓
10. Foydalanuvchi soatni yozadi (masalan: 24)
   ↓
11. ✅ Reklama qabul qilindi!
   ↓
12. Bot har 1 minutda reklamani tanlangan guruhga yuboradi
   ↓
13. Vaqt tugagandan keyin reklama o'chiriladi

ADMIN REKLAMA BOSHQARISH JARAYONI:

1. /admin komandasi
   ↓
2. Amallar menyu:
   - ➕ Guruh Qo'shish
   - ➖ Guruh O'chirish
   - ➕ Majburiy Kanal Qo'shish
   - ➖ Majburiy Kanal O'chirish
   ↓
3. Admin amalni tanlaydi va ma'lumotlarni kiradi
   ↓
4. ✅ Muvaffaqiyatli

GURUH QOSHISH JARAYONI:

1. ➕ Guruh Qo'shish → Nomi kiriting
   ↓
2. Guruhning Chat ID sini kiriting
   ⚠️ Bot shu guruhda ADMIN bo'lishi kerak!
   ↓
3. 1 soatlik narxini kiriting (masalan: 50000 so'm)
   ↓
4. ✅ Qo'shildi!

CHAT ID NI QANDAY TOPISH:

1. Guruhga bot yuboring
2. Guruhda istalgan xabar yuboring
3. @userinfobot botiga o'ting
4. /start bosing
5. Guruhdan xabarni forward qiling
6. Chat ID ko'rsa oladi
"""

# ============================================================
# 7. XATOLARNI TUZATISH
# ============================================================

"""
🔴 MUAMMO: "Unauthorized" xatosi
✅ YECHIM: 
   - BotFather orqali tokenni anikeleshtirib oling
   - Tokeni to'g'ri reklama.py ga kiriting

🔴 MUAMMO: Kanal a'zolari soni ko'rinmaydi
✅ YECHIM:
   - Bot shu kanalda admin bo'lishi kerak
   - Raqamni -100... formatida kiriting

🔴 MUAMMO: Reklama yuborilmaydi
✅ YECHIM:
   - Vaqt to'g'ri bo'lganini tekshiring
   - Bot ha online bo'lishini tekshiring
   - Database sharpili bo'lganini tekshiring

🔴 MUAMMO: Foydalanuvchi obuna tekshirilmaydi
✅ YECHIM:
   - Kanal invite linki to'g'ri bo'lganini tekshiring
   - Kanal yopiq bo'lmaganini tekshiring
"""

# ============================================================
# 8. XAVFSIZLIK ESLATMALARI
# ============================================================

"""
⚠️ MUHIM ESLATMALAR:

1. BOT TOKENINI HECH QACHON OMMAVIY QO'LMANG
   - Bu maxfiy ma'lumot
   - Bermiing repozitoriyaga

2. DATABASE NI ZAXIRA QILING
   - bot_database.db ni muntazam zaxiralang
   - Oqilsiz o'chirishdan saqlaning

3. ADMIN ID NI TO'G'RI BELGILANG
   - Faqat siz administratsiya qila olasiz
   - Boshqa admin qo'shish uchun kodni tahrirlab

4. REKLAMA SPAMI OLDINI OLISH
   - Foydalanuvchilar spam reklama yuborishlarini oldini oling
   - Faqat o'zingizning guruhlarda tarq eting
"""

# ============================================================
# 9. MUHIM VAQTLAR
# ============================================================

"""
Reklama yuborish intervalı: 60 soniya (1 minut)
Database tekshirish: Avtomatik 1 minutda 1 martta
O'tgan reklamalarni tozalash: Avtomatik

Bu sozlamalarni reklama.py dagi:
application.job_queue.run_repeating(
    distribute_ads,
    interval=60,  # <- Bu yerda o'zgartirishingiz mumkin
    first=1
)
"""

# ============================================================
# 10. YANADA MA'LUMOT OLISH
# ============================================================

"""
Agar sizga yanada ma'lumot kerak bo'lsa:
- Python Telegram Bot dokumentasiyasi: https://python-telegram-bot.readthedocs.io/
- Telegram Bot API: https://core.telegram.org/bots/api
- SQLite dokumentasiyasi: https://www.sqlite.org/docs.html

Muammolarni hal qiling yoki yanada ma'lumot olish uchun:
1. Kodni diqqat bilan o'qing
2. Xatoni oxirgiga qadar o'qing
3. Database faylni tekshiring
4. Bot logilarini izlang
"""
