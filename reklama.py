import logging
import sqlite3
import os
from datetime import datetime, timedelta
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update, ChatMember, LabeledPrice
from telegram.ext import (
    Application, CommandHandler, MessageHandler, CallbackQueryHandler, PreCheckoutQueryHandler,
    ConversationHandler, ContextTypes, filters, JobQueue
)
from telegram.error import TelegramError, BadRequest
import asyncio

# Sozlamalari
BOT_TOKEN = "8467011442:AAGsudP2QkSQ-ql4mBwWIV_dSljUQzVXHkg"  # O'zingizning bot tokenini shunga qo'ying
ADMIN_IDS = [7614962801, 7696027042]  # Adminlar ro'yxati
PAYMENT_PROVIDER_TOKEN = "SIZNING_CLICK_YOKI_PAYME_TOKENINGIZ" # BotFatherdan olingan to'lov tokeni

# Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Database
DB_NAME = "bot_database.db"

# Conversation states
(ADMIN_CHOICE, ADD_CHANNEL_ID, ADD_CHANNEL_LINK, ADD_CHANNEL_TITLE,
 ADD_GROUP_NAME, ADD_GROUP_ID, ADD_GROUP_PRICE, REMOVE_ITEM,
 SEND_MONEY_USER_ID, SEND_MONEY_AMOUNT) = range(10)
(USER_SELECT_GROUP, USER_SEND_AD, USER_SET_DURATION) = range(10, 13)

def init_db():
    """Database-ni boshlang'ich holatiga keltiring"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # Reklama tarqatiladigan guruhlar
    c.execute('''CREATE TABLE IF NOT EXISTS target_groups
                 (id INTEGER PRIMARY KEY, name TEXT, chat_id INTEGER, price REAL)''')
    
    # Majburiy obuna kanallari
    c.execute('''CREATE TABLE IF NOT EXISTS mandatory_channels
                 (id INTEGER PRIMARY KEY, chat_id INTEGER, title TEXT, invite_link TEXT)''')
    
    # Foydalanuvchilar jadvali
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY, user_id INTEGER UNIQUE, username TEXT, 
                 first_name TEXT, joined_at TIMESTAMP, balance REAL DEFAULT 0, 
                 referrer_id INTEGER, referral_status TEXT DEFAULT 'pending')''')
    
    # Mavjud jadvalga ustunlar qo'shish (eski baza uchun)
    try:
        c.execute("ALTER TABLE users ADD COLUMN balance REAL DEFAULT 0")
    except sqlite3.OperationalError:
        pass
    try:
        c.execute("ALTER TABLE users ADD COLUMN referrer_id INTEGER")
    except sqlite3.OperationalError:
        pass
    try:
        c.execute("ALTER TABLE users ADD COLUMN referral_status TEXT DEFAULT 'pending'")
    except sqlite3.OperationalError:
        pass

    # Aktiv reklamalar
    c.execute('''CREATE TABLE IF NOT EXISTS active_ads
                 (id INTEGER PRIMARY KEY, target_chat_id INTEGER, from_chat_id INTEGER, 
                 message_id INTEGER, end_time TIMESTAMP)''')
    
    conn.commit()
    conn.close()

def add_user(user_id, username, first_name, referrer_id=None):
    """Yangi foydalanuvchini qo'shing"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    try:
        c.execute('''INSERT INTO users (user_id, username, first_name, joined_at, balance, referrer_id, referral_status)
                     VALUES (?, ?, ?, ?, 0, ?, 'pending')''',
                  (user_id, username, first_name, datetime.now(), referrer_id))
        conn.commit()
    except sqlite3.IntegrityError:
        pass
    conn.close()

