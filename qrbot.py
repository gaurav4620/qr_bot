import os
import qrcode
import time
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler

# --- CONFIGURATION (Apni details yahan dalein) ---
BOT_TOKEN = "8778633556:AAGcjBoUXwGBC1won0lz0mcJSVxmBMp8lAQ"            # BotFather se mila token
ADMIN_ID = 554649415                         # Aapka numeric Telegram ID

# Multi-Channel Force Join List (Jitne chahein add karein)
FORCE_JOIN_CHATS = [
    {"username": "@offerfactorynew", "link": "https://t.me/offerfactorynew", "name": "📢 Channel 1"},
    {"username": "@AllcontentNew", "link": "https://t.me/AllcontentNew", "name": "📢 Channel 2"}
]
# ------------------------------------------------

# Anti-Spam Memory (Temporary dict to track last message timestamps)
USER_LAST_MESSAGE_TIME = {}

# Check Force Join Function
async def is_user_joined(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user_id = update.effective_user.id
    if user_id == ADMIN_ID:  # Admin ke liye check bypass
        return True
    for chat in FORCE_JOIN_CHATS:
        try:
            member = await context.bot.get_chat_member(chat_id=chat["username"], user_id=user_id)
            if member.status not in ['member', 'administrator', 'creator']:
                return False
        except Exception:
            return False
    return True

# Start Command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    
    if not await is_user_joined(update, context):
        keyboard = [[InlineKeyboardButton(chat["name"], url=chat["link"])] for chat in FORCE_JOIN_CHATS]
        keyboard.append([InlineKeyboardButton("✅ Maine Sabhi Join Kar Liye", callback_data="check_join")])
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(
            f"Hi {user.first_name}!\n\nBot ko use karne ke liye aapko hamare niche diye gaye sabhi channels ko join karna hoga.",
            reply_markup=reply_markup
        )
        return

    await update.message.reply_text(
        f"Hello {user.first_name}!\n\nMujhe koi bhi text ya link bhejiye, main uska saaf aur edge-to-edge cut-to-cut QR Code bana dunga."
    )

# QR Code Generator & Anti-Spam Function
# QR Code Generator & Anti-Spam Function (Error Fixed)
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # CRITICAL FIX: Agar effective_user None hai toh request ko yahi drop kar do
    if not update.effective_user:
        return

    user_id = update.effective_user.id
    user_text = update.message.text if update.message else None
    current_time = time.time()

    # Agar message me text nahi hai ya commands hain toh skip karein
    if not user_text or user_text.startswith('/'):
        return  

    # ⏱️ ANTI-SPAM FEATURE (5 Seconds Cooldown)
    if user_id in USER_LAST_MESSAGE_TIME:
        time_difference = current_time - USER_LAST_MESSAGE_TIME[user_id]
        if time_difference < 5 and user_id != ADMIN_ID:
            if update.message:
                await update.message.reply_text("⚠️ **Spam Alert!** Kripya agla QR code banane se pehle 5 second ka intezar karein.")
            return

    # Update last message timestamp
    USER_LAST_MESSAGE_TIME[user_id] = current_time

    if not await is_user_joined(update, context):
        if update.message:
            await update.message.reply_text("Pehle upar diye gaye sabhi channels ko join karein!")
        return

    status_msg = None
    if update.message:
        status_msg = await update.message.reply_text("⏳ QR Code generate ho raha hai...")

    try:
        # High Quality Cut-to-Cut QR Configuration (border=0)
        qr = qrcode.QRCode(
            version=None,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=15,
            border=0,
        )
        qr.add_data(user_text)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")
        photo_path = f"qr_{user_id}.png"
        img.save(photo_path)

        if update.message:
            with open(photo_path, 'rb') as photo:
                await update.message.reply_photo(
                    photo=photo, 
                    caption="✅ Aapka Perfect Cut QR Code taiyar hai!\n\nJoin: @offerfactorynew \n\nJoin: @SheinFrsh_bot"
                )
        
        if os.path.exists(photo_path):
            os.remove(photo_path)
        if status_msg:
            await status_msg.delete()

    except Exception as e:
        if status_msg:
            await status_msg.edit_text("❌ QR Code banane me koi dikkat aayi.")
        print(f"QR Error: {e}")

# Callback Query Handler
async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "check_join":
        if await is_user_joined(update, context):
            await query.message.edit_text("✅ Verification safal! Ab aap mujhe koi bhi text ya link bhej sakte hain.")
        else:
            await query.answer("❌ Aapne abhi tak sabhi channels join nahi kiye hain!", show_alert=True)

# Main Function
def main():
    app = Application.builder().token(BOT_TOKEN).build()

    # Handlers Registration
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_handler(CallbackQueryHandler(button_callback))

    print("🚀 QR Bot Railway ready and running...")
    app.run_polling()

if __name__ == "__main__":
    main()
