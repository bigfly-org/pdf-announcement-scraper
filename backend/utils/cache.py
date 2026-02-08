"""File-based cache manager for query results."""

import json
import os
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

from backend.config.settings import CACHE_DIR, CACHE_TTL_DAYS
from backend.utils.logger import logger


def _get_cache_dir() -> Path:
    """Get and ensure the cache directory exists."""
    cache_dir = Path(CACHE_DIR)
    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir


def save_query_result(data: Dict[str, Any]) -> str:
    """Save a query result to the file cache.

    Args:
        data: Query result data (serializable to JSON).

    Returns:
        The cache ID (filename without extension).
    """
    cache_dir = _get_cache_dir()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    # Extract stock codes for filename
    query_params = data.get("query_params", {})
    stock_codes = query_params.get("stock_codes", ["unknown"])
    codes_str = "_".join(stock_codes[:3])  # Use first 3 codes max

    cache_id = f"query_{timestamp}_{codes_str}"
    filepath = cache_dir / f"{cache_id}.json"

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    logger.info(f"Query result cached: {filepath}")
    return cache_id


def load_query_result(query_id: str) -> Optional[Dict[str, Any]]:
    """Load a cached query result by ID.

    Args:
        query_id: The cache ID returned by save_query_result.

    Returns:
        The cached data dict, or None if not found.
    """
    cache_dir = _get_cache_dir()
    filepath = cache_dir / f"{query_id}.json"

    if not filepath.exists():
        logger.warning(f"Cache miss: {query_id}")
        return None

    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    logger.info(f"Cache hit: {query_id}")
    return data


def cleanup_old_cache(days: int = CACHE_TTL_DAYS) -> int:
    """Remove cache files older than the specified number of days.

    Args:
        days: Maximum age in days.

    Returns:
        Number of files removed.
    """
    cache_dir = _get_cache_dir()
    cutoff = time.time() - (days * 86400)
    removed = 0

    for filepath in cache_dir.glob("query_*.json"):
        if filepath.stat().st_mtime < cutoff:
            filepath.unlink()
            removed += 1
            logger.info(f"Removed old cache: {filepath.name}")

    if removed:
        logger.info(f"Cache cleanup: removed {removed} files older than {days} days")
    return removed
