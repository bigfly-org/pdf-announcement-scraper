# Data Model: PDF公告数据采集与展示系统

**Date**: 2026年2月8日  
**Feature**: [spec.md](./spec.md) | [plan.md](./plan.md) | [research.md](./research.md)

## Overview

本文档定义系统核心数据实体的结构、验证规则和关系。所有模型遵循以下原则：

- **类型安全**: 使用 Python Pydantic 模型确保运行时类型检查
- **不变性**: 公告数据一旦获取不应修改
- **可序列化**: 所有实体支持 JSON 序列化/反序列化
- **业务语义**: 字段命名反映业务含义，非技术实现

---

## Entity 1: Announcement（公告）

### Description

代表从巨潮资讯获取的单条股票公告记录。这是系统的核心数据单元，所有查询、展示、导出功能都基于此实体。

### Schema

| 字段名 | 类型 | 必填 | 描述 | 示例值 |
|--------|------|------|------|--------|
| `id` | string | 是 | 唯一标识符（生成规则见下） | "refinancing_20240115_000001_001" |
| `title` | string | 是 | 公告标题 | "平安银行关于重大资产重组的公告" |
| `stock_code` | string | 是 | 股票代码（6位数字） | "000001" |
| `stock_name` | string | 否 | 股票名称 | "平安银行" |
| `publish_date` | string | 是 | 发布日期（ISO 8601） | "2024-01-15" |
| `announcement_type` | string | 是 | 公告类型（枚举值） | "重大资产重组" |
| `pdf_url` | string | 是 | PDF 文件下载链接 | "http://static.cninfo.com.cn/finalpage/2024-01-15/xxx.pdf" |
| `source_type` | string | 是 | 数据源标识（枚举值） | "refinancing" 或 "listing" |
| `fetch_time` | string | 是 | 数据获取时间戳（ISO 8601） | "2026-02-08T14:30:00Z" |
| `metadata` | object | 否 | 扩展元数据（预留字段） | {"market": "深市", "industry": "金融"} |

### ID Generation Rule

```python
"{source_type}_{publish_date_yyyymmdd}_{stock_code}_{sequence}"
```

- `source_type`: 数据源类型（refinancing, listing）
- `publish_date_yyyymmdd`: 发布日期（去掉连字符）
- `stock_code`: 股票代码
- `sequence`: 当天该股票的公告序号（3位，从001开始）

**示例**: `refinancing_20240115_000001_001`

### Validation Rules

| 规则 | 验证逻辑 | 错误提示 |
|------|---------|---------|
| **股票代码格式** | 必须为6位数字，正则 `^\d{6}$` | "股票代码必须为6位数字" |
| **日期范围** | `publish_date` 不能晚于当前日期 | "发布日期不能是未来日期" |
| **URL 格式** | `pdf_url` 必须以 http:// 或 https:// 开头 | "PDF链接格式无效" |
| **枚举值** | `announcement_type` 必须在预定义列表中 | "不支持的公告类型" |
| **枚举值** | `source_type` 必须为 "refinancing" 或 "listing" | "不支持的数据源类型" |
| **必填字段** | `title`, `stock_code`, `publish_date`, `pdf_url`, `source_type` 不能为空 | "字段XXX不能为空" |

### Announcement Type Enumeration

| 值 | 描述 | 对应数据源 |
|----|------|-----------|
| `"refinancing"` | 再融资公告 | 再融资公告源 |
| `"reorganization"` | 重大资产重组 | 再融资公告源 |
| `"board_transfer"` | 转板公告 | 再融资公告源 |
| `"general"` | 一般上市公司公告 | 上市公司公告源 |
| `"financial_report"` | 财务报告 | 上市公司公告源 |
| `"other"` | 其他类型 | 通用 |

### Pydantic Model Example

```python
from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional, Dict, Any

class Announcement(BaseModel):
    id: str = Field(..., description="唯一标识符")
    title: str = Field(..., min_length=1, max_length=500, description="公告标题")
    stock_code: str = Field(..., regex=r"^\d{6}$", description="股票代码")
    stock_name: Optional[str] = Field(None, description="股票名称")
    publish_date: str = Field(..., regex=r"^\d{4}-\d{2}-\d{2}$", description="发布日期")
    announcement_type: str = Field(..., description="公告类型")
    pdf_url: str = Field(..., regex=r"^https?://.*", description="PDF下载链接")
    source_type: str = Field(..., description="数据源类型")
    fetch_time: str = Field(default_factory=lambda: datetime.utcnow().isoformat(), description="获取时间")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="扩展元数据")
    
    @validator('publish_date')
    def validate_publish_date(cls, v):
        date = datetime.fromisoformat(v)
        if date > datetime.now():
            raise ValueError("发布日期不能是未来日期")
        return v
    
    @validator('announcement_type')
    def validate_announcement_type(cls, v):
        allowed = ["refinancing", "reorganization", "board_transfer", "general", "financial_report", "other"]
        if v not in allowed:
            raise ValueError(f"不支持的公告类型: {v}")
        return v
    
    @validator('source_type')
    def validate_source_type(cls, v):
        if v not in ["refinancing", "listing"]:
            raise ValueError(f"不支持的数据源类型: {v}")
        return v
```

