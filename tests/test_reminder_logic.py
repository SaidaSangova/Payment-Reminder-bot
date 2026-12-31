from datetime import datetime
from zoneinfo import ZoneInfo

from reminder_logic import is_due

RIGA = ZoneInfo("Europe/Riga")


def test_not_due_one_minute_before():
    now = datetime(2026, 12, 15, 8, 59, tzinfo=RIGA)
    assert is_due(now, 15, "09:00") is False


def test_due_at_exact_time():
    now = datetime(2026, 12, 15, 9, 0, tzinfo=RIGA)
    assert is_due(now, 15, "09:00") is True


def test_not_due_before_the_day():
    now = datetime(2026, 12, 14, 23, 59, tzinfo=RIGA)
    assert is_due(now, 15, "09:00") is False


def test_due_after_the_day_has_passed():
    now = datetime(2026, 12, 20, 12, 0, tzinfo=RIGA)
    assert is_due(now, 15, "09:00") is True