"""Telegram attendance bot: one tap marks you present, once per day."""
import os
import sqlite3
from datetime import datetime, timedelta, timezone

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes

IST = timezone(timedelta(hours=5, minutes=30))
DB = "attendance.db"


def db(sql, args=()):
    """Run one query, save it, and return the rows."""
    con = sqlite3.connect(DB)
    try:
        with con:
            return con.execute(sql, args).fetchall()
    finally:
        con.close()


def init_db():
    db("""CREATE TABLE IF NOT EXISTS attendance (
            user_id INTEGER, name TEXT, day TEXT, time TEXT,
            PRIMARY KEY (user_id, day))""")


def mark(user_id, name, now):
    """Return (is_new, time of the first mark today)."""
    day = now.date().isoformat()
    query = "SELECT time FROM attendance WHERE user_id=? AND day=?"
    existing = db(query, (user_id, day))
    if existing:
        return False, existing[0][0]
    time = now.strftime("%H:%M")
    db("INSERT INTO attendance VALUES (?,?,?,?)", (user_id, name, day, time))
    return True, time


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    today = datetime.now(IST).date().isoformat()
    button = InlineKeyboardButton("✅ Mark attendance", callback_data=today)
    await update.message.reply_text(
        f"Attendance for {today}", reply_markup=InlineKeyboardMarkup([[button]])
    )


async def on_tap(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    now = datetime.now(IST)
    if query.data != now.date().isoformat():
        await query.answer("This button has expired. Send /start again.", show_alert=True)
        return
    is_new, time = mark(query.from_user.id, query.from_user.full_name, now)
    text = f"Marked at {time}" if is_new else f"Already marked at {time}"
    await query.answer(text, show_alert=True)


async def my_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"Your Telegram ID: {update.effective_user.id}")


async def report(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if str(update.effective_user.id) != os.environ.get("ADMIN_ID"):
        await update.message.reply_text("Only the admin can see the report.")
        return
    today = datetime.now(IST).date().isoformat()
    rows = db("SELECT name, time FROM attendance WHERE day=? ORDER BY time", (today,))
    lines = [f"{time}  {name}" for name, time in rows] or ["No one yet."]
    await update.message.reply_text("\n".join([f"Present on {today}:"] + lines))


def main():
    init_db()
    app = Application.builder().token(os.environ["BOT_TOKEN"]).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("myid", my_id))
    app.add_handler(CommandHandler("report", report))
    app.add_handler(CallbackQueryHandler(on_tap))
    app.run_polling()


if __name__ == "__main__":
    main()
