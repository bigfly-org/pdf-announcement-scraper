"""Query request and result models."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator, model_validator

from backend.models.announcement import Announcement

QUERY_STATUSES = ["success", "partial_success", "error", "no_data"]


class QueryRequest(BaseModel):
    """Represents a user query for announcements."""

    stock_codes: List[str] = Field(
        ..., min_length=1, max_length=10, description="股票代码列表"
    )
    start_date: str = Field(
        ..., pattern=r"^\d{4}-\d{2}-\d{2}$", description="开始日期"
    )
    end_date: str = Field(
        ..., pattern=r"^\d{4}-\d{2}-\d{2}$", description="结束日期"
    )
    source_type: str = Field(..., description="数据源类型")
    page: int = Field(default=1, ge=1, description="页码")
    page_size: int = Field(default=50, ge=10, le=100, description="每页数量")

    @field_validator("stock_codes")
    @classmethod
    def validate_stock_codes(cls, v: List[str]) -> List[str]:
        import re

        for code in v:
            if not re.match(r"^\d{6}$", code):
                raise ValueError(f"无效的股票代码: {code}")
        return v

    @field_validator("source_type")
    @classmethod
    def validate_source_type(cls, v: str) -> str:
        if v not in ["refinancing", "listing"]:
            raise ValueError(f"不支持的数据源类型: {v}")
        return v

    @model_validator(mode="after")
    def validate_date_range(self) -> "QueryRequest":
        start = datetime.fromisoformat(self.start_date)
        end = datetime.fromisoformat(self.end_date)
        if end < start:
            raise ValueError("结束日期不能早于开始日期")
        if (end - start).days > 1825:
            raise ValueError("查询范围不能超过5年")
        return self


class QueryResult(BaseModel):
    """Wraps the result of an announcement query."""

    announcements: List[Announcement] = Field(
        default_factory=list, description="公告列表"
    )
    total_count: int = Field(..., ge=0, description="总数量")
    query_params: QueryRequest = Field(..., description="查询参数")
    status: str = Field(..., description="查询状态")
    error_message: Optional[str] = Field(None, description="错误信息")
    query_time_ms: int = Field(..., ge=0, description="查询耗时（毫秒）")
    timestamp: str = Field(
        default_factory=lambda: datetime.utcnow().isoformat(),
        description="结果生成时间",
    )
    query_result_id: Optional[str] = Field(None, description="查询结果缓存ID")

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: str) -> str:
        if v not in QUERY_STATUSES:
            raise ValueError(f"无效的状态: {v}")
        return v

    @model_validator(mode="after")
    def validate_error_message(self) -> "QueryResult":
        if self.status == "error" and not self.error_message:
            raise ValueError("状态为error时必须提供error_message")
        return self
