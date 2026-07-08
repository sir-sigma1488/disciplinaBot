import sqlite3
from telegram import Update
from telegram.ext import CallbackQueryHandler
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from datetime import date

TOKEN = "8534844258:AAFPBDpQpyzU4MINplCX4b0uWrElg0HmndY"

conn = sqlite3.connect("zapisnoyBot.db", check_same_thread=False)
cursor = conn.cursor()
cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        first_name TEXT,
        days INTEGER DEFAULT 0,
        last_action_date TEXT DEFAULT '2000-01-01'
    )
""")
conn.commit()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = user.id
    first_name = user.first_name

    cursor.execute("SELECT first_name FROM users WHERE user_id = ?", (user_id,))
    result = cursor.fetchone()

    if result is None:
        cursor.execute("INSERT INTO users (user_id, first_name) VALUES (?, ?)", (user_id, first_name))
        conn.commit()
        await update.message.reply_text(f"Ну привет {first_name} это бот s1r_pon для поддержания дисциплины /zapis - для начала цикла")
    else:
        await update.message.reply_text(f"Снова здравствуй, {first_name} /zapis для начала цикла")

async def zapis(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("Сделал дело✅", callback_data = "ready" )],
        [InlineKeyboardButton("пока чота погоди❌", callback_data = "nope" )]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    if update.callback_query:
        query = update.callback_query
        await query.edit_message_text("Выбирай:", reply_markup=reply_markup)
    else:
        await update.message.reply_text("Выбирай:", reply_markup=reply_markup)

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    today = date.today().isoformat()

    cursor.execute("SELECT last_action_date FROM users WHERE user_id = ?", (user_id,))
    result = cursor.fetchone()
    last_date = result[0] if result else '2000-01-01'

    await query.answer()

    if query.data == "ready":
        if today == last_date:
            await query.edit_message_text("Ты уже отмечался сегодня! Возвращайся завтра.")
            return
        cursor.execute("UPDATE users SET days = days + 1, last_action_date = ? WHERE user_id = ?", (today, user_id))
        conn.commit()
        cursor.execute("SELECT days FROM users WHERE user_id = ?", (user_id,))
        days = cursor.fetchone()[0]
        keyboard = [
            [InlineKeyboardButton("Меню", callback_data = "back" )]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(f"Окей ты работаешь уже {days} дней!", reply_markup=reply_markup)

    elif query.data == "nope":
        if today == last_date:
            await query.edit_message_text("Ты уже отмечался сегодня! Возвращайся завтра.")
            return
        cursor.execute("UPDATE users SET days = MAX(0, days - 1), last_action_date = ? WHERE user_id = ?", (today, user_id))
        conn.commit()
        keyboard = [
            [InlineKeyboardButton("Меню", callback_data = "back" )]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text("Окей, ты потерял один день. Не сдавайся!", reply_markup=reply_markup)

    elif query.data == "back":
        keyboard = [
            [InlineKeyboardButton("Сделал дело✅", callback_data = "ready" )],
            [InlineKeyboardButton("пока чота погоди❌", callback_data = "nope" )]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text("Выбирай:", reply_markup=reply_markup)

app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("zapis", zapis))
app.add_handler(CallbackQueryHandler(button))
app.run_polling()