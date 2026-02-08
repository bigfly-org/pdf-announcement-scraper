"""Browser manager for Playwright headless browser lifecycle."""

from playwright.sync_api import sync_playwright, Browser, Playwright
from backend.utils.logger import logger

_playwright: Playwright | None = None
_browser: Browser | None = None


def get_browser() -> Browser:
    """Get or create a shared headless Chromium browser instance (sync version).

    Returns:
        Playwright Browser instance.
    """
    global _playwright, _browser
    if _browser is None or not _browser.is_connected():
        _playwright = sync_playwright().start()
        _browser = _playwright.chromium.launch(
            headless=True,
            args=["--no-sandbox", "--disable-dev-shm-usage"],
        )
        logger.info("Playwright headless Chromium browser launched")
    return _browser


def close_browser() -> None:
    """Close the shared browser and Playwright instance (sync version)."""
    global _playwright, _browser
    if _browser:
        _browser.close()
        _browser = None
        logger.info("Playwright browser closed")
    if _playwright:
        _playwright.stop()
        _playwright = None