### Relationships

- **无直接关系**: Announcement 是独立实体
- **聚合关系**: 被 `QueryResult` 聚合（一对多）

---

## Entity 2: QueryRequest（查询请求）

### Description

代表用户发起的一次查询操作，包含所有必需的查询参数。系统根据此模型验证用户输入并构造 API 请求。

### Schema

| 字段名 | 类型 | 必填 | 描述 | 示例值 |
|--------|------|------|------|--------|
| `stock_codes` | array[string] | 是 | 股票代码列表（支持批量） | ["000001", "600000"] |
| `start_date` | string | 是 | 查询开始日期（YYYY-MM-DD） | "2024-01-01" |
| `end_date` | string | 是 | 查询结束日期（YYYY-MM-DD） | "2024-12-31" |
| `source_type` | string | 是 | 数据源类型（refinancing/listing） | "refinancing" |
| `page` | integer | 否 | 页码（预留，分页功能） | 1 |
| `page_size` | integer | 否 | 每页数量（预留） | 50 |

### Validation Rules

| 规则 | 验证逻辑 | 错误提示 |
|------|---------|---------|
| **股票代码列表** | 每个元素必须为6位数字，列表长度 1-10 | "股票代码格式错误或数量超限" |
| **日期格式** | 符合 YYYY-MM-DD 格式 | "日期格式必须为 YYYY-MM-DD" |
| **日期范围逻辑** | `start_date` <= `end_date` | "开始日期不能晚于结束日期" |
| **日期范围限制** | 时间跨度不超过 5 年（1825 天） | "查询范围不能超过5年" |
| **数据源类型** | 必须为 "refinancing" 或 "listing" | "不支持的数据源类型" |
| **分页参数** | page >= 1, page_size 在 10-100 之间 | "分页参数无效" |

### Pydantic Model Example

```python
from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import List

class QueryRequest(BaseModel):
    stock_codes: List[str] = Field(..., min_items=1, max_items=10, description="股票代码列表")
    start_date: str = Field(..., regex=r"^\d{4}-\d{2}-\d{2}$", description="开始日期")
    end_date: str = Field(..., regex=r"^\d{4}-\d{2}-\d{2}$", description="结束日期")
    source_type: str = Field(..., description="数据源类型")
    page: int = Field(default=1, ge=1, description="页码")
    page_size: int = Field(default=50, ge=10, le=100, description="每页数量")
    
    @validator('stock_codes', each_item=True)
    def validate_stock_code(cls, v):
        import re
        if not re.match(r"^\d{6}$", v):
            raise ValueError(f"无效的股票代码: {v}")
        return v
    
    @validator('end_date')
    def validate_date_range(cls, v, values):
        start = datetime.fromisoformat(values['start_date'])
        end = datetime.fromisoformat(v)
        if end < start:
            raise ValueError("结束日期不能早于开始日期")
        if (end - start).days > 1825:  # 5年
            raise ValueError("查询范围不能超过5年")
        return v
    
    @validator('source_type')
    def validate_source_type(cls, v):
        if v not in ["refinancing", "listing"]:
            raise ValueError(f"不支持的数据源类型: {v}")
        return v
```

### Relationships

- **一对一关系**: 一个 QueryRequest 对应一个 QueryResult

---

## Entity 3: QueryResult（查询结果集）

### Description

封装一次查询的完整结果，包括公告列表、元数据和查询状态。前端根据此模型渲染结果表格和状态提示。

### Schema

| 字段名 | 类型 | 必填 | 描述 | 示例值 |
|--------|------|------|------|--------|
| `announcements` | array[Announcement] | 是 | 公告列表 | [...] |
| `total_count` | integer | 是 | 总数量（实际返回数量） | 25 |
| `query_params` | QueryRequest | 是 | 查询参数引用 | {...} |
| `status` | string | 是 | 查询状态（枚举值） | "success" |
| `error_message` | string | 否 | 错误信息（status=error 时必填） | "数据源不可用" |
| `query_time_ms` | integer | 是 | 查询耗时（毫秒） | 3456 |
| `timestamp` | string | 是 | 结果生成时间（ISO 8601） | "2026-02-08T14:35:00Z" |

### Status Enumeration

| 值 | 描述 | 前端处理 |
|----|------|---------|
| `"success"` | 查询成功 | 显示结果列表 |
| `"partial_success"` | 部分成功（部分股票代码查询失败） | 显示结果 + 警告提示 |
| `"error"` | 查询失败 | 显示错误信息，隐藏结果表格 |
| `"no_data"` | 查询成功但无数据 | 显示"未找到相关公告" |

### Pydantic Model Example

```python
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class QueryResult(BaseModel):
    announcements: List[Announcement] = Field(default_factory=list, description="公告列表")
    total_count: int = Field(..., ge=0, description="总数量")
    query_params: QueryRequest = Field(..., description="查询参数")
    status: str = Field(..., description="查询状态")
    error_message: Optional[str] = Field(None, description="错误信息")
    query_time_ms: int = Field(..., ge=0, description="查询耗时（毫秒）")
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat(), description="结果生成时间")
    
    @validator('status')
    def validate_status(cls, v):
        if v not in ["success", "partial_success", "error", "no_data"]:
            raise ValueError(f"无效的状态: {v}")
        return v
    
    @validator('error_message')
    def validate_error_message(cls, v, values):
        if values.get('status') == 'error' and not v:
            raise ValueError("状态为error时必须提供error_message")
        return v
```

### Relationships

- **聚合关系**: 包含多个 `Announcement` 对象
- **关联关系**: 引用一个 `QueryRequest` 对象

---

## Entity 4: DataSource（数据源配置）

### Description

定义不同公告源的配置信息，包括 API endpoint、参数映射规则等。此实体主要用于系统配置，前端无需感知。

### Schema

| 字段名 | 类型 | 必填 | 描述 | 示例值 |
|--------|------|------|------|--------|
| `id` | string | 是 | 数据源唯一标识 | "refinancing" |
| `name` | string | 是 | 数据源显示名称 | "再融资/重组/转板公告" |
| `api_url` | string | 是 | API 基础 URL | "https://webapi.cninfo.com.cn/api/..." |
| `api_id` | string | 是 | 巨潮 API ID | "f2504b377ed84edf98e5727a324be179" |
| `enabled` | boolean | 是 | 是否启用 | true |
| `rate_limit` | object | 是 | 请求频率限制 | {"min_delay": 1, "max_delay": 2} |
| `param_mapping` | object | 是 | 参数映射规则 | {"stock_code": "scode", ...} |

### Example Configuration

```python
DATA_SOURCES = {
    "refinancing": DataSource(
        id="refinancing",
        name="再融资/重大资产重组/转板PDF公告",
        api_url="https://webapi.cninfo.com.cn/api/sysapi/p_sysapi1090",
        api_id="f2504b377ed84edf98e5727a324be179",
        enabled=True,
        rate_limit={"min_delay": 1, "max_delay": 2},
        param_mapping={"stock_code": "scode", "start_date": "sdate", "end_date": "edate"}
    ),
    "listing": DataSource(
        id="listing",
        name="深沪北上市公司PDF公告",
        api_url="https://webapi.cninfo.com.cn/api/sysapi/p_sysapi1090",
        api_id="341141e24b3e413a9ef12d60675e21e2",
        enabled=True,
        rate_limit={"min_delay": 1, "max_delay": 2},
        param_mapping={"stock_code": "scode", "start_date": "sdate", "end_date": "edate"}
    )
}
```

### Validation Rules

- `api_url` 必须为有效 URL
- `rate_limit.min_delay` <= `rate_limit.max_delay`
- `param_mapping` 必须包含 "stock_code", "start_date", "end_date" 三个键

---

## Entity 5: ExportRequest（导出请求）

### Description

用户导出查询结果时的请求模型，指定导出格式和文件名。

### Schema

| 字段名 | 类型 | 必填 | 描述 | 示例值 |
|--------|------|------|------|--------|
| `query_result_id` | string | 是 | 关联的查询结果ID（从缓存文件路径生成） | "query_20260208_143000_000001" |
| `format` | string | 是 | 导出格式（枚举值） | "csv" |
| `filename` | string | 否 | 自定义文件名（不含扩展名） | "公告查询结果_000001_20240101至20241231" |

