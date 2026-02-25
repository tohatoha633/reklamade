"""
🤖 TELEGRAM BOT SOZLAMALAR
Ushbu faylni reklama.py ga nusxalashingiz mumkin
"""

# ===============================================
# 🔑 ASOSIY SOZLAMALAR
# ===============================================

BOT_TOKEN = "8363958999:AAHL8f51PfrAAHV_4j6wBwXv3gqBeZQ9HCA"
# Bot tokenini bu yerga kiriting. 
# Qanday olish:
# 1. Telegramda @BotFather botiga yozing
# 2. /newbot komandasi yuboring
# 3. Bot nomini va username ni kiriting
# 4. Token orasiz copy qiling

ADMIN_ID = 7614962801
# Sizning Telegram ID raqamingiz
# Qanday topish:
# 1. @userinfobot botiga yozing
# 2. /start bosing
# 3. Raqamni ko'rasiz

DATABASE_NAME = "bot_database.db"
# Ma'lumotlar bazasining nomi

# ===============================================
# 📊 REKLAMA YUBORISH SOZLAMALARI
# ===============================================

AD_SEND_INTERVAL = 60  # Sekund ichida
# Har qancha vaqtda reklama yuboriladi
# Masalan:
#   60 = 1 minut (tavsiya qilinadi)
#   120 = 2 minut
#   300 = 5 minut

# ===============================================
# 💰 REFERAL BONUSI
# ===============================================

REFERRAL_BONUS = 200  # So'm
# Do'st taklif qilganda beriladi

# ===============================================
# 📝 BOT XABARLARI - O'zbek tilida
# ===============================================

MESSAGES = {
    "welcome": """
👋 Assalamu alaikum {first_name}!

Bot taqdimoti va reklama tarqatish tizimiga xush kelibsiz!

🎯 Ushbu bot orqali siz o'z reklamangizni turli guruhlarga avtomatik tarzda tarqatishingiz mumkin.
    """,
    
    "subscribe_required": """
👋 Assalomu alaykum, {first_name}!

Botdan foydalanish uchun quyidagi kanallarga a'zo bo'ling:
    """,
    
    "already_subscribed": "✅ Tekshirish",
    
    "select_group": "📊 Reklama uchun guruhni tanlang (raqamini yozing):",
    
    "group_selected": """
✅ Guruh tanlandi.
Endi reklama xabarini yuboring (Matn, Rasm, Video, Fayl...):
    """,
    
    "set_duration": "⏰ Reklama necha soat davom etsin? (faqat raqam, masalan: 24)",
    
    "ad_accepted": """
✅ Reklama qabul qilindi!
Tanlangan guruhga {duration} soat davomida har daqiqada yuboriladi.
    """,
    
    "admin_panel": """
⚙️ Admin Paneli

Quyidagi amallardan birini tanlang:
    """,
    
    "group_added": "✅ Guruh muvaffaqiyatli qo'shildi!",
    "group_removed": "✅ Guruh muvaffaqiyatli o'chirildi!",
    "channel_added": "✅ Majburiy kanal qo'shildi!",
    "channel_removed": "✅ Majburiy kanal o'chirildi!",
    
    "error_invalid_number": "❌ Iltimos raqam kiriting!",
    "error_no_groups": "❌ Guruhlar mavjud emas!",
    "error_not_admin": "❌ Siz admin emassiz!",
    
    "cabinet": "📱 Kabinet",
    "cabinet_info": """
📱 <b>Kabinet</b>

👤 ID: <code>{user_id}</code>
💰 Balans: {balance} so'm

🔗 <b>Sizning taklif havolangiz:</b>
<code>{ref_link}</code>

Do'stingizni taklif qiling va {bonus} so'm ega bo'ling!
    """,
}

# ===============================================
# 🔐 XAVFSIZLIK
# ===============================================

# Quyidagi sozlamalar juda muhim!
# Tokenni hech qachon ommaviy qilmang
# Database ni zaxira qiling

ENABLE_LOGGING = True
# Botning harakatlari logga yoziladi

LOG_FILE = "bot.log"
# Log fayli bu nomda saqlanadi

# ===============================================
# 🌐 TELEGRAM API SOZLAMALARI
# ===============================================

# Shularni o'zgartirmang faqat bilimingiz bo'lsa
TELEGRAM_API_TIMEOUT = 30  # Sekund
TELEGRAM_REQUEST_KWARGS = {
    'read_timeout': 30,
    'write_timeout': 30,
    'connect_timeout': 30,
}

# ===============================================
# ⚡ EMOJI LARNI SOZLANG
# ===============================================

EMOJI = {
    'success': '✅',
    'error': '❌',
    'warning': '⚠️',
    'info': 'ℹ️',
    'money': '💰',
    'users': '👥',
    'group': '👥',
    'channel': '📢',
    'ads': '📢',
    'settings': '⚙️',
    'back': '🔙',
    'home': '🏠',
    'menu': '📋',
}

# ===============================================
# ISHLATILISHNI YAKUNLASH
# ===============================================

"""
Saqlang va reklama.py ni quyidagi satrlarni o'zgartiring:

BOT_TOKEN = "8363958999:AAHL8f51PfrAAHV_4j6wBwXv3gqBeZQ9HCA"
ADMIN_ID = 7614962801

O'zingizga tegishli qiymatlarni kiriting!
"""
