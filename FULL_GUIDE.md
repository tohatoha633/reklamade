# 🤖 Telegram Reklama Bot - Qo'llanma (Uzbek)

## 📋 Mundarija
1. [Nima bu bot?](#nima-bu-bot)
2. [Talablar](#talablar)
3. [Installyatsiya](#installyatsiya)
4. [Sozlamalar](#sozlamalar)
5. [Ishlatilishi](#ishlatilishi)
6. [Admin Komandalar](#admin-komandalar)
7. [Xatolarni Tuzatish](#xatolarni-tuzatish)

---

## Nima bu bot?

Bu Telegram boti reklama tarqatish uchun mo'ljallangan. Shuni asosiy xususiyatlari:

✨ **Asosiy Xususiyatlari:**
- Majburiy obuna tizimi (foydalanuvchilar kanalga obuna bo'lishlari kerak)
- Admin paneli (guruh va kanal boshqaruvi)
- Avtomatik reklama tarqatish (har 1 minutda)
- Turli reklama formatларини qo'llash (matn, rasm, video, fayl)
- Foydalanuvchi kabinetı va taklifnoma tizimi

---

## Talablar

- **Python 3.8+** o'rnatilgan bo'lishi kerak
- **Telegram Desktop yoki Telegram App** o'rnatilgan bo'lishi kerak
- **Bot Token** (BotFather orqali olingan)
- **Admin ID** (o'zingizning Telegram ID)

---

## Installyatsiya

### Windows

**1-qadam: Setup o'tkazish**
```bash
setup_env.bat
```
Bu script Python virtual environment o'rnatadi va barcha paketlarni o'natadi.

**2-qadam: Sozlamalarni o'rnatish**
- `reklama.py` faylini oching
- `BOT_TOKEN` qiymatini o'znigizga o'zgartiring
- `ADMIN_ID` qiymatini o'znigizga o'zgartiring
- Saqlang

**3-qadam: Botni ishga tushirish**
```bash
run_bot.bat
```
yoki batafsil output uchun:
```bash
run_bot_verbose.bat
```

### Linux / Mac

**1-qadam: Virtual Environment yaratish**
```bash
python3 -m venv .venv
source .venv/bin/activate  # Linux/Mac
```

**2-qadam: Paketlarni o'natish**
```bash
pip install -r requirements.txt
```

**3-qadam: Botni ishga tushirish**
```bash
python3 reklama.py
```

---

## Sozlamalar

`reklama.py` faylining boshida quyidagi ma'lumotlarni to'g'ri kiriting:

```python
BOT_TOKEN = "YOUR_BOT_TOKEN"  # BotFather orqali oling
ADMIN_ID = YOUR_ADMIN_ID      # O'zingizning ID raqami
```

### BOT_TOKEN ni qanday olish?

1. Telegramda `@BotFather` botiga yozing
2. `/newbot` komandasi yuboring
3. Bot nomini kiriting (masalan: "Reklama Bot")
4. Unique username kiriting (masalan: "my_reklama_bot")
5. Token orasiz copy qiling va `reklama.py` ga kiriting

### ADMIN_ID ni qanday topish?

1. Telegramda `@userinfobot` botiga yozing
2. `/start` bosing
3. O'zingizning ID raqami ko'rsa oladi
4. Bu raqamni `reklama.py` ga kiriting

---

## Ishlatilishi

### Foydalanuvchi Uchun

#### 1. Botni Ishga Tushirish
```
/start komandasi yuboring
```

#### 2. Majburiy Kanallarga A'zo Bo'lish
- Agar kanal mavjud bo'lsa, a'zo bo'lish tugmalarini ko'rasiz
- Hamma kanallarga a'zo bo'lganidan keyin ✅ Tekshirish tugmasini bosing

#### 3. Reklama Yuborish
1. **📢 Reklama Tarqatish** tugmasini bosing
2. Mavliyd bo'lgan **guruhlar ro'yxatini** ko'rasiz:
   - Raqami (1, 2, 3...)
   - Nomi
   - Obunachilar soni
   - 1 soat narxi
3. Guruh raqamini yozing (masalan: `1`)
4. Reklama xabarini yuboring:
   - Matn
   - Rasm
   - Video
   - Fayl
   - Yoki ularning kombinatsiyasi
5. Necha soat davom etsin deb kiriting (masalan: `24`)
6. ✅ Reklama qabul qilindi! Bot har daqiqada tanlangan guruhga yuboradi

#### 4. Kabineti Ko'rish
- **📱 Kabinet** tugmasini bosing
- Balans ko'rasiz
- Taklifnoma havolasini orasiz

---

## Admin Komandalar

### Admin Paneliga Kirish

```
/admin komandasi yuboring
```

### Admin Amalları

#### 1. ➕ Guruh Qo'shish

Reklama tarqatiladigan yangi guruh qo'shish uchun:

1. `/admin` → **➕ Guruh Qo'shish**
2. Guruh nomini kiriting (masalan: "Texnologiya Guruhi")
3. Guruhning **Chat ID** sini kiriting
   - ⚠️ Bot shu guruhda **ADMIN** bo'lishi kerak!
   - Qanday Chat ID topish:
     1. Guruhga bot yuboring
     2. Bot guruh adminiga qo'shishni tasdi qiling
     3. @userinfobot botiga istalgan xabarni forward qiling
     4. Chat ID `chatid: -100123456789` ko'rsa oladi
4. 1 soatlik narxini kiriting (masalan: `50`)
5. ✅ Muvaffaqiyatli qo'shildi!

#### 2. ➖ Guruh O'chirish

Guruhni bazadan o'chirish uchun:

1. `/admin` → **➖ Guruh O'chirish**
2. Mavliyd bo'lgan barcha guruhlar ro'yxati ko'rsa oladi
3. O'chirish uchun ID raqamni kiriting
4. ✅ Muvaffaqiyatli o'chirildi!

#### 3. ➕ Majburiy Kanal Qo'shish

Foydalanuvchilar botdan foydalanishdan oldin obuna bo'lishlari kerak bo'lgan kanal qo'shish:

1. `/admin` → **➕ Majburiy Kanal Qo'shish**
2. Kanal **Chat ID** sini kiriting
   - Private kanalda `/start` botiga yuborib ID topishingiz mumkin
   - @userinfobot orqali ham topishingiz mumkin
3. Kanalga kirish **URL** sini kiriting (masalan: `https://t.me/mychannel`)
4. Kanal nomini kiriting (masalan: "Yangi Xabarlar")
5. ✅ Muvaffaqiyatli qo'shildi!

#### 4. ➖ Majburiy Kanal O'chirish

Kanal o'chirish uchun:

1. `/admin` → **➖ Majburiy Kanal O'chirish**
2. Mavliyd bo'lgan kanallar ro'yxatini ko'rasiz
3. O'chirish uchun ID raqamni kiriting
4. ✅ Muvaffaqiyatli o'chirildi!

---

## Xatolarni Tuzatish

### ❌ "Unauthorized" Xatosi

**Sabab:** Bot tokenı noto'g'ri yoki mavjud emas

**Yechim:**
1. BotFather orqali tokenni qayta oling
2. `reklama.py` dagi `BOT_TOKEN` qiymatini tekshiring
3. Botni qayta ishga tushiring

### ❌ "Bad Request: Chat not found"

**Sabab:** Guruh Chat ID noto'g'ri

**Yechim:**
1. Chat ID raqamni to'g'ri kiriting (minus bilan `-100123456789`)
2. Agar Private guruh bo'lsa, bot shunga admin qiling
3. `/admin` → **➖ Guruh O'chirish** orqali o'chrip qayta qo'shing

### ❌ Kanal A'zolari Soni Ko'rinmaydi

**Sabab:** Bot kanalga admin emas

**Yechim:**
1. Kanalga botni admin qiling
2. Qayta `/admin` orqali guruh qo'shing

### ❌ Reklama Yuborilmaydi

**Sabab:** Bot guruhda admin emas yoki vaqt tugagan

**Yechim:**
1. Botni reklama uchun belgilangan guruhga admin qiling
2. `bot_database.db` faylining mavjudligini tekshiring
3. Bot online bo'lganini tekshiring (terminal yoki log faylida)

### ❌ "Chat member is restricted or limited"

**Sabab:** Foydalanuvchi kanal yoki guruhdan chiqarilgan yoki ban qilingan

**Yechim:**
- Foydalanuvchini kanalga qayta qo'shing
- Bot otashartlari to'g'ri bo'lganini tekshiring

---

## Database

Bot `bot_database.db` SQLite faylida ma'lumotlarni saqlaydi:

- **target_groups** - Reklama uchun guruhlar
- **mandatory_channels** - Majburiy obuna kanallari
- **users** - Foydalanuvchilar
- **active_ads** - Aktiv reklamalar

**Zaxira qilish:**
```bash
# Database faylni saqlangan joyga nusxa qiling
cp bot_database.db bot_database_backup.db
```

---

## Qayta Ishga Tushirish

Agar botni to'xtatishni xohlasangiz:

**Windows:**
- Terminal yoki cmd da `Ctrl + C` bosing

**Linux/Mac:**
- Terminal da `Ctrl + C` bosing

Botni qayta ishga tushirish uchun:
- Windows: `run_bot.bat` ishga tushiring
- Linux/Mac: `python3 reklama.py` bayaning

---

## Foydalanishni Takomillashtirish

### Reklama Yuborish Vaqtini O'zgartirish

`reklama.py` da topib o'zgartiring:
```python
interval=60  # Sekund ichida (60 = 1 minut)
```

### Yangi Admin Qo'shish

`reklama.py` da `ADMIN_ID` ni array qiling:
```python
ADMIN_IDS = [7614962801, 123456789]  # Bir nechtasi mumkin
```

---

## Qo'shimcha Malumot

- **Telegram Bot API:** https://core.telegram.org/bots/api
- **Python Telegram Bot Dokumentasiyasi:** https://python-telegram-bot.readthedocs.io/
- **SQLite Dokumentasiyasi:** https://www.sqlite.org/docs.html

---

## Litsenziya

Bu kod erkin ishlatiladigan koddir. O'zingizning loyiha uchun tayyorlashiniz mumkin.

---

**Savollar bo'lsa:**
1. Xatoni oxirgiga qadar o'qib chiqing
2. `bot.log` faylida tafsilotlarni izlang
3. BotFather orqali tokenni qayta tekshiring
4. Database faylini zaxira qilib qayta o'natib ko'ring

**Omad rezi! 🚀**
