"""Custom exception classes for the announcement system."""

from typing import Optional


class DataSourceError(Exception):
    """Base class for data source related errors."""

    def __init__(self, message: str, original_exception: Optional[Exception] = None):
        super().__init__(message)
        self.original_exception = original_exception


class NetworkError(DataSourceError):
    """Raised when a network request fails (timeout, DNS, connection)."""
    pass


class ParseError(DataSourceError):
    """Raised when response parsing fails (invalid JSON, missing fields)."""
    pass


class ValidationError(DataSourceError):
    """Raised when data validation fails (invalid stock code, date, etc.)."""
    pass


class DataSourceUnavailableError(DataSourceError):
    """Raised when the data source is unavailable (HTTP 503, rate limited)."""
    pass
