from datetime import date, datetime, timezone, timedelta
from week_helpers import get_week_dates, get_week_boundaries_utc

# Function definitions

def test_week_dates_wednesday():
    current_date = date(2026, 12, 16)

    result = get_week_dates(current_date)

    assert result == (date(2026,12,14), date(2026,12,20))


def test_week_dates_sunday():
    current_date = date(2026, 12, 20)
    
    result = get_week_dates(current_date)

    assert result == (date(2026,12,14), date(2026,12,20))


def test_week_dates_monday():
    current_date = date(2026, 12, 21)
    
    result = get_week_dates(current_date)

    assert result == (date(2026,12,21), date(2026,12,27))


def test_week_boundaries_utc():
    current_date = date(2026, 12, 16)
    
    start, end = get_week_boundaries_utc(current_date)

    assert start == datetime(2026, 12, 14, 5, 0, tzinfo=timezone.utc) 
    assert end == datetime(2026, 12, 21, 5, 0, tzinfo=timezone.utc)


def test_daylight_saving_start():
    current_date = date(2026, 3, 5)

    start, end = get_week_boundaries_utc(current_date)

    assert start == datetime(2026, 3, 2, 5, 0, tzinfo=timezone.utc)
    assert end == datetime(2026, 3, 9, 4, 0, tzinfo=timezone.utc)
    assert end - start == timedelta(hours=167)

