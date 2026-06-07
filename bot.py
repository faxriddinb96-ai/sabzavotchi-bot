import logging
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, ConversationHandler

BOT_TOKEN = "8687459331:AAFrUqytKphv7eT6P7bDe70CW21tv4whMqU"
ADMIN_ID = 7461041638

PRODUCTS = {
    "🥕 Sabzi / Морковь": "1 kg: 8,000 so'm",
    "🍅 Pomidor / Помидор": "1 kg: 12,000 so'm",
    "🥔 Kartoshka / Картошка": "1 kg: 6,000 so'm",
    "🧅 Piyoz / Лук": "1 kg: 5,000 so'm",
    "🌿 Boshqa / Другое": "Boshqa",
}

LANG, PRODUCT, QUANTITY, NAME, PHONE, ADDRESS, CONFIRM = range(7)
logging.basicConfig(level=logging.INFO)
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [["🇺🇿 O'zbekcha", "🇷🇺 Русский"]]
    await update.message.reply_text(
        "🌿 Xush kelibsiz!\n🌿 Добро пожаловать!\nTilni tanlang / Выберите язык:",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )
    return LANG

async def set_language(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = update.message.text
    context.user_data["lang"] = "uz" if "O'zbekcha" in lang else "ru"
    msg = "🛒 Mahsulotni tanlang:" if context.user_data["lang"] == "uz" else "🛒 Выберите товар:"
    keyboard = [[p] for p in PRODUCTS.keys()]
    keyboard.append(["❌ Bekor qilish / Отмена"])
    await update.message.reply_text(msg, reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True))
    return PRODUCT

async def choose_product(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    if "Bekor" in text or "Отмена" in text:
        return await cancel(update, context)
    context.user_data["product"] = text
    lang = context.user_data.get("lang", "uz")
    msg = "📦 Necha kg/dona?" if lang == "uz" else "📦 Сколько кг/штук?"
    await update.message.reply_text(msg, reply_markup=ReplyKeyboardRemove())
    return QUANTITY
  async def get_quantity(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["quantity"] = update.message.text
    lang = context.user_data.get("lang", "uz")
    msg = "👤 Ismingizni kiriting:" if lang == "uz" else "👤 Введите ваше имя:"
    await update.message.reply_text(msg)
    return NAME

async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["name"] = update.message.text
    lang = context.user_data.get("lang", "uz")
    keyboard = [[KeyboardButton("📱 Raqamni yuborish", request_contact=True)]]
    msg = "📞 Telefon raqamingizni yuboring:" if lang == "uz" else "📞 Отправьте номер телефона:"
    await update.message.reply_text(msg, reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=True))
    return PHONE

async def get_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    phone = update.message.contact.phone_number if update.message.contact else update.message.text
    context.user_data["phone"] = phone
    lang = context.user_data.get("lang", "uz")
    msg = "📍 Yetkazib berish manzilini kiriting:" if lang == "uz" else "📍 Введите адрес доставки:"
    await update.message.reply_text(msg, reply_markup=ReplyKeyboardRemov
  async def get_address(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["address"] = update.message.text
    lang = context.user_data.get("lang", "uz")
    d = context.user_data
    summary = f"📋 *Buyurtma:*\n🛒 {d.get('product')}\n📦 {d.get('quantity')} kg\n👤 {d.get('name')}\n📞 {d.get('phone')}\n📍 {d.get('address')}"
    keyboard = [["✅
  await update.message.reply_text(summary + "\n\nTaskdiqlaysizmi?", parse_mode="Markdown", reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True))
    return CONFIRM

async def confirm_order(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if "Bekor" in update.message.text or "Отмена" in update.message.text:
        return await cancel(update, context)
    d = context.user_data
    u = update.effective_user
    admin_msg = f"🛍 *YANGI BUYURTMA!*\n👤 {d.get('name')}\n📞 {d.get('phone')}\n📍 {d.get('address')}\n🛒 {d.get('product')}\n📦 {d.get('quantity')} kg\n🆔 @{u.username or 'Yoq'}"
    await context.bot.send_message(chat_id=ADMIN_ID, text=admin_msg, parse_mode="Markdown")
    lang = context.user_data.get("lang", "uz")
    msg = "🎉 Buyurtma qabul qilindi! /start" if lang == "uz" else "🎉 Заказ принят! /start"
    await update.message.reply_text(msg, reply_markup=ReplyKeyboardRemove())
    context.user_data.clear()
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❌ Bekor qilindi. /start", reply_markup=ReplyKeyboardRemove())
    context.user_data.clear()
    return ConversationHandler.END

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    conv = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            LANG: [MessageHandler(filters.TEXT & ~filters.COMMAND, set_language)],
            PRODUCT: [MessageHandler(filters.TEXT & ~filters.COMMAND, choose_product)],
            QUANTITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_quantity)],
            NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_name)],
            PHONE: [MessageHandler(filters.TEXT | filters.CONTACT, get_phone)],
            ADDRESS: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_address)],
            CONFIRM: [MessageHandler(filters.TEXT & ~filters.COMMAND, confirm_order)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
    app.add_handler(conv)
    app.run_polling()

if __name__ == "__main__":
    main()
