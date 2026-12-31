from datetime import datetime

from flask import Flask, abort, redirect, render_template, request, url_for

from db import TIMEZONE, connect, init_db

app = Flask(__name__)
init_db()


def current_period():
    """Return the current month as text, like '2026-12'."""
    return datetime.now(TIMEZONE).strftime("%Y-%m")


@app.route("/")
def home():
    period = current_period()
    conn = connect()
    items = conn.execute(
        """
        SELECT r.id, r.title, r.amount, r.currency, r.payer,
               r.day_of_month, r.remind_time, p.status
        FROM reminders r
        LEFT JOIN payments p
               ON p.reminder_id = r.id AND p.period = ?
        WHERE r.active = 1
        ORDER BY r.day_of_month, r.remind_time
        """,
        (period,),
    ).fetchall()
    conn.close()

    expected = sum(i["amount"] for i in items)
    received = sum(i["amount"] for i in items if i["status"] == "paid")
    return render_template(
        "Home.html",
        items=items,
        period=period,
        expected=expected,
        received=received,
        left=expected - received,
    )


@app.route("/mark/<int:reminder_id>/<status>", methods=["POST"])
def mark(reminder_id, status):
    if status not in ("paid", "unpaid"):
        abort(400)
    period = current_period()
    now = datetime.now(TIMEZONE).isoformat(timespec="seconds")

    conn = connect()
    conn.execute(
        "INSERT OR IGNORE INTO payments (reminder_id, period) VALUES (?, ?)",
        (reminder_id, period),
    )
    conn.execute(
        "UPDATE payments SET status = ?, marked_at = ? "
        "WHERE reminder_id = ? AND period = ?",
        (status, now, reminder_id, period),
    )
    conn.commit()
    conn.close()
    return redirect(url_for("home"))


@app.route("/reminders", methods=["GET", "POST"])
def reminders():
    error = None

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        payer = request.form.get("payer", "").strip() or "Me"
        currency = request.form.get("currency", "").strip().upper() or "EUR"
        remind_time = request.form.get("time", "09:00")

        try:
            amount = float(request.form.get("amount", ""))
            day = int(request.form.get("day", ""))
        except ValueError:
            amount, day = None, None

        try:
            datetime.strptime(remind_time, "%H:%M")
            time_ok = True
        except ValueError:
            time_ok = False

        if not title:
            error = "Title is required."
        elif amount is None or amount <= 0:
            error = "Amount must be a number greater than 0."
        elif day is None or not 1 <= day <= 28:
            error = "Day must be between 1 and 28."
        elif not time_ok:
            error = "Time must look like 09:00."
        else:
            conn = connect()
            conn.execute(
                "INSERT INTO reminders "
                "(title, amount, currency, payer, day_of_month, remind_time) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (title, amount, currency, payer, day, remind_time),
            )
            conn.commit()
            conn.close()
            return redirect(url_for("reminders"))

    conn = connect()
    items = conn.execute(
        "SELECT * FROM reminders ORDER BY day_of_month, remind_time"
    ).fetchall()
    conn.close()
    return render_template("Reminders.html", items=items, error=error)


@app.route("/reminders/<int:reminder_id>/delete", methods=["POST"])
def delete_reminder(reminder_id):
    conn = connect()
    conn.execute("DELETE FROM reminders WHERE id = ?", (reminder_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("reminders"))
@app.route("/reminders/<int:reminder_id>/toggle", methods=["POST"])
def toggle_reminder(reminder_id):
    conn = connect()
    conn.execute(
        "UPDATE reminders SET active = 1 - active WHERE id = ?", (reminder_id,)
    )
    conn.commit()
    conn.close()
    return redirect(url_for("reminders"))