async def check_mandatory_subs(user_id, context: ContextTypes.DEFAULT_TYPE):
    """Foydalanuvchi majburiy kanallarga a'zo ekanligini tekshirish"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('SELECT chat_id, title, invite_link FROM mandatory_channels')
    channels = c.fetchall()
    conn.close()
    
    not_subscribed = []
    for chat_id, title, link in channels:
        try:
            member = await context.bot.get_chat_member(chat_id=chat_id, user_id=user_id)
            if member.status in [ChatMember.LEFT, ChatMember.BANNED]:
                not_subscribed.append((title, link))
        except BadRequest:
            # Bot kanalga admin emas yoki kanal mavjud emas
            continue
        except Exception as e:
            logger.error(f"Kanal tekshirishda xato: {e}")
            continue
            
    return not_subscribed

def get_groups():
    """Barcha guruhlarni oling"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('SELECT id, name, chat_id, price FROM target_groups ORDER BY id')
    groups = c.fetchall()
    conn.close()
    return groups

def add_target_group(name, chat_id, price):
    """Yangi reklama guruhini qo'shing"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('INSERT INTO target_groups (name, chat_id, price) VALUES (?, ?, ?)',
              (name, chat_id, price))
    conn.commit()
    conn.close()

def add_mandatory_channel(chat_id, title, invite_link):
    """Majburiy kanal qo'shish"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('INSERT INTO mandatory_channels (chat_id, title, invite_link) VALUES (?, ?, ?)',
              (chat_id, title, invite_link))
    conn.commit()
    conn.close()

def remove_item_db(table, item_id):
    """Ma'lumotni o'chirish"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute(f'DELETE FROM {table} WHERE id = ?', (item_id,))
    conn.commit()
    conn.close()

def save_ad(target_chat_id, from_chat_id, message_id, duration_hours):
    """Reklamani saqlash"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    end_time = datetime.now() + timedelta(hours=duration_hours)
    c.execute('''INSERT INTO active_ads (target_chat_id, from_chat_id, message_id, end_time)
                 VALUES (?, ?, ?, ?)''',
              (target_chat_id, from_chat_id, message_id, end_time))
    conn.commit()
    conn.close()

def get_active_ads():
    """Aktiv reklamalarni oling"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('SELECT id, target_chat_id, from_chat_id, message_id FROM active_ads WHERE end_time > ?', 
              (datetime.now(),))
    ads = c.fetchall()
    conn.close()
    return ads

def get_user_statistics():
    """Foydalanuvchilar statistikasini olish"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # Jami foydalanuvchilar
    c.execute("SELECT COUNT(*) FROM users")
    total = c.fetchone()[0]
    
    # Bugun qo'shilganlar
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    c.execute("SELECT COUNT(*) FROM users WHERE joined_at >= ?", (today_start,))
    today_count = c.fetchone()[0]
    
    conn.close()
    return total, today_count

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Botni ishga tushiring"""
    user = update.effective_user
    chat_id = update.effective_chat.id
    
    # Referalni tekshirish
    referrer_id = None
    if context.args and context.args[0].isdigit():
        try:
            ref_id = int(context.args[0])
            if ref_id != user.id:
                referrer_id = ref_id
        except ValueError:
            pass
            
    add_user(user.id, user.username, user.first_name, referrer_id)
    
    # Majburiy obunani tekshirish
    not_subscribed = await check_mandatory_subs(user.id, context)
    if not_subscribed:
        keyboard = []
        for title, link in not_subscribed:
            keyboard.append([InlineKeyboardButton(f"➕ {title} ga a'zo bo'lish", url=link)])
        keyboard.append([InlineKeyboardButton("✅ Tekshirish", callback_data='check_subs')])
        
        text = f"👋 Assalomu alaykum, {user.first_name}!\n\nBotdan foydalanish uchun quyidagi kanallarga a'zo bo'ling:"
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        if update.message:
            await update.message.reply_text(text, reply_markup=reply_markup)
        else:
            await context.bot.send_message(chat_id=chat_id, text=text, reply_markup=reply_markup)
        return

    welcome_text = f"""
👋 Assalamu alaikum {user.first_name}!

Bot taqdimoti va reklama tarqatish tizimiga xush kelibsiz!

