import os
import re
import time
import threading
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

BOT_TOKEN = os.environ["BOT_TOKEN"]
ADMIN_ID = int(os.environ["ADMIN_ID"])

MAX_RUNTIME = 5 * 3600 + 20 * 60  # ۵ ساعت و ۲۰ دقیقه

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")

def main_menu():
    markup = InlineKeyboardMarkup(row_width=2)
    btn_support = InlineKeyboardButton("📩 ارتباط با پشتیبانی", callback_data="support")
    btn_help = InlineKeyboardButton("📖 راهنما", callback_data="help")
    markup.add(btn_support, btn_help)
    return markup

def support_menu():
    markup = InlineKeyboardMarkup()
    btn_support = InlineKeyboardButton("📩 ارتباط با پشتیبانی", callback_data="support")
    btn_back = InlineKeyboardButton("🔙 بازگشت", callback_data="back")
    markup.add(btn_support)
    markup.add(btn_back)
    return markup

@bot.message_handler(commands=["start"])
def send_welcome(message):
    if message.chat.id == ADMIN_ID:
        bot.reply_to(
            message,
            "👋 سلام ادمین!\nاین ربات پشتیبانی است. پیام‌های کاربران برای شما فوروارد می‌شود؛ کافی است روی همان پیام <b>Reply</b> بزنید و پاسخ دهید تا برای کاربر ارسال شود."
        )
        return

    text = (
        "سلام! 👋 به <b>پشتیبانی</b> خوش اومدی.\n"
        "ما اینجاییم تا در سریع‌ترین زمان بهت کمک کنیم. 🚀\n\n"
        "برای شروع، روی دکمهٔ زیر بزن: 👇"
    )
    bot.send_message(message.chat.id, text, reply_markup=main_menu())

@bot.callback_query_handler(func=lambda call: True)
def handle_callbacks(call):
    bot.answer_callback_query(call.id)

    if call.data == "help":
        text = (
            "📌 <b>راهنمای استفاده از پشتیبانی:</b>\n\n"
            "۱. روی دکمهٔ «📩 ارتباط با پشتیبانی» بزن.\n"
            "۲. درخواست یا مشکلت رو کامل و واضح بنویس (می‌تونی عکس یا فایل هم بفرستی).\n"
            "۳. پیامت مستقیماً برای ادمین‌های ما ارسال می‌شه و در اسرع وقت راهنماییت می‌کنن. ⏳\n\n"
            "💡 <i>نکته:</i> لطفاً تا رسیدن پاسخ، صبور باش و از ارسال پیام‌های تکراری خودداری کن."
        )
        try:
            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text=text,
                reply_markup=support_menu(),
                disable_web_page_preview=True
            )
        except Exception:
            bot.send_message(call.message.chat.id, text, reply_markup=support_menu())

    elif call.data == "support":
        text = "✍️ لطفاً درخواست یا مشکلت رو بنویس؛ می‌تونی عکس یا فایل هم بفرستی. منتظر پیامت هستیم!"
        try:
            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text=text
            )
        except Exception:
            bot.send_message(call.message.chat.id, text)

    elif call.data == "back":
        text = (
            "سلام! 👋 به <b>پشتیبانی</b> خوش اومدی.\n"
            "ما اینجاییم تا در سریع‌ترین زمان بهت کمک کنیم. 🚀\n\n"
            "برای شروع، روی دکمهٔ زیر بزن: 👇"
        )
        try:
            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text=text,
                reply_markup=main_menu()
            )
        except Exception:
            bot.send_message(call.message.chat.id, text, reply_markup=main_menu())

@bot.message_handler(
    func=lambda message: message.chat.id == ADMIN_ID and message.reply_to_message is not None,
    content_types=["text", "photo", "video", "document", "voice", "audio", "sticker"]
)
def admin_reply(message):
    replied = message.reply_to_message
    content = replied.text or replied.caption or ""
    match = re.search(r"ID:\s*(\d+)", content)

    if not match:
        bot.reply_to(message, "❌ آیدی کاربر در پیام قبلی پیدا نشد. لطفاً روی پیام فورواردشده از طرف ربات Reply بزنید.")
        return

    target_id = int(match.group(1))
    try:
        bot.copy_message(
            chat_id=target_id,
            from_chat_id=message.chat.id,
            message_id=message.message_id
        )
        bot.reply_to(message, f"✅ پاسخ شما برای کاربر ({target_id}) ارسال شد.")
    except Exception as e:
        bot.reply_to(message, f"❌ خطا در ارسال پاسخ: {e}")

@bot.message_handler(content_types=["text", "photo", "video", "document", "voice", "audio", "sticker"])
def handle_user_message(message):
    if message.chat.id == ADMIN_ID:
        return

    user = message.from_user
    name = (user.first_name or "") + (" " + user.last_name if user.last_name else "")
    username = f"@{user.username}" if user.username else "بدون یوزرنیم"
    header = f"📩 پیام جدید از {name} ({username}) | ID: {message.chat.id}"

    try:
        if message.text:
            bot.send_message(ADMIN_ID, f"{header}\n\n{message.text}")
        else:
            caption = f"{header}\n\n{message.caption}" if message.caption else header
            bot.copy_message(
                chat_id=ADMIN_ID,
                from_chat_id=message.chat.id,
                message_id=message.message_id
            )
            bot.send_message(ADMIN_ID, header + ("\n\n" + message.caption if message.caption else ""))

        bot.reply_to(message, "✅ پیامت با موفقیت دریافت شد. ادمین‌های ما به‌زودی پاسخ می‌دهند.")
    except Exception as e:
        print("Error forwarding to admin:", e)

def stop_later():
    time.sleep(MAX_RUNTIME)
    print("Time limit reached, stopping bot...")
    bot.stop_polling()

if __name__ == "__main__":
    bot.remove_webhook()
    threading.Thread(target=stop_later, daemon=True).start()
    print("Support bot started!")

    while True:
        try:
            bot.infinity_polling(timeout=10, long_polling_timeout=5, skip_pending=False)
            break
        except Exception as e:
            print("Polling error:", e)
            time.sleep(10)
