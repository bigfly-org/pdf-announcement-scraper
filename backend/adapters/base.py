"""Abstract base class for data source adapters using headless browser."""

import json
import time
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from backend.models.announcement import Announcement
from backend.utils.browser import get_browser
from backend.utils.exceptions import DataSourceUnavailableError, NetworkError, ParseError
from backend.utils.logger import logger


class DataSourceAdapter(ABC):
    """Abstract adapter for scraping announcements from cninfo SPA pages
    using Playwright headless browser.

    Workflow:
      1. Open a new browser page
      2. Navigate to the cninfo interface page
      3. Fill input parameters (stock code, date range)
      4. Click "预览" button
      5. Intercept the underlying API response (JSON)
      6. Transform JSON records into Announcement objects
    """

    def __init__(self, config: dict):
        """Initialize adapter with data source configuration.

        Args:
            config: Data source configuration dict containing page_url, api_pattern, etc.
        """
        self.config = config

    @abstractmethod
    def get_field_mapping(self) -> Dict[str, str]:
        """Return mapping from input field IDs to parameter names.

        Example: {"#a0": "scode", "#a1": "sdate", "#a2": "edate"}
        """
        pass

    @abstractmethod
    def transform(self, raw_data: dict) -> Announcement:
        """Transform a single raw JSON record into an Announcement.

        Args:
            raw_data: Single record dict from the intercepted API response.

        Returns:
            Announcement object.
        """
        pass

    def fetch(
        self, stock_code: str, start_date: str, end_date: str
    ) -> List[Announcement]:
        """Fetch announcements by driving the cninfo page with a headless browser (sync version).

        Args:
            stock_code: 6-digit stock code.
            start_date: Start date in YYYY-MM-DD format.
            end_date: End date in YYYY-MM-DD format.

        Returns:
            List of Announcement objects.

        Raises:
            NetworkError: Page load or navigation failed.
            ParseError: Response parsing failed.
            DataSourceUnavailableError: cninfo page unavailable.
        """
        page_url = self.config["page_url"]
        api_pattern = self.config["api_pattern"]

        logger.info(
            f"[{self.config['id']}] Fetching: stock={stock_code}, "
            f"date={start_date}~{end_date}"
        )

        browser = get_browser()
        page = browser.new_page()

        try:
            # Navigate to the cninfo interface page FIRST
            try:
                page.goto(page_url, wait_until="networkidle", timeout=30000)
                page.wait_for_timeout(2000)
            except Exception as e:
                raise DataSourceUnavailableError(f"页面加载失败: {e}")

            # Fill input parameters
            field_mapping = self.get_field_mapping()
            params = {"scode": stock_code, "sdate": start_date, "edate": end_date}

            for field_id, param_name in field_mapping.items():
                value = params.get(param_name, "")
                if value:
                    try:
                        page.fill(field_id, value)
                    except Exception as e:
                        logger.warning(f"Failed to fill {field_id} with {value}: {e}")

            # Use expect_response - the correct pattern for sync Playwright
            # Start waiting BEFORE clicking the button
            try:
                with page.expect_response(
                    lambda r: api_pattern in r.url, timeout=20000
                ) as response_info:
                    # Click "预览" button to trigger the query
                    page.click("button.btn.btn-space.btn-primary")
                
                # Get the response (blocks until available)
                response = response_info.value
                
                # Read response in main thread
                text = response.text()
                data = json.loads(text)
                status = response.status
                
            except Exception as e:
                if "Timeout" in str(e):
                    raise NetworkError("等待数据响应超时(20s)")
                raise NetworkError(f"获取响应失败: {e}")

            if status != 200:
                raise DataSourceUnavailableError(f"API返回状态码: {status}")

            # Extract records
            records = data.get("records", [])
            total = data.get("total", 0)
            logger.info(
                f"[{self.config['id']}] API returned {len(records)} records "
                f"(total={total}) for {stock_code}"
            )

            # Transform to Announcement objects
            announcements: List[Announcement] = []
            for idx, record in enumerate(records, start=1):
                try:
                    ann = self.transform(record)
                    ann.id = self.generate_announcement_id(
                        stock_code, ann.publish_date, idx
                    )
                    announcements.append(ann)
                except Exception as e:
                    logger.warning(f"转换记录失败: {e}, 原始数据: {record}")

            # Handle pagination if total > records returned
            limit = 100
            if total > limit and len(records) >= limit:
                announcements = self._fetch_remaining_pages(
                    page, api_pattern, total, limit, stock_code, announcements
                )

            logger.info(
                f"[{self.config['id']}] Fetched {len(announcements)} announcements "
                f"for {stock_code}"
            )
            return announcements

        except (NetworkError, ParseError, DataSourceUnavailableError):
            raise
        except Exception as e:
            logger.error(f"Unexpected error during fetch: {e}", exc_info=True)
            raise NetworkError(f"数据采集异常: {e}")
        finally:
            page.close()

    def _fetch_remaining_pages(
        self,
        page,
        api_pattern: str,
        total: int,
        limit: int,
        stock_code: str,
        announcements: List[Announcement],
    ) -> List[Announcement]:
        """Fetch remaining pages by clicking pagination buttons (sync version).

        Args:
            page: Playwright Page object.
            api_pattern: API URL pattern to intercept.
            total: Total number of records.
            limit: Records per page.
            stock_code: Stock code for ID generation.
            announcements: Already collected announcements.

        Returns:
            Complete list of announcements.
        """
        pages_needed = min((total + limit - 1) // limit, 100)  # Cap at 100 pages
        current_count = len(announcements)

        for page_num in range(2, pages_needed + 1):
            try:
                # Click next page in pagination
                next_btn = page.query_selector(
                    f".ant-pagination-item[title='{page_num}']"
                )
                if not next_btn:
                    next_btn = page.query_selector(
                        ".ant-pagination-next:not(.ant-pagination-disabled)"
                    )
                if not next_btn:
                    logger.info(f"No more pagination buttons at page {page_num}")
                    break

                # Use expect_response for pagination too
                with page.expect_response(
                    lambda r: api_pattern in r.url, timeout=10000
                ) as response_info:
                    next_btn.click()
                
                response = response_info.value
                text = response.text()
                page_data = json.loads(text)
                
                records = page_data.get("records", [])
                for idx, record in enumerate(records, start=current_count + 1):
                    try:
                        ann = self.transform(record)
                        ann.id = self.generate_announcement_id(
                            stock_code, ann.publish_date, idx
                        )
                        announcements.append(ann)
                    except Exception as e:
                        logger.warning(f"转换记录失败(page {page_num}): {e}")

                current_count = len(announcements)
                time.sleep(0.5)

            except Exception as e:
                logger.warning(f"Pagination page {page_num} failed: {e}")
                break

        return announcements

    def generate_announcement_id(
        self, stock_code: str, publish_date: str, sequence: int
    ) -> str:
        """Generate a unique announcement ID."""
        date_str = publish_date.replace("-", "")
        return f"{self.config['id']}_{date_str}_{stock_code}_{sequence:03d}"

    def fetch_with_retry(
        self, stock_code: str, start_date: str, end_date: str, max_retries: int = 3
    ) -> List[Announcement]:
        """Fetch with exponential backoff retry on NetworkError (sync version)."""
        last_error: Optional[Exception] = None
        for attempt in range(1, max_retries + 1):
            try:
                return self.fetch(stock_code, start_date, end_date)
            except NetworkError as e:
                last_error = e
                if attempt < max_retries:
                    wait = 2 ** attempt
                    logger.warning(
                        f"Retry {attempt}/{max_retries} for {stock_code} "
                        f"after NetworkError, waiting {wait}s: {e}"
                    )
                    time.sleep(wait)
                else:
                    logger.error(
                        f"All {max_retries} retries exhausted for {stock_code}: {e}"
                    )
        raise last_error  # type: ignore[misc]
