"""API route definitions."""

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

from backend.api.services import export_query_result, query_announcements
from backend.config.data_sources import DATA_SOURCES
from backend.config.settings import APP_VERSION
from backend.models.export import ExportRequest
from backend.models.query import QueryRequest, QueryResult
from backend.utils.exceptions import (
    DataSourceUnavailableError,
    NetworkError,
    ParseError,
    ValidationError,
)
from backend.utils.logger import logger

router = APIRouter()


@router.get("/health")
async def health_check() -> dict:
    """Health check endpoint.

    Returns service status, version, and dependency info.
    """
    return {
        "status": "healthy",
        "version": APP_VERSION,
        "dependencies": {
            "cninfo_api": "configured",
            "file_cache": "writable",
        },
    }


@router.get("/sources")
async def list_sources() -> dict:
    """List available data sources.

    Returns public info about each configured data source.
    """
    sources = [
        {
            "id": src["id"],
            "name": src["name"],
            "enabled": src["enabled"],
        }
        for src in DATA_SOURCES.values()
    ]
    return {"sources": sources}


@router.post("/announcements/query")
async def query_announcements_endpoint(request: QueryRequest) -> QueryResult:
    """Query announcements by stock code, date range, and source type.

    Args:
        request: Query parameters.

    Returns:
        QueryResult with announcements and metadata.
    """
    try:
        result = await query_announcements(request)
        return result
    except ValidationError as e:
        logger.warning(f"Validation error: {e}")
        raise HTTPException(status_code=400, detail={
            "code": 400,
            "message": "请求参数错误",
            "detail": str(e),
        })
    except NetworkError as e:
        logger.error(f"Network error: {e}")
        raise HTTPException(status_code=503, detail={
            "code": 503,
            "message": "网络连接失败",
            "detail": str(e),
        })
    except ParseError as e:
        logger.error(f"Parse error: {e}")
        raise HTTPException(status_code=502, detail={
            "code": 502,
            "message": "数据源返回格式异常",
            "detail": str(e),
        })
    except DataSourceUnavailableError as e:
        logger.error(f"Data source unavailable: {e}")
        raise HTTPException(status_code=503, detail={
            "code": 503,
            "message": "数据源服务暂时不可用",
            "detail": str(e),
        })
    except ValueError as e:
        logger.warning(f"Value error: {e}")
        raise HTTPException(status_code=400, detail={
            "code": 400,
            "message": "请求参数错误",
            "detail": str(e),
        })
    except Exception as e:
        logger.error(f"Unexpected error during query: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail={
            "code": 500,
            "message": "服务器内部错误",
            "detail": str(e),
        })


@router.post("/announcements/export")
async def export_announcements_endpoint(request: ExportRequest):
    """Export cached query results to CSV or JSON format.

    Args:
        request: Export parameters (query_result_id, format, filename).

    Returns:
        File download response.
    """
    try:
        result = await export_query_result(request)

        return Response(
            content=result["content"],
            media_type=result["content_type"],
            headers={
                "Content-Disposition": f'attachment; filename="{result["filename"]}"',
            },
        )
    except ValueError as e:
        logger.warning(f"Export validation error: {e}")
        raise HTTPException(status_code=400, detail={
            "code": 400,
            "message": str(e),
        })
    except Exception as e:
        logger.error(f"Unexpected error during export: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail={
            "code": 500,
            "message": "导出失败",
            "detail": str(e),
        })
