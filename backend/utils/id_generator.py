"""Unique ID generation for announcements."""


def generate_announcement_id(
    source_type: str, publish_date: str, stock_code: str, sequence: int
) -> str:
    """Generate a unique announcement ID.

    Format: {source_type}_{yyyymmdd}_{stock_code}_{sequence:03d}

    Args:
        source_type: Data source type (e.g. "refinancing", "listing").
        publish_date: Publish date in YYYY-MM-DD format.
        stock_code: 6-digit stock code.
        sequence: Sequence number for same stock/date.

    Returns:
        Unique ID string.
    """
    date_str = publish_date.replace("-", "")
    return f"{source_type}_{date_str}_{stock_code}_{sequence:03d}"
