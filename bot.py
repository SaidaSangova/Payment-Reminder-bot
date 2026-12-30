import os
import time
from datetime import datetime

import requests
from dotenv import load_dotenv

from db import TIMEZONE, connect, init_db

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
OWNER_CHAT_ID = os.getenv("OWNER_CHAT_ID")

if not BOT_TOKEN:
    raise SystemExit("BOT_TOKEN is missing. Add it to your .env file.")


def api(method, **params):
    """Call one Telegram Bot API method and return the JSON answer."""
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/{method}"
    response = requests.post(url, json=params, timeout=45)
    return response.json()


def send_reminder(reminder, period):
    text = (
        f"💸 {reminder['title']}\n"
        f"{reminder['amount']:.2f} {reminder['currency']} · {reminder['payer']}\n"
        f"Period: {period}"
    )
    keyboard = {
        "inline_keyboard": [[
            {"text": "✅ Paid", "callback_data": f"paid:{reminder['id']}:{period}"},
            {"text": "❌ Not paid", "callback_data": f"unpaid:{reminder['id']}:{period}"},
        ]]
    }
    result = api("sendMessage", chat_id=OWNER_CHAT_ID, text=text, reply_markup=keyboard)
    return result.get("ok", False)


def check_due():
    """Send a reminder for every active reminder whose time has come this month."""
    if not OWNER_CHAT_ID:
        return
    now = datetime.now(TIMEZONE)
    period = now.strftime("%Y-%m")

    conn = connect()
    reminders = conn.execute("SELECT * FROM reminders WHERE active = 1").fetchall()
    for r in reminders:
        hour, minute = map(int, r["remind_time"].split(":"))
        due_at = now.replace(day=r["day_of_month"], hour=hour, minute=minute,
                             second=0, microsecond=0)
        if now < due_at:
            continue  # not time yet

        # The UNIQUE rule makes this insert a no-op if this month was already handled.
        cursor = conn.execute(
            "INSERT OR IGNORE INTO payments (reminder_id, period) VALUES (?, ?)",
            (r["id"], period),
        )
        conn.commit()
        if cursor.rowcount == 0:
            continue  # already reminded (or already marked) this month

        if not send_reminder(r, period):
            # Sending failed: remove the row so we try again on the next loop.
            conn.execute(
                "DELETE FROM payments WHERE reminder_id = ? AND period = ?",
                (r["id"], period),
            )
            conn.commit()
    conn.close()


def handle_message(message):
    chat_id = message["chat"]["id"]
    if message.get("text", "").startswith("/start"):
        api(
            "sendMessage",
            chat_id=chat_id,
            text=f"Hi! Your chat ID is {chat_id}.\n"
                 "Put it in your .env file as OWNER_CHAT_ID, then restart the bot.",
        )


def handle_callback(query):
    # Only the owner may press the buttons.
    if str(query["from"]["id"]) != str(OWNER_CHAT_ID):
        api("answerCallbackQuery", callback_query_id=query["id"], text="Not allowed")
        return

    action, reminder_id, period = query["data"].split(":")
    if action not in ("paid", "unpaid"):
        return

    conn = connect()
    conn.execute(
        "UPDATE payments SET status = ?, marked_at = ? "
        "WHERE reminder_id = ? AND period = ?",
        (action, datetime.now(TIMEZONE).isoformat(timespec="seconds"),
         reminder_id, period),
    )
    conn.commit()
    conn.close()

    label = "✅ Marked as paid" if action == "paid" else "❌ Marked as not paid"
    api("answerCallbackQuery", callback_query_id=query["id"], text=label)
    message = query["message"]
    api(
        "editMessageText",
        chat_id=message["chat"]["id"],
        message_id=message["message_id"],
        text=f"{message['text']}\n\n{label}",
    )


def main():
    init_db()
    print("Bot is running. Press Ctrl+C to stop.")
    offset = None
    while True:
        try:
            check_due()
            params = {"timeout": 30}
            if offset:
                params["offset"] = offset
            data = api("getUpdates", **params)
            if not data.get("ok"):
                print("Telegram error:", data)
                time.sleep(5)
                continue
            for update in data["result"]:
                offset = update["update_id"] + 1
                if "message" in update:
                    handle_message(update["message"])
                elif "callback_query" in update:
                    handle_callback(update["callback_query"])
        except requests.RequestException as error:
            print("Network problem:", error)
            time.sleep(5)


if __name__ == "__main__":
    main()