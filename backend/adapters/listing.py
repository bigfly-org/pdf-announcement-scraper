"""Listing company announcement adapter (深沪北上市公司PDF公告).

Scrapes: https://webapi.cninfo.com.cn/#/interface?packageId=207&apiId=341141e24b3e413a9ef12d60675e21e2
Intercepts API: /api/info/p_info3085t
"""

from datetime import datetime
from typing import Dict

from backend.adapters.base import DataSourceAdapter
from backend.models.announcement import Announcement
from backend.utils.logger import logger

# Field mapping from API JSON keys to readable names
# API response record structure:
#   TEXTID    - 正文ID
#   RECID     - 主体ID
#   SECCODE   - 证券代码
#   SECNAME   - 证券简称
#   F001D     - 公告日期 (e.g. "2024-01-17 00:00:00")
#   F002V     - 公告标题
#   F003V     - 公告地址 (PDF URL)
#   F004V     - 公告格式 (PDF)
#   F005N     - 公告大小 (KB)
#   F006V     - 信息分类编码
#   F007V     - 证券类别编码
#   F008V     - 证券类别名称 (e.g. "A股")
#   F009V     - 证券市场编码
#   F010V     - 证券市场名称 (e.g. "深交所主板")
#   OBJECTID  - OBJECTID
#   RECTIME   - 发布时间

# Category code to announcement type mapping
CATEGORY_TYPE_MAPPING = {
    "0101": "financial_report",     # 年度报告
    "0102": "financial_report",     # 半年报
    "0103": "financial_report",     # 季度报告
    "0117": "general",              # 一般公告
    "0123": "general",              # 其他公告
    "0129": "other",                # 其他
}


class ListingAdapter(DataSourceAdapter):
    """Adapter for scraping listing company (深沪北上市公司) announcements."""

    def get_field_mapping(self) -> Dict[str, str]:
        """Map page input fields to parameter names.

        Listing page has 7 inputs (a0-a6):
          a0 = scode (股票代码)
          a1 = sdate (开始查询时间)
          a2 = edate (结束查询时间)
          a3-a6 = other optional params
        """
        return {
            "#a0": "scode",
            "#a1": "sdate",
            "#a2": "edate",
        }

    def transform(self, raw_data: dict) -> Announcement:
        """Transform a raw API record into an Announcement object.

        Args:
            raw_data: Single record dict from p_info3085t API response.

        Returns:
            Announcement object.
        """
        # Extract and normalize publish date
        raw_date = raw_data.get("F001D", "")
        publish_date = raw_date[:10] if len(raw_date) >= 10 else raw_date

        # Map category code to announcement type
        category_code = raw_data.get("F006V", "")
        announcement_type = self._map_category_to_type(category_code)

        return Announcement(
            id="",  # Set later by generate_announcement_id
            title=raw_data.get("F002V", "无标题"),
            stock_code=raw_data.get("SECCODE", "000000"),
            stock_name=raw_data.get("SECNAME"),
            publish_date=publish_date,
            announcement_type=announcement_type,
            pdf_url=raw_data.get("F003V", ""),
            source_type=self.config["id"],
            fetch_time=datetime.utcnow().isoformat(),
            metadata={
                "text_id": raw_data.get("TEXTID"),
                "category_code": category_code,
                "market": raw_data.get("F010V"),
                "security_type": raw_data.get("F008V"),
                "file_size_kb": raw_data.get("F005N"),
                "file_format": raw_data.get("F004V"),
                "record_time": raw_data.get("RECTIME"),
            },
        )

    def _map_category_to_type(self, category_code: str) -> str:
        """Map category code to standard announcement type.

        The category code can be compound (e.g. "01011107||01310565").
        We check the first 4 digits of the first code.
        """
        if not category_code:
            return "other"
        first_code = category_code.split("||")[0].strip()
        prefix = first_code[:4]
        return CATEGORY_TYPE_MAPPING.get(prefix, "other")