🎯 Ushbu bot orqali siz o'z reklamangizni turli guruhlarga avtomatik tarzda tarqatishingiz mumkin.
"""
    
    keyboard = [
        [InlineKeyboardButton("📢 Reklama Tarqatish", callback_data='start_ad_flow')],
        [InlineKeyboardButton("� Kabinet", callback_data='profile')],
    ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    if update.message:
        await update.message.reply_text(welcome_text, reply_markup=reply_markup)
    else:
        await context.bot.send_message(chat_id=chat_id, text=welcome_text, reply_markup=reply_markup)

async def check_subs_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Obunani qayta tekshirish tugmasi"""
    query = update.callback_query
    await query.answer()
    
    not_subscribed = await check_mandatory_subs(query.from_user.id, context)
    if not_subscribed:
        await query.edit_message_text(
            "❌ Siz hali hamma kanallarga a'zo bo'lmadingiz. Iltimos, a'zo bo'lib qayta tekshiring.",
            reply_markup=query.message.reply_markup
        )
    else:
        # Obuna muvaffaqiyatli, referal uchun to'lov qilish
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        
        # Foydalanuvchi ma'lumotlarini olish
        c.execute("SELECT referrer_id, referral_status FROM users WHERE user_id = ?", (query.from_user.id,))
        row = c.fetchone()
        
        if row and row[0] and row[1] == 'pending':
            referrer_id = row[0]
            # Referrerga pul o'tkazish (200 so'm)
            c.execute("UPDATE users SET balance = balance + 200 WHERE user_id = ?", (referrer_id,))
            # Statusni to'langan deb belgilash
            c.execute("UPDATE users SET referral_status = 'paid' WHERE user_id = ?", (query.from_user.id,))
            conn.commit()
            
            # Referrerga xabar berish
            try:
                await context.bot.send_message(
                    chat_id=referrer_id, 
                    text="👏 Tabriklaymiz! Sizning havolangiz orqali do'stingiz ro'yxatdan o'tdi.\n💰 Hisobingizga 200 so'm qo'shildi."
                )
            except Exception:
                pass # Agar bot bloklangan bo'lsa
        
        conn.close()
        
        await query.delete_message()
        await start_command(update, context)

async def profile_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Foydalanuvchi kabineti"""
    query = update.callback_query
    await query.answer()
    user = query.from_user
    
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT balance FROM users WHERE user_id = ?", (user.id,))
    res = c.fetchone()
    balance = res[0] if res else 0
    conn.close()
    
    bot = await context.bot.get_me()
    ref_link = f"https://t.me/{bot.username}?start={user.id}"
    
    text = f"📱 <b>Kabinet</b>\n\n👤 ID: <code>{user.id}</code>\n💰 Balans: {balance} so'm\n\n🔗 <b>Sizning taklif havolangiz:</b>\n<code>{ref_link}</code>\n\nDo'stingizni taklif qiling va 200 so'm ega bo'ling!"
    
    keyboard = [
        [InlineKeyboardButton("💸 Hisobni to'ldirish", callback_data='topup_menu')],
        [InlineKeyboardButton("🔙 Ortga", callback_data='main_menu')]
    ]
    await query.edit_message_text(text, parse_mode='HTML', reply_markup=InlineKeyboardMarkup(keyboard))

async def topup_menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Hisobni to'ldirish menyusi"""
    query = update.callback_query
    await query.answer()
    
    keyboard = [
        [InlineKeyboardButton("10 000 so'm", callback_data='pay_10000')],
        [InlineKeyboardButton("20 000 so'm", callback_data='pay_20000')],
        [InlineKeyboardButton("50 000 so'm", callback_data='pay_50000')],
        [InlineKeyboardButton("100 000 so'm", callback_data='pay_100000')],
        [InlineKeyboardButton("🔙 Ortga", callback_data='profile')]
    ]
    await query.edit_message_text("💰 Hisobni to'ldirish summasini tanlang:", reply_markup=InlineKeyboardMarkup(keyboard))

async def send_invoice_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """To'lov chekini yuborish"""
    query = update.callback_query
    await query.answer()
    
    try:
        amount = int(query.data.split('_')[1])
    except (IndexError, ValueError):
        return

    chat_id = query.message.chat_id
    title = "Balansni to'ldirish"
    description = f"Bot hisobini {amount} so'mga to'ldirish"
    payload = f"topup_{query.from_user.id}_{amount}"
    currency = "UZS"
    prices = [LabeledPrice("Balans", amount * 100)] # Tiyinlarda (1 so'm = 100 tiyin)

    await context.bot.send_invoice(
        chat_id, title, description, payload, PAYMENT_PROVIDER_TOKEN, currency, prices
    )

