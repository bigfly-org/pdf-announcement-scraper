"""Refinancing announcement adapter (再融资/重大资产重组/转板PDF公告).

Scrapes: https://webapi.cninfo.com.cn/#/interface?packageId=207&apiId=f2504b377ed84edf98e5727a324be179
Intercepts API: /api/info/p_info3125t
"""

from datetime import datetime
from typing import Dict

from backend.adapters.base import DataSourceAdapter
from backend.models.announcement import Announcement
from backend.utils.logger import logger

# API response record structure (p_info3125t):
#   TEXTID    - 公告ID / 正文ID
#   RECID     - 记录ID / 主体ID
#   SECCODE   - 证券代码
#   SECNAME   - 证券简称
#   F001D     - 公告日期
#   F002V     - 公告标题
#   F003V     - 公告地址 (PDF URL)
#   F004V     - 公告格式
#   F005N     - 公告大小
#   F006V     - 公告类型编码
#   F007V     - 证券类别编码
#   F008V     - 证券类别
#   F009V     - 证券市场编码
#   F010V     - 证券市场
#   F011V     - 公告大类编码
#   MEMO      - 备注 (e.g. "再融资申报稿", "重大资产重组")
#   RECTIME   - 录入时间

# Map MEMO field or F011V to announcement type
MEMO_TYPE_MAPPING = {
    "再融资": "refinancing",
    "重大资产重组": "reorganization",
    "转板": "board_transfer",
}

# F011V (公告大类编码) mapping
CATEGORY_TYPE_MAPPING = {
    "3001": "refinancing",       # 再融资
    "3002": "reorganization",    # 重大资产重组
    "3003": "board_transfer",    # 转板
}


class RefinancingAdapter(DataSourceAdapter):
    """Adapter for scraping refinancing/reorganization announcements."""

    def get_field_mapping(self) -> Dict[str, str]:
        """Map page input fields to parameter names.

        Refinancing page has 8 inputs (a0-a7):
          a0 = scode (股票代码)
          a1 = sdate (开始查询时间)
          a2 = edate (结束查询时间)
          a3-a7 = other optional params
        """
        return {
            "#a0": "scode",
            "#a1": "sdate",
            "#a2": "edate",
        }

    def transform(self, raw_data: dict) -> Announcement:
        """Transform a raw API record into an Announcement object.

        Args:
            raw_data: Single record dict from p_info3125t API response.

        Returns:
            Announcement object.
        """
        raw_date = raw_data.get("F001D", "")
        publish_date = raw_date[:10] if len(raw_date) >= 10 else raw_date

        # Determine announcement type from MEMO or F011V
        announcement_type = self._determine_type(raw_data)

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
                "category_code": raw_data.get("F006V"),
                "major_category_code": raw_data.get("F011V"),
                "memo": raw_data.get("MEMO"),
                "market": raw_data.get("F010V"),
                "security_type": raw_data.get("F008V"),
                "file_size_kb": raw_data.get("F005N"),
                "file_format": raw_data.get("F004V"),
                "record_time": raw_data.get("RECTIME"),
            },
        )

    def _determine_type(self, raw_data: dict) -> str:
        """Determine announcement type from MEMO or F011V fields.

        Priority: MEMO text > F011V code > default 'other'.
        """
        # Try MEMO field first (more descriptive)
        memo = raw_data.get("MEMO", "") or ""
        for keyword, ann_type in MEMO_TYPE_MAPPING.items():
            if keyword in memo:
                return ann_type

        # Fallback to F011V code
        f011v = raw_data.get("F011V", "") or ""
        if f011v in CATEGORY_TYPE_MAPPING:
            return CATEGORY_TYPE_MAPPING[f011v]

        return "other"
