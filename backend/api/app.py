"""FastAPI application entry point."""

import asyncio
import sys
import time
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from backend.api.routes import router
from backend.config.settings import APP_VERSION, DEBUG
from backend.utils.browser import close_browser, get_browser
from backend.utils.cache import cleanup_old_cache
from backend.utils.logger import logger

app = FastAPI(
    title="PDF公告数据采集与展示系统 API",
    description="提供股票PDF公告查询、导出功能的 RESTful API",
    version=APP_VERSION,
    debug=DEBUG,
)

# CORS middleware for frontend-backend separation
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    """Log all API requests with method, path, status code, and duration."""
    start = time.time()
    response = await call_next(request)
    duration_ms = int((time.time() - start) * 1000)

    # Only log API requests, skip static files
    if request.url.path.startswith("/api/"):
        logger.info(
            f"{request.method} {request.url.path} → {response.status_code} ({duration_ms}ms)"
        )
    return response


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Catch unhandled exceptions and return a uniform 500 response."""
    logger.error(f"Unhandled exception on {request.method} {request.url.path}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "detail": {
                "code": 500,
                "message": "服务器内部错误",
                "detail": str(exc) if DEBUG else "请联系管理员",
            }
        },
    )

# Register API routes
app.include_router(router, prefix="/api/v1")

# Mount frontend static files
frontend_dir = Path(__file__).resolve().parent.parent.parent / "frontend"
if frontend_dir.exists():
    app.mount("/", StaticFiles(directory=str(frontend_dir), html=True), name="frontend")


@app.on_event("startup")
async def startup_event() -> None:
    """Run on application startup."""
    logger.info(f"Starting PDF公告数据采集系统 v{APP_VERSION}")
    removed = cleanup_old_cache()
    if removed:
        logger.info(f"Startup cache cleanup: removed {removed} old files")
    # Browser will be lazily initialized on first request
    logger.info("Application ready (browser will start on first query)")


@app.on_event("shutdown")
async def shutdown_event() -> None:
    """Run on application shutdown."""
    # close_browser is now sync, run in thread pool
    await asyncio.to_thread(close_browser)
    logger.info("Playwright browser closed, application shutting down")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "backend.api.app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )
