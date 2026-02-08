"""Export request model."""

from typing import Optional

from pydantic import BaseModel, Field, field_validator


class ExportRequest(BaseModel):
    """Represents a request to export query results."""

    query_result_id: str = Field(..., description="查询结果ID")
    format: str = Field(default="csv", description="导出格式")
    filename: Optional[str] = Field(None, description="自定义文件名")

    @field_validator("format")
    @classmethod
    def validate_format(cls, v: str) -> str:
        if v not in ["csv", "excel", "json"]:
            raise ValueError(f"不支持的导出格式: {v}")
        return v
