"""Business logic for announcement queries and exports."""

import asyncio
import time
from typing import Any, Dict, List, Optional

from backend.adapters.factory import AdapterFactory
from backend.models.announcement import Announcement
from backend.models.export import ExportRequest
from backend.models.query import QueryRequest, QueryResult
from backend.utils.cache import load_query_result, save_query_result
from backend.utils.exporters import export_to_csv
from backend.utils.logger import logger


async def query_announcements(request: QueryRequest) -> QueryResult:
    """Execute an announcement query using the appropriate adapter.

    Args:
        request: Validated query request.

    Returns:
        QueryResult with announcements and metadata.
    """
    start_time = time.time()
    all_announcements: List[Announcement] = []
    failed_codes: List[str] = []

    adapter = AdapterFactory.create(request.source_type)

    for stock_code in request.stock_codes:
        try:
            # Run sync adapter in a thread pool to avoid blocking event loop
            announcements = await asyncio.to_thread(
                adapter.fetch_with_retry,
                stock_code,
                request.start_date,
                request.end_date
            )
            all_announcements.extend(announcements)
            logger.info(
                f"Query success: {stock_code} returned {len(announcements)} results"
            )
        except Exception as e:
            logger.error(f"Query failed for {stock_code}: {e}")
            failed_codes.append(stock_code)

        # Add delay between batch requests to prevent rate limiting
        if len(request.stock_codes) > 1:
            await asyncio.sleep(0.5)

    # Determine status
    query_time_ms = int((time.time() - start_time) * 1000)

    if failed_codes and all_announcements:
        status = "partial_success"
        error_message = f"部分股票查询失败: {', '.join(failed_codes)}"
    elif failed_codes and not all_announcements:
        status = "error"
        error_message = f"所有查询均失败: {', '.join(failed_codes)}"
    elif not all_announcements:
        status = "no_data"
        error_message = None
    else:
        status = "success"
        error_message = None

    result = QueryResult(
        announcements=all_announcements,
        total_count=len(all_announcements),
        query_params=request,
        status=status,
        error_message=error_message,
        query_time_ms=query_time_ms,
    )

    # Cache the result
    try:
        cache_id = save_query_result(result.model_dump())
        result.query_result_id = cache_id
    except Exception as e:
        logger.error(f"Failed to cache query result: {e}")

    return result


async def export_query_result(export_request: ExportRequest) -> Dict[str, Any]:
    """Export a cached query result to the requested format.

    Args:
        export_request: Export parameters including query_result_id and format.

    Returns:
        Dict with 'content' (str), 'filename' (str), 'content_type' (str).

    Raises:
        ValueError: If query result not found or empty.
    """
    # Load cached result
    cached = load_query_result(export_request.query_result_id)
    if cached is None:
        raise ValueError(f"查询结果未找到或已过期: {export_request.query_result_id}")

    announcements = cached.get("announcements", [])
    if not announcements:
        raise ValueError("查询结果为空，无法导出")

    # Generate filename
    filename = export_request.filename
    if not filename:
        filename = f"announcements_{export_request.query_result_id}"

    # Export based on format
    fmt = export_request.format
    if fmt == "csv":
        content = export_to_csv(announcements)
        return {
            "content": content,
            "filename": f"{filename}.csv",
            "content_type": "text/csv; charset=utf-8-sig",
        }
    elif fmt == "json":
        import json
        content = json.dumps(announcements, ensure_ascii=False, indent=2)
        return {
            "content": content,
            "filename": f"{filename}.json",
            "content_type": "application/json; charset=utf-8",
        }
    else:
        raise ValueError(f"不支持的导出格式: {fmt}")
