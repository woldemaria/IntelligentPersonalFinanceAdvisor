
from calendar import monthrange
from datetime import date, datetime, timedelta, timezone
from typing import Optional


def get_current_datetime() -> datetime:
    """Return the current UTC datetime."""
    return datetime.now(timezone.utc)


def get_current_date() -> date:
    """Return the current UTC date."""
    return get_current_datetime().date()


def parse_date(value: date | datetime | str) -> date:
    """Convert a date, datetime, or ISO date string into a date."""

    if isinstance(value, datetime):
        return value.date()

    if isinstance(value, date):
        return value

    if isinstance(value, str):
        try:
            return date.fromisoformat(value.strip())
        except ValueError as exc:
            raise ValueError(
                "Invalid date. Expected YYYY-MM-DD."
            ) from exc

    raise TypeError(
        "Date value must be a date, datetime, or ISO date string."
    )


def validate_date_range(
    start_date: date | datetime | str,
    end_date: date | datetime | str,
) -> tuple[date, date]:
    """Validate and return a date range."""

    start = parse_date(start_date)
    end = parse_date(end_date)

    if start > end:
        raise ValueError(
            "Start date cannot be later than end date."
        )

    return start, end


def get_month_start(
    value: Optional[date | datetime | str] = None,
) -> date:
    """Return the first day of the given month."""

    target = parse_date(value) if value is not None else get_current_date()

    return date(
        target.year,
        target.month,
        1,
    )


def get_month_end(
    value: Optional[date | datetime | str] = None,
) -> date:
    """Return the last day of the given month."""

    target = parse_date(value) if value is not None else get_current_date()

    last_day = monthrange(
        target.year,
        target.month,
    )[1]

    return date(
        target.year,
        target.month,
        last_day,
    )


def get_year_start(
    value: Optional[date | datetime | str] = None,
) -> date:
    """Return the first day of the given year."""

    target = parse_date(value) if value is not None else get_current_date()

    return date(
        target.year,
        1,
        1,
    )


def get_year_end(
    value: Optional[date | datetime | str] = None,
) -> date:
    """Return the last day of the given year."""

    target = parse_date(value) if value is not None else get_current_date()

    return date(
        target.year,
        12,
        31,
    )


def get_previous_month(
    value: Optional[date | datetime | str] = None,
) -> date:
    """Return the first day of the previous month."""

    target = parse_date(value) if value is not None else get_current_date()

    if target.month == 1:
        return date(target.year - 1, 12, 1)

    return date(
        target.year,
        target.month - 1,
        1,
    )


def get_next_month(
    value: Optional[date | datetime | str] = None,
) -> date:
    """Return the first day of the next month."""

    target = parse_date(value) if value is not None else get_current_date()

    if target.month == 12:
        return date(target.year + 1, 1, 1)

    return date(
        target.year,
        target.month + 1,
        1,
    )


def get_date_range_for_month(
    year: int,
    month: int,
) -> tuple[date, date]:
    """Return the first and last dates of a specified month."""

    if not 1 <= month <= 12:
        raise ValueError("Month must be between 1 and 12.")

    if year < 1 or year > 9999:
        raise ValueError("Year must be between 1 and 9999.")

    start = date(year, month, 1)

    last_day = monthrange(year, month)[1]

    end = date(year, month, last_day)

    return start, end


def get_date_range_for_year(
    year: int,
) -> tuple[date, date]:
    """Return the first and last dates of a specified year."""

    if year < 1 or year > 9999:
        raise ValueError("Year must be between 1 and 9999.")

    return (
        date(year, 1, 1),
        date(year, 12, 31),
    )


def is_date_in_range(
    target_date: date | datetime | str,
    start_date: date | datetime | str,
    end_date: date | datetime | str,
) -> bool:
    """Check whether a date falls within an inclusive date range."""

    target = parse_date(target_date)

    start, end = validate_date_range(
        start_date,
        end_date,
    )

    return start <= target <= end


def get_days_between(
    start_date: date | datetime | str,
    end_date: date | datetime | str,
) -> int:
    """Return the number of days between two dates."""

    start, end = validate_date_range(
        start_date,
        end_date,
    )

    return (end - start).days


def get_month_label(
    value: Optional[date | datetime | str] = None,
) -> str:
    """Return a human-readable month label."""

    target = parse_date(value) if value is not None else get_current_date()

    return target.strftime("%B %Y")


def get_month_key(
    value: Optional[date | datetime | str] = None,
) -> str:
    """Return a consistent YYYY-MM reporting key."""

    target = parse_date(value) if value is not None else get_current_date()

    return target.strftime("%Y-%m")


def get_month_dates(
    value: Optional[date | datetime | str] = None,
) -> list[date]:
    """Return every date in the specified month."""

    target = parse_date(value) if value is not None else get_current_date()

    start, end = get_date_range_for_month(
        target.year,
        target.month,
    )

    return [
        start + timedelta(days=day)
        for day in range((end - start).days + 1)
    ]
