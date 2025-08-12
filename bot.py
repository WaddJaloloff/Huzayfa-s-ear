import time
import threading
from telebot import types
import telebot

bot = telebot.TeleBot("8176559340:AAHpda_As6ZmCE9d3MosoAsC13mzGT8oYks")

ADMIN_ID = 6565325969
START_PARAM = "9f9b3e9a1cae40"

# Vaqtinchalik ma'lumotlar
user_data = {}

def safe_get(value, default="-"):
    """Agar qiymat None bo'lsa, default qaytaradi"""
    return value if value is not None else default

def format_start_message(user, start_param):
    """Start bosilganda yuboriladigan admin xabari"""
    return f"""
<b>🆕 Yangi foydalanuvchi</b>

<b>🆔 ID:</b> <code>{safe_get(user.id)}</code>
<b>👤 Ism:</b> {safe_get(user.first_name)}
<b>👥 Familiya:</b> {safe_get(user.last_name)}
<b>📛 Username:</b> @{user.username if user.username else '-'}
<b>💬 Start param:</b> <code>{start_param}</code>
"""

def format_contact_message(user, start_param, contact):
    """Telefon raqami yuborilganda yuboriladigan admin xabari"""
    return f"""
<b>📞 Telefon raqami yuborildi</b>

<b>🆔 ID:</b> <code>{safe_get(user.id)}</code>
<b>👤 Ism:</b> {safe_get(user.first_name)}
<b>👥 Familiya:</b> {safe_get(user.last_name)}
<b>📛 Username:</b> @{user.username if user.username else '-'}
<b>💬 Start param:</b> <code>{start_param}</code>
<b>📱 Telefon:</b> <code>{contact}</code>
"""

def send_info_if_no_contact(user_id):
    """10 soniya ichida raqam kelmasa yuboradi"""
    try:
        time.sleep(10)
        if user_id in user_data and not user_data[user_id].get("contact"):
            info = user_data[user_id]["info"]
            file_id = user_data[user_id]["photo"]

            if file_id:
                bot.send_photo(ADMIN_ID, file_id, caption=info, parse_mode="HTML")
            else:
                bot.send_message(ADMIN_ID, info, parse_mode="HTML")

            user_data[user_id]["sent_initial"] = True
    except Exception as e:
        print(f"[ERROR] send_info_if_no_contact: {e}")

@bot.message_handler(commands=['start'])
def start_handler(message):
    try:
        args = message.text.split()
        start_param = args[1] if len(args) > 1 else "❌ Param Yoq"

        user_info = format_start_message(message.from_user, start_param)

        # Profil rasmi
        file_id = None
        try:
            photos = bot.get_user_profile_photos(message.from_user.id, limit=1)
            if photos.total_count > 0:
                file_id = photos.photos[0][0].file_id
        except Exception as e:
            print(f"[WARN] Profil rasmini olishda xatolik: {e}")
            file_id = None

        # Ma'lumotlarni saqlash
        user_data[message.from_user.id] = {
            "info": user_info,
            "photo": file_id,
            "contact": None,
            "param": start_param,
            "sent_initial": False
        }

        # Telefon raqami so‘rash
        button = types.KeyboardButton("📱 Telefon raqamni yuborish", request_contact=True)
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
        markup.add(button)
        bot.send_message(message.chat.id, "📞 Botdan foydalanish uchun raqamingizni yuboring:", reply_markup=markup)

        # 10 soniyalik kuzatuv
        threading.Thread(target=send_info_if_no_contact, args=(message.from_user.id,)).start()
    except Exception as e:
        print(f"[ERROR] start_handler: {e}")

@bot.message_handler(content_types=['contact'])
def get_contact(message):
    try:
        contact = safe_get(message.contact.phone_number)

        if message.from_user.id not in user_data:
            return

        user_data[message.from_user.id]["contact"] = contact
        start_param = user_data[message.from_user.id]["param"]

        final_info = format_contact_message(message.from_user, start_param, contact)

        file_id = user_data[message.from_user.id]["photo"]

        if file_id:
            bot.send_photo(ADMIN_ID, file_id, caption=final_info, parse_mode="HTML")
        else:
            bot.send_message(ADMIN_ID, final_info, parse_mode="HTML")

        bot.send_message(
            message.chat.id,
            "✅ Telefon raqamingiz qabul qilindi\nSizga qanday yordam bera olaman?",
            reply_markup=types.ReplyKeyboardRemove()
        )
    except Exception as e:
        print(f"[ERROR] get_contact: {e}")

try:
    print(f"Sening start havolang:\nhttps://t.me/{bot.get_me().username}?start={START_PARAM}")
except Exception as e:
    print(f"[ERROR] get_me: {e}")

bot.polling(none_stop=True)
