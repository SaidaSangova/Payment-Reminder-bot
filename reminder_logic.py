def is_due(now, day_of_month, remind_time):
    """Return True if the reminder's day and time have arrived this month.

    now: a datetime in the owner's time zone
    day_of_month: 1-28
    remind_time: text like "09:00"
    """
    hour, minute = map(int, remind_time.split(":"))
    due_at = now.replace(
        day=day_of_month, hour=hour, minute=minute, second=0, microsecond=0
    )
    return now >= due_at