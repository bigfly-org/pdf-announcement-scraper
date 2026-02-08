"""Input validation utility functions."""

import re
from datetime import datetime


def validate_stock_code(code: str) -> bool:
    """Validate a stock code is exactly 6 digits.

    Args:
        code: Stock code string.

    Returns:
        True if valid, False otherwise.
    """
    return bool(re.match(r"^\d{6}$", code))


def validate_date_format(date_str: str) -> bool:
    """Validate a date string is in YYYY-MM-DD format.

    Args:
        date_str: Date string to validate.

    Returns:
        True if valid, False otherwise.
    """
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def validate_date_range(start_date: str, end_date: str) -> bool:
    """Validate that start_date <= end_date and range <= 5 years.

    Args:
        start_date: Start date in YYYY-MM-DD format.
        end_date: End date in YYYY-MM-DD format.

    Returns:
        True if valid, False otherwise.
    """
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
        if end < start:
            return False
        if (end - start).days > 1825:
            return False
        return True
    except ValueError:
        return False
