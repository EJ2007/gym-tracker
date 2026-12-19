from datetime import datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

# Function definitions

def get_week_dates(current_date):
    weekday = current_date.weekday()
    return (current_date - timedelta(days=weekday), current_date + timedelta(days=6-weekday))

def get_week_boundaries_utc(current_date):
    toronto_timezone = ZoneInfo("America/Toronto")

    monday, sunday = get_week_dates(current_date)
    next_monday = sunday + timedelta(days=1)

    monday = datetime.combine(monday, time.min, tzinfo=toronto_timezone)
    next_monday = datetime.combine(next_monday, time.min, tzinfo=toronto_timezone)

    monday_utc = monday.astimezone(timezone.utc)
    next_monday_utc = next_monday.astimezone(timezone.utc)

    return monday_utc, next_monday_utc
