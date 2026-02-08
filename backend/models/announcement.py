"""Announcement data model."""

from datetime import datetime
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field, field_validator


ANNOUNCEMENT_TYPES = [
    "refinancing",
    "reorganization",
    "board_transfer",
    "general",
    "financial_report",
    "other",
]

SOURCE_TYPES = ["refinancing", "listing"]


class Announcement(BaseModel):
    """Represents a single stock announcement record from cninfo."""

    id: str = Field(..., description="唯一标识符")
    title: str = Field(..., min_length=1, max_length=500, description="公告标题")
    stock_code: str = Field(..., pattern=r"^\d{6}$", description="股票代码")
    stock_name: Optional[str] = Field(None, description="股票名称")
    publish_date: str = Field(
        ..., pattern=r"^\d{4}-\d{2}-\d{2}$", description="发布日期"
    )
    announcement_type: str = Field(..., description="公告类型")
    pdf_url: str = Field(..., pattern=r"^https?://.*", description="PDF下载链接")
    source_type: str = Field(..., description="数据源类型")
    fetch_time: str = Field(
        default_factory=lambda: datetime.utcnow().isoformat(),
        description="获取时间",
    )
    metadata: Optional[Dict[str, Any]] = Field(
        default_factory=dict, description="扩展元数据"
    )

    @field_validator("publish_date")
    @classmethod
    def validate_publish_date(cls, v: str) -> str:
        date = datetime.fromisoformat(v)
        if date > datetime.now():
            raise ValueError("发布日期不能是未来日期")
        return v

    @field_validator("announcement_type")
    @classmethod
    def validate_announcement_type(cls, v: str) -> str:
        if v not in ANNOUNCEMENT_TYPES:
            raise ValueError(f"不支持的公告类型: {v}")
        return v

    @field_validator("source_type")
    @classmethod
    def validate_source_type(cls, v: str) -> str:
        if v not in SOURCE_TYPES:
            raise ValueError(f"不支持的数据源类型: {v}")
        return v
