# 📢 Telegram Reklama Tarqatish Boti

## Xususiyatlari

✅ **Majburiy Obuna Tizimi** - Foydalanuvchilar botdan foydalanish uchun kerakli kanallarga obuna bo'lishlari kerak

✅ **Admin Paneli** - Admin `/admin` buyrug'i orqali kiradi va guruhlarni boshqaradi

✅ **Reklama Tarqatish** - Foydalanuvchilar reklama xabarini (matn, rasm, video, fayl) tanlangan guruhlarga yuboradi

✅ **Avtomatik Takrorlash** - Reklama har 1 minutda tanlangan guruhga yuboriladi

✅ **Tarif Tizimi** - Admin har bir guruh uchun 1 soatlik narxini belgilaydi

✅ **Foydalanuvchi Kabinetı** - Balans va taklifnoma havolasi

## Installyatsiya

1. **Python va Virtual Environment o'rnatish:**
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/Mac
source .venv/bin/activate
```

2. **Kerakli paketlarni o'rnatish:**
```bash
pip install -r requirements.txt
```

3. **Bot tokenini o'rnatish:**
- `reklama.py` fayliga kirip `BOT_TOKEN` va `ADMIN_ID` o'rnatishlar qo'ying

## Ishlatilishi

### Bot Foydalanuvchisi Uchun

1. Botni `/start` buyrug'i orqali ishga tushiring
2. Majburiy kanallarga a'zo bo'ling
3. **📢 Reklama Tarqatish** tugmasini bosing
4. Reklama uchun guruhni tanlang (raqamini yozing)
5. Reklama xabarini yuboring (matn, rasm, video va h.k.)
6. Necha soat davom etsin deb kiriting

### Admin Uchun

1. `/admin` buyrug'ini yuboring
2. Quyidagi amallarni bajarishingiz mumkin:
   - ➕ **Guruh Qo'shish** - Reklama tarqatiladigan yangi guruh qo'shish
   - ➖ **Guruh O'chirish** - Guruhni o'chirish
   - ➕ **Majburiy Kanal Qo'shish** - Yangi majburiy kanal qo'shish
   - ➖ **Majburiy Kanal O'chirish** - Majburiy kanal o'chirish

## Ma'lumotlar Bazasi

Bot `bot_database.db` SQLite bazasida quyidagi jadvallarni saqlaydi:

- **target_groups** - Reklama uchun guruhlar
- **mandatory_channels** - Majburiy obuna kanallari
- **users** - Foydalanuvchilar va ularning balans
- **active_ads** - Aktiv reklamalar

## Xatolarni Tuzatish

**Agar bot "Unauthorized" xatosi berse:**
- Bot tokenini tekshiring
- Bot ma'lumotlarini yangilang

**Agar kanal a'zolari soni ko'rinmasa:**
- Bot guruh adminida bo'lishi kerak
- Guruh ID raqamini to'g'ri kiriting

**Agar reklama yuborilmasa:**
- Bot ma'lumotlarini 24 soat kutib ko'ring
- `bot_database.db` ma'lumotlar bazasini tekshiring

## Tahlil va Maintenance

- Bot har 1 minutda reklamalarni tekshiradi
- O'tgan vaqti o'tgan reklamalar avtomatik o'chiriladi
- Bazani o'rta-sezonda zaxira qiling

## Lisenziya

Bu kod erkin ishlatiladigan koddir. O'zingizning loyiha uchun tayyorlashiniz mumkin.