### Format Enumeration

| 值 | 描述 | 实现优先级 |
|----|------|-----------|
| `"csv"` | CSV 格式（UTF-8 BOM） | P1（MVP） |
| `"excel"` | Excel 格式（.xlsx） | P2（可选） |
| `"json"` | JSON 格式 | P3（技术用户） |

### Pydantic Model Example

```python
class ExportRequest(BaseModel):
    query_result_id: str = Field(..., description="查询结果ID")
    format: str = Field(default="csv", description="导出格式")
    filename: Optional[str] = Field(None, description="自定义文件名")
    
    @validator('format')
    def validate_format(cls, v):
        if v not in ["csv", "excel", "json"]:
            raise ValueError(f"不支持的导出格式: {v}")
        return v
```

---

## Data Flow Diagram

```
┌─────────────┐
│ 前端用户输入  │
└──────┬──────┘
       │ QueryRequest
       ▼
┌─────────────────┐
│  API 服务层      │
│  - 验证请求      │
│  - 调用数据源    │
└──────┬──────────┘
       │ HTTP Request (scode, sdate, edate)
       ▼
┌─────────────────┐
│  巨潮资讯 API    │
│  (外部服务)      │
└──────┬──────────┘
       │ JSON Response
       ▼
┌─────────────────┐
│  数据转换层      │
│  - 字段映射      │
│  - 生成 ID       │
│  - 验证数据      │
└──────┬──────────┘
       │ List[Announcement]
       ▼
┌─────────────────┐
│  QueryResult    │
│  - 聚合结果      │
│  - 添加元数据    │
└──────┬──────────┘
       │ JSON Response
       ▼
┌─────────────────┐
│  前端展示        │
│  - 渲染表格      │
│  - 导出功能      │
└─────────────────┘
```

---

## State Transitions

### QueryResult Status Lifecycle

```
         [查询开始]
             │
             ▼
      ┌─────────────┐
      │  processing │  (前端显示加载状态)
      └──────┬──────┘
             │
        ┌────┴────┬──────────┬─────────┐
        ▼         ▼          ▼         ▼
    success  partial_   no_data    error
             success
        │         │          │         │
        └─────────┴──────────┴─────────┘
                     │
                     ▼
            [查询结束，返回结果]
```

---

## Data Persistence Strategy

### File Cache

**存储路径**: `data/cache/query_{timestamp}_{stock_codes}.json`

**示例文件名**: `query_20260208_143000_000001.json`

**文件内容结构**:
```json
{
  "announcements": [...],
  "total_count": 25,
  "query_params": {...},
  "status": "success",
  "query_time_ms": 3456,
  "timestamp": "2026-02-08T14:35:00Z"
}
```

**生命周期**: 7 天自动清理

### SQLite Schema (可选，Phase 2)

```sql
CREATE TABLE query_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_codes TEXT NOT NULL,         -- JSON 数组字符串
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    source_type TEXT NOT NULL,
    result_count INTEGER DEFAULT 0,
    status TEXT NOT NULL,              -- success/error/...
    query_time_ms INTEGER,
    query_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    result_file_path TEXT              -- 关联的缓存文件路径
);

CREATE INDEX idx_query_history_timestamp ON query_history(query_timestamp);
CREATE INDEX idx_query_history_stock_codes ON query_history(stock_codes);
```

---

## Extensibility Points

### 1. 新增公告类型

在 `Announcement.announcement_type` 枚举中添加新值，前端无需修改（动态从后端获取枚举列表）。

### 2. 新增数据源

在 `DATA_SOURCES` 配置中添加新的 `DataSource` 对象，实现对应的适配器方法。

### 3. 自定义字段

使用 `Announcement.metadata` 字段存储特定数据源的额外信息，避免频繁修改核心 Schema。

### 4. 多语言支持

在数据模型中添加 `i18n` 字段映射，支持标题和类型的多语言翻译：

```python
metadata: {
    "i18n": {
        "en": {"title": "Restructuring Announcement"},
        "zh": {"title": "重组公告"}
    }
}
```

---

## Summary

本数据模型设计遵循以下原则：

1. **类型安全**: 使用 Pydantic 确保运行时验证
2. **业务导向**: 字段命名反映业务语义
3. **可扩展**: 通过枚举和元数据字段支持功能扩展
4. **一致性**: 所有时间使用 ISO 8601 格式
5. **验证全面**: 从前端到后端的多层验证

所有模型可直接用于 FastAPI 的请求体和响应体定义，确保 API 的类型安全和自动文档生成。