async def precheckout_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """To'lovni tasdiqlash"""
    query = update.pre_checkout_query
    if query.invoice_payload.startswith('topup_'):
        await query.answer(ok=True)
    else:
        await query.answer(ok=False, error_message="Xatolik yuz berdi")

async def successful_payment_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muvaffaqiyatli to'lovdan so'ng balansni yangilash"""
    payment = update.message.successful_payment
    payload = payment.invoice_payload
    
    if payload.startswith('topup_'):
        amount = payment.total_amount / 100 # Tiyindan so'mga o'tkazish
        user_id = update.effective_user.id
        
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, user_id))
        conn.commit()
        conn.close()
        
        await update.message.reply_text(f"✅ To'lov qabul qilindi! Hisobingizga {int(amount)} so'm qo'shildi.")

async def main_menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.delete_message()
    await start_command(update, context)

async def admin_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin paneliga kirish"""
    user = update.effective_user
    
    if user.id not in ADMIN_IDS:
        return # Jim turamiz
    
    admin_text = "⚙️ Admin Paneli\n\nQuyidagi amallardan birini tanlang:"
    keyboard = [
        [InlineKeyboardButton("➕ Guruh Qo'shish", callback_data='admin_add_group')],
        [InlineKeyboardButton("➖ Guruh O'chirish", callback_data='admin_rm_group')],
        [InlineKeyboardButton("➕ Majburiy Kanal Qo'shish", callback_data='admin_add_channel')],
        [InlineKeyboardButton("➖ Majburiy Kanal O'chirish", callback_data='admin_rm_channel')],
        [InlineKeyboardButton("💰 ID orqali pul o'tkazish", callback_data='admin_send_money')],
        [InlineKeyboardButton("📊 Statistika", callback_data='admin_stats')],
        [InlineKeyboardButton("❌ Bekor qilish", callback_data='cancel_admin')]
    ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(admin_text, reply_markup=reply_markup)
    return ADMIN_CHOICE

async def admin_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    choice = query.data
    
    if choice == 'admin_add_group':
        await query.edit_message_text("📝 Guruh nomini kiriting:")
        return ADD_GROUP_NAME
    elif choice == 'admin_add_channel':
        await query.edit_message_text("🆔 Kanal ID sini kiriting (masalan -100123456789):")
        return ADD_CHANNEL_ID
    elif choice == 'admin_rm_group':
        groups = get_groups()
        text = "O'chirish uchun guruh ID sini yozing:\n\n"
        for gid, name, _, _ in groups:
            text += f"ID: {gid} | {name}\n"
        await query.edit_message_text(text)
        context.user_data['rm_table'] = 'target_groups'
        return REMOVE_ITEM
    elif choice == 'admin_rm_channel':
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute('SELECT id, title FROM mandatory_channels')
        channels = c.fetchall()
        conn.close()
        text = "O'chirish uchun kanal ID sini yozing:\n\n"
        for cid, title in channels:
            text += f"ID: {cid} | {title}\n"
        await query.edit_message_text(text)
        context.user_data['rm_table'] = 'mandatory_channels'
        return REMOVE_ITEM
    elif choice == 'admin_send_money':
        await query.edit_message_text("💰 Pul o'tkaziladigan foydalanuvchi ID sini kiriting:")
        return SEND_MONEY_USER_ID
    elif choice == 'admin_stats':
        total, today = get_user_statistics()
        text = (
            f"📊 <b>Bot Statistikasi</b>\n\n"
            f"👥 Jami foydalanuvchilar: {total} ta\n"
            f"📅 Bugun qo'shilganlar: {today} ta"
        )
        keyboard = [[InlineKeyboardButton("🔙 Ortga", callback_data='back_to_admin')]]
        await query.edit_message_text(text, parse_mode='HTML', reply_markup=InlineKeyboardMarkup(keyboard))
        return ADMIN_CHOICE
    elif choice == 'back_to_admin':
        admin_text = "⚙️ Admin Paneli\n\nQuyidagi amallardan birini tanlang:"
        keyboard = [
            [InlineKeyboardButton("➕ Guruh Qo'shish", callback_data='admin_add_group')],
            [InlineKeyboardButton("➖ Guruh O'chirish", callback_data='admin_rm_group')],
            [InlineKeyboardButton("➕ Majburiy Kanal Qo'shish", callback_data='admin_add_channel')],
            [InlineKeyboardButton("➖ Majburiy Kanal O'chirish", callback_data='admin_rm_channel')],
            [InlineKeyboardButton("💰 ID orqali pul o'tkazish", callback_data='admin_send_money')],
            [InlineKeyboardButton("📊 Statistika", callback_data='admin_stats')],
            [InlineKeyboardButton("❌ Bekor qilish", callback_data='cancel_admin')]
        ]
        await query.edit_message_text(admin_text, reply_markup=InlineKeyboardMarkup(keyboard))
        return ADMIN_CHOICE
    elif choice == 'cancel_admin':
        await query.edit_message_text("Admin paneli yopildi.")
        return ConversationHandler.END

# Admin handlers
async def get_group_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['new_group_name'] = update.message.text
    await update.message.reply_text("🆔 Guruhning Chat ID sini kiriting (bot guruhda admin bo'lishi kerak):")
    return ADD_GROUP_ID

async def get_group_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        chat_id = int(update.message.text)
        context.user_data['new_group_id'] = chat_id
        await update.message.reply_text("💰 1 soatlik reklama narxini kiriting:")
        return ADD_GROUP_PRICE
    except ValueError:
        await update.message.reply_text("❌ Iltimos raqam kiriting!")
        return ADD_GROUP_ID

async def get_group_price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        price = float(update.message.text)
        add_target_group(context.user_data['new_group_name'], 
                        context.user_data['new_group_id'], price)
        await update.message.reply_text("✅ Guruh muvaffaqiyatli qo'shildi!")
        return ConversationHandler.END
    except ValueError:
        await update.message.reply_text("❌ Iltimos narxni raqamda kiriting!")
        return ADD_GROUP_PRICE

async def get_channel_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        chat_id = int(update.message.text)
        context.user_data['new_channel_id'] = chat_id
        await update.message.reply_text("🔗 Kanalga kirish havolasini (Invite Link) kiriting:")
        return ADD_CHANNEL_LINK
    except ValueError:
        await update.message.reply_text("❌ Iltimos ID ni raqamda kiriting!")
        return ADD_CHANNEL_ID

async def get_channel_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['new_channel_link'] = update.message.text
    await update.message.reply_text("📝 Kanal nomini kiriting:")
    return ADD_CHANNEL_TITLE

async def get_channel_title(update: Update, context: ContextTypes.DEFAULT_TYPE):
    title = update.message.text
    add_mandatory_channel(context.user_data['new_channel_id'], title, 
                         context.user_data['new_channel_link'])
    await update.message.reply_text("✅ Majburiy kanal qo'shildi!")
    return ConversationHandler.END

async def remove_item(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        item_id = int(update.message.text)
        table = context.user_data.get('rm_table')
        if table:
            remove_item_db(table, item_id)
            await update.message.reply_text("✅ Muvaffaqiyatli o'chirildi!")
        return ConversationHandler.END
    except ValueError:
        await update.message.reply_text("❌ ID raqam bo'lishi kerak!")
        return REMOVE_ITEM

async def get_user_id_for_money(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin tomonidan kiritilgan ID ni qabul qilish"""
    try:
        user_id = int(update.message.text)
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("SELECT user_id FROM users WHERE user_id = ?", (user_id,))
        if c.fetchone() is None:
            await update.message.reply_text("❌ Bu ID ga ega foydalanuvchi topilmadi. Qaytadan kiriting.")
            conn.close()
            return SEND_MONEY_USER_ID
        conn.close()
        
        context.user_data['money_recipient_id'] = user_id
        await update.message.reply_text("💸 Qancha pul o'tkazmoqchisiz? (so'mda)")
        return SEND_MONEY_AMOUNT
    except ValueError:
        await update.message.reply_text("❌ Iltimos, ID ni raqamda kiriting.")
        return SEND_MONEY_USER_ID

async def get_amount_and_send_money(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Summani qabul qilib, pulni o'tkazish"""
    try:
        amount = float(update.message.text)
        if amount <= 0:
            await update.message.reply_text("❌ Iltimos, 0 dan katta summa kiriting.")
            return SEND_MONEY_AMOUNT

        user_id = context.user_data.get('money_recipient_id')
        
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, user_id))
        conn.commit()
        conn.close()
        
        await update.message.reply_text(f"✅ {user_id} ID li foydalanuvchi hisobiga {amount} so'm muvaffaqiyatli o'tkazildi.")
        
        try:
            await context.bot.send_message(
                chat_id=user_id,
                text=f"🎉 Tabriklaymiz! Sizning hisobingiz admin tomonidan {amount} so'mga to'ldirildi."
            )
        except TelegramError as e:
            await update.message.reply_text(f"⚠️ Foydalanuvchiga xabar yuborib bo'lmadi (ehtimol bot bloklangan). Xato: {e}")
            
        context.user_data.pop('money_recipient_id', None)
        return ConversationHandler.END
    except ValueError:
        await update.message.reply_text("❌ Iltimos, summani raqamda kiriting.")
        return SEND_MONEY_AMOUNT

# User Ad Flow
async def start_ad_flow(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    groups = get_groups()
    if not groups:
        await query.edit_message_text("❌ Guruhlar mavjud emas!")
        return ConversationHandler.END
    
    text = "📊 Reklama uchun guruhni tanlang (raqamini yozing):\n\n"
    valid_ids = []
    
    for idx, (gid, name, chat_id, price) in enumerate(groups, 1):
        try:
            count = await context.bot.get_chat_member_count(chat_id)
        except:
            count = "Noma'lum"
            
        text += f"{idx}. {name}\n"
        text += f"   👥 Obunachilar: {count}\n"
        text += f"   💰 1 soat narxi: {price}\n\n"
        valid_ids.append(str(idx))
    
    context.user_data['group_map'] = {str(i): g for i, g in enumerate(groups, 1)}
    await query.edit_message_text(text)
    return USER_SELECT_GROUP

async def user_select_group(update: Update, context: ContextTypes.DEFAULT_TYPE):
    selection = update.message.text
    group_map = context.user_data.get('group_map', {})
    
    if selection not in group_map:
        await update.message.reply_text("❌ Noto'g'ri raqam! Qayta urinib ko'ring.")
        return USER_SELECT_GROUP
        
    selected_group = group_map[selection]
    # selected_group = (id, name, chat_id, price)
    context.user_data['target_chat_id'] = selected_group[2]
    context.user_data['price_per_hour'] = selected_group[3]
    
    await update.message.reply_text(
        "✅ Guruh tanlandi.\n"
        "Endi reklama xabarini yuboring (Matn, Rasm, Video, Fayl...):"
    )
    return USER_SEND_AD

async def user_receive_ad(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Xabarni saqlab olamiz (message_id va chat_id)
    context.user_data['ad_message_id'] = update.message.message_id
    context.user_data['ad_from_chat_id'] = update.message.chat_id
    
    await update.message.reply_text("⏰ Reklama necha soat davom etsin? (faqat raqam, masalan: 24)")
    return USER_SET_DURATION

async def user_set_duration(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        duration = int(update.message.text)
        if duration <= 0:
            await update.message.reply_text("❌ Iltimos, 0 dan katta son kiriting!")
            return USER_SET_DURATION
            
        # Balansni tekshirish va yechish
        user_id = update.effective_user.id
        price_per_hour = context.user_data.get('price_per_hour', 0)
        total_cost = price_per_hour * duration
        
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("SELECT balance FROM users WHERE user_id = ?", (user_id,))
        result = c.fetchone()
        balance = result[0] if result else 0
        
        if balance < total_cost:
            conn.close()
            await update.message.reply_text(
                f"❌ Hisobingizda mablag' yetarli emas!\n\n"
                f"💰 Sizning balansingiz: {balance} so'm\n"
                f"💸 Kerakli summa: {total_cost} so'm ({duration} soat uchun)\n\n"
                f"Iltimos, hisobingizni to'ldiring."
            )
            return ConversationHandler.END
            
        c.execute("UPDATE users SET balance = balance - ? WHERE user_id = ?", (total_cost, user_id))
        conn.commit()
        conn.close()
        
        target_chat_id = context.user_data['target_chat_id']
        msg_id = context.user_data['ad_message_id']
        from_chat = context.user_data['ad_from_chat_id']
        
        save_ad(target_chat_id, from_chat, msg_id, duration)
        
        await update.message.reply_text(
            f"✅ Reklama qabul qilindi!\n"
            f"💰 Hisobingizdan {total_cost} so'm yechildi.\n"
            f"Tanlangan guruhga {duration} soat davomida har daqiqada yuboriladi."
        )
        return ConversationHandler.END
    except ValueError:
        await update.message.reply_text("❌ Iltimos soatni raqamda kiriting!")
        return USER_SET_DURATION

async def distribute_ads(context: ContextTypes.DEFAULT_TYPE):
    """Reklamalarni tarqating"""
    try:
        ads = get_active_ads()
        for ad_id, target_chat_id, from_chat_id, message_id in ads:
            try:
                await context.bot.copy_message(
                    chat_id=target_chat_id,
                    from_chat_id=from_chat_id,
                    message_id=message_id
                )
            except TelegramError as e:
                logger.error(f"Reklama yuborishda xato (Ad ID: {ad_id}): {e}")
    except Exception as e:
        logger.error(f"Global reklama xatosi: {e}")

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Amal bekor qilindi.")
    return ConversationHandler.END

def main():
    """Bot-ni ishga tushiring"""
    init_db()
    
    # Application yarating
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Admin Conversation
    admin_conv = ConversationHandler(
        entry_points=[CommandHandler("admin", admin_command)],
        states={
            ADMIN_CHOICE: [CallbackQueryHandler(admin_choice)],
            ADD_GROUP_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_group_name)],
            ADD_GROUP_ID: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_group_id)],
            ADD_GROUP_PRICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_group_price)],
            ADD_CHANNEL_ID: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_channel_id)],
            ADD_CHANNEL_LINK: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_channel_link)],
            ADD_CHANNEL_TITLE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_channel_title)],
            REMOVE_ITEM: [MessageHandler(filters.TEXT & ~filters.COMMAND, remove_item)],
            SEND_MONEY_USER_ID: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_user_id_for_money)],
            SEND_MONEY_AMOUNT: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_amount_and_send_money)],
        },
        fallbacks=[CallbackQueryHandler(admin_choice, pattern='^cancel_admin$')]
    )
    
    # User Ad Conversation
    ad_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(start_ad_flow, pattern='^start_ad_flow$')],
        states={
            USER_SELECT_GROUP: [MessageHandler(filters.TEXT & ~filters.COMMAND, user_select_group)],
            USER_SEND_AD: [MessageHandler(filters.ALL & ~filters.COMMAND, user_receive_ad)],
            USER_SET_DURATION: [MessageHandler(filters.TEXT & ~filters.COMMAND, user_set_duration)]
        },
        fallbacks=[CommandHandler("cancel", cancel)]
    )

    # Handlers
    application.add_handler(admin_conv)
    application.add_handler(ad_conv)
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CallbackQueryHandler(check_subs_callback, pattern='^check_subs$'))
    application.add_handler(CallbackQueryHandler(profile_callback, pattern='^profile$'))
    application.add_handler(CallbackQueryHandler(topup_menu_callback, pattern='^topup_menu$'))
    application.add_handler(CallbackQueryHandler(send_invoice_handler, pattern='^pay_'))
    application.add_handler(CallbackQueryHandler(main_menu_callback, pattern='^main_menu$'))
    
    # To'lov handlerlari
    application.add_handler(PreCheckoutQueryHandler(precheckout_callback))
    application.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, successful_payment_callback))

    # Fon ishni qo'shing
    application.job_queue.run_repeating(
        distribute_ads,
        interval=60, # 1 minutda 1 marta
        first=1
    )
    
    logger.info("Bot ishga tushdi!")
    application.run_polling()

if __name__ == '__main__':
    main()
