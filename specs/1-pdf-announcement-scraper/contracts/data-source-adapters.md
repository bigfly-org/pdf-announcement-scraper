# Data Source Adapters Interface

**Date**: 2026年2月8日  
**Feature**: [spec.md](../spec.md) | [data-model.md](../data-model.md)

## Overview

数据源适配器（Data Source Adapter）是系统与外部数据源（如巨潮资讯 API）之间的抽象层。每个适配器负责：

1. **请求构造**: 将标准查询参数转换为特定数据源的请求格式
2. **数据提取**: 从响应中提取公告数据
3. **数据转换**: 将原始数据映射为系统标准的 `Announcement` 模型
4. **错误处理**: 统一处理网络错误、解析错误和业务错误

通过适配器模式，系统可以灵活支持多种数据源，无需修改核心业务逻辑。

---

## Interface Definition

### Abstract Base Class: `DataSourceAdapter`

所有数据源适配器必须实现以下接口：

```python
from abc import ABC, abstractmethod
from typing import List, Optional
from datetime import datetime

class DataSourceAdapter(ABC):
    """数据源适配器抽象基类"""
    
    def __init__(self, config: DataSourceConfig):
        """
        初始化适配器
        
        Args:
            config: 数据源配置对象（包含 API URL、认证信息等）
        """
        self.config = config
    
    @abstractmethod
    async def fetch(
        self,
        stock_code: str,
        start_date: str,
        end_date: str
    ) -> List[Announcement]:
        """
        从数据源获取公告数据（核心方法）
        
        Args:
            stock_code: 股票代码（6位数字）
            start_date: 开始日期（YYYY-MM-DD）
            end_date: 结束日期（YYYY-MM-DD）
        
        Returns:
            公告列表（List[Announcement]）
        
        Raises:
            NetworkError: 网络请求失败（连接超时、DNS解析失败等）
            ParseError: 响应解析失败（JSON格式错误、缺少必需字段等）
            ValidationError: 数据验证失败（股票代码格式错误、日期范围无效等）
            DataSourceUnavailableError: 数据源不可用（HTTP 503、API限流等）
        """
        pass
    
    @abstractmethod
    def validate_response(self, response: dict) -> bool:
        """
        验证响应数据的完整性和正确性
        
        Args:
            response: API 原始响应（已解析为字典）
        
        Returns:
            验证通过返回 True，否则返回 False
        """
        pass
    
    @abstractmethod
    def transform(self, raw_data: dict) -> Announcement:
        """
        将原始数据转换为标准 Announcement 对象
        
        Args:
            raw_data: 单条公告的原始数据（字典）
        
        Returns:
            标准的 Announcement 对象
        """
        pass
    
    def generate_announcement_id(
        self,
        stock_code: str,
        publish_date: str,
        sequence: int
    ) -> str:
        """
        生成公告唯一ID（可选重写）
        
        Args:
            stock_code: 股票代码
            publish_date: 发布日期（YYYY-MM-DD）
            sequence: 当天该股票的公告序号
        
        Returns:
            ID字符串，格式：{source_type}_{yyyymmdd}_{stock_code}_{seq}
        """
        date_str = publish_date.replace("-", "")
        seq_str = f"{sequence:03d}"
        return f"{self.config.id}_{date_str}_{stock_code}_{seq_str}"
```

---

## Adapter Implementations

### 1. RefinancingAdapter（再融资公告适配器）

**数据源**: 巨潮资讯 - 再融资/重大资产重组/转板PDF公告  
**API ID**: `f2504b377ed84edf98e5727a324be179`

#### Implementation Outline

```python
from adapters.base import DataSourceAdapter
from models.announcement import Announcement
from exceptions import NetworkError, ParseError, ValidationError
import httpx
import asyncio
from typing import List

class RefinancingAdapter(DataSourceAdapter):
    """再融资公告适配器"""
    
    async def fetch(
        self,
        stock_code: str,
        start_date: str,
        end_date: str
    ) -> List[Announcement]:
        """
        获取再融资公告数据
        
        实现步骤:
        1. 构造请求参数（scode, sdate, edate）
        2. 发送 HTTP GET/POST 请求到巨潮 API
        3. 验证响应状态码和数据完整性
        4. 遍历响应中的 records 数组
        5. 对每条记录调用 transform() 转换为 Announcement
        6. 返回公告列表
        """
        # 1. 构造请求
        url = self.config.api_url
        params = {
            self.config.param_mapping["stock_code"]: stock_code,
            self.config.param_mapping["start_date"]: start_date,
            self.config.param_mapping["end_date"]: end_date
        }
        headers = self._get_random_headers()
        
        # 2. 发送请求（带重试）
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url, params=params, headers=headers)
                response.raise_for_status()
        except httpx.TimeoutException as e:
            raise NetworkError(f"请求超时: {e}")
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 503:
                raise DataSourceUnavailableError("数据源暂时不可用")
            raise NetworkError(f"HTTP错误: {e}")
        
        # 3. 解析响应
        try:
            data = response.json()
        except ValueError as e:
            raise ParseError(f"响应JSON解析失败: {e}")
        
        # 4. 验证响应
        if not self.validate_response(data):
            raise ParseError("响应数据格式不符合预期")
        
        # 5. 转换数据
        announcements = []
        records = data.get("data", {}).get("records", [])
        for idx, record in enumerate(records, start=1):
            try:
                announcement = self.transform(record)
                announcement.id = self.generate_announcement_id(
                    stock_code, announcement.publish_date, idx
                )
                announcements.append(announcement)
            except Exception as e:
                # 记录日志但不中断处理
                logger.warning(f"转换记录失败: {e}, 原始数据: {record}")
        
        # 6. 请求延迟（防止被封）
        await asyncio.sleep(random.uniform(
            self.config.rate_limit["min_delay"],
            self.config.rate_limit["max_delay"]
        ))
        
        return announcements
    
    def validate_response(self, response: dict) -> bool:
        """
        验证响应格式
        
        预期结构:
        {
            "code": 200,
            "message": "success",
            "data": {
                "records": [...],
                "totalRecordNum": 100
            }
        }
        """
        if "code" not in response or response["code"] != 200:
            return False
        if "data" not in response or "records" not in response["data"]:
            return False
        return True
    
    def transform(self, raw_data: dict) -> Announcement:
        """
        字段映射（基于实际API响应调整）
        
        预期原始数据格式:
        {
            "secCode": "000001",
            "secName": "平安银行",
            "announcementTitle": "关于重大资产重组的公告",
            "announcementTime": "2024-01-15 10:30:00",
            "adjunctUrl": "http://static.cninfo.com.cn/finalpage/xxx.pdf",
            "announcementType": "重大资产重组"
        }
        """
        publish_date = raw_data["announcementTime"][:10]  # 截取日期部分
        
        return Announcement(
            id="",  # 稍后由 generate_announcement_id() 生成
            title=raw_data["announcementTitle"],
            stock_code=raw_data["secCode"],
            stock_name=raw_data.get("secName"),
            publish_date=publish_date,
            announcement_type=self._map_announcement_type(raw_data.get("announcementType", "")),
            pdf_url=self._normalize_pdf_url(raw_data["adjunctUrl"]),
            source_type=self.config.id,
            fetch_time=datetime.utcnow().isoformat(),
            metadata={
                "original_type": raw_data.get("announcementType"),
                "fetched_from": "cninfo_api"
            }
        )
    
    def _map_announcement_type(self, raw_type: str) -> str:
        """
        映射原始公告类型到标准枚举值
        
        映射规则（根据实际数据调整）:
        - "再融资" -> "refinancing"
        - "重大资产重组" -> "reorganization"
        - "转板" -> "board_transfer"
        - 其他 -> "other"
        """
        type_mapping = {
            "再融资": "refinancing",
            "重大资产重组": "reorganization",
            "转板": "board_transfer"
        }
        return type_mapping.get(raw_type, "other")
    
    def _normalize_pdf_url(self, url: str) -> str:
        """
        标准化PDF URL（处理相对路径、协议等）
        
        示例:
        - 相对路径 "/finalpage/xxx.pdf" -> "http://static.cninfo.com.cn/finalpage/xxx.pdf"
        - 已有完整URL则直接返回
        """
        if url.startswith("http://") or url.startswith("https://"):
            return url
        return f"http://static.cninfo.com.cn{url}"
    
    def _get_random_headers(self) -> dict:
        """
        生成随机请求头（User-Agent轮换）
        """
        import random
        user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36...",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36..."
        ]
        return {
            "User-Agent": random.choice(user_agents),
            "Accept": "application/json",
            "Referer": "https://webapi.cninfo.com.cn/"
        }
```

---

### 2. ListingAdapter（上市公司公告适配器）

**数据源**: 巨潮资讯 - 深沪北上市公司PDF公告  
**API ID**: `341141e24b3e413a9ef12d60675e21e2`

#### Implementation Outline

```python
class ListingAdapter(DataSourceAdapter):
    """上市公司公告适配器"""
    
    async def fetch(
        self,
        stock_code: str,
        start_date: str,
        end_date: str
    ) -> List[Announcement]:
        """
        获取上市公司公告数据
        
        注意：实现逻辑与 RefinancingAdapter 大部分相同，
        主要差异在于：
        - API ID 不同
        - 公告类型映射规则可能不同
        - 响应字段名称可能有细微差异
        """
        # 实现逻辑同 RefinancingAdapter.fetch()
        # ...
    
    def validate_response(self, response: dict) -> bool:
        """验证响应（同 RefinancingAdapter）"""
        # ...
    
    def transform(self, raw_data: dict) -> Announcement:
        """
        字段映射（可能与 RefinancingAdapter 略有不同）
        
        如果字段名称完全一致，可以复用父类或工具函数
        """
        # ...
    
    def _map_announcement_type(self, raw_type: str) -> str:
        """
        上市公司公告的类型映射
        
        示例:
        - "年度报告" -> "financial_report"
        - "季度报告" -> "financial_report"
        - "一般公告" -> "general"
        """
        type_mapping = {
            "年度报告": "financial_report",
            "季度报告": "financial_report",
            "半年度报告": "financial_report",
            "一般公告": "general"
        }
        return type_mapping.get(raw_type, "other")
```

---

## Exception Hierarchy

### Custom Exception Classes

```python
class DataSourceError(Exception):
    """数据源相关错误的基类"""
    pass

class NetworkError(DataSourceError):
    """网络请求错误"""
    def __init__(self, message: str, original_exception: Optional[Exception] = None):
        super().__init__(message)
        self.original_exception = original_exception

class ParseError(DataSourceError):
    """响应解析错误"""
    pass

class ValidationError(DataSourceError):
    """数据验证错误"""
    pass

class DataSourceUnavailableError(DataSourceError):
    """数据源不可用"""
    pass
```

### Error Handling Strategy

| 错误类型 | 处理策略 | HTTP 状态码 | 用户提示 |
|---------|---------|-----------|---------|
| `NetworkError` | 重试3次（指数退避），仍失败则返回错误 | 503 | "网络连接失败，请稍后重试" |
| `ParseError` | 记录错误日志，返回错误 | 500 | "数据解析失败，请联系管理员" |
| `ValidationError` | 返回详细的验证错误信息 | 400 | "请求参数错误: {detail}" |
| `DataSourceUnavailableError` | 不重试，直接返回错误 | 503 | "数据源暂时不可用，请稍后重试" |

---

## Adapter Factory

### AdapterFactory Class

```python
from typing import Dict, Type

class AdapterFactory:
    """适配器工厂，根据数据源类型创建适配器实例"""
    
    _adapters: Dict[str, Type[DataSourceAdapter]] = {}
    
    @classmethod
    def register(cls, source_type: str, adapter_class: Type[DataSourceAdapter]):
        """注册适配器类"""
        cls._adapters[source_type] = adapter_class
    
    @classmethod
    def create(cls, source_type: str, config: DataSourceConfig) -> DataSourceAdapter:
        """
        创建适配器实例
        
        Args:
            source_type: 数据源类型（如 "refinancing", "listing"）
            config: 数据源配置
        
        Returns:
            对应的适配器实例
        
        Raises:
            ValueError: 不支持的数据源类型
        """
        adapter_class = cls._adapters.get(source_type)
        if not adapter_class:
            raise ValueError(f"不支持的数据源类型: {source_type}")
        return adapter_class(config)

# 注册适配器
AdapterFactory.register("refinancing", RefinancingAdapter)
AdapterFactory.register("listing", ListingAdapter)
```

### Usage Example

```python
# 在 API 服务层使用
from adapters.factory import AdapterFactory
from config.data_sources import DATA_SOURCES

async def query_announcements(request: QueryRequest) -> List[Announcement]:
    """查询公告业务逻辑"""
    config = DATA_SOURCES[request.source_type]
    adapter = AdapterFactory.create(request.source_type, config)
    
    all_announcements = []
    for stock_code in request.stock_codes:
        try:
            announcements = await adapter.fetch(
                stock_code,
                request.start_date,
                request.end_date
            )
            all_announcements.extend(announcements)
        except DataSourceError as e:
            logger.error(f"获取股票 {stock_code} 公告失败: {e}")
            # 根据策略决定是否继续处理其他股票
    
    return all_announcements
```

---

## Testing Strategy

### Unit Tests

测试每个适配器的核心方法：

```python
import pytest
from unittest.mock import AsyncMock, patch
from adapters.refinancing import RefinancingAdapter
from models.announcement import Announcement

@pytest.fixture
def adapter():
    config = DataSourceConfig(
        id="refinancing",
        api_url="https://test.api",
        # ...
    )
    return RefinancingAdapter(config)

@pytest.mark.asyncio
async def test_fetch_success(adapter):
    """测试正常获取数据"""
    with patch("httpx.AsyncClient.get") as mock_get:
        mock_response = AsyncMock()
        mock_response.json.return_value = {
            "code": 200,
            "data": {
                "records": [
                    {
                        "secCode": "000001",
                        "announcementTitle": "测试公告",
                        "announcementTime": "2024-01-15 10:00:00",
                        "adjunctUrl": "http://xxx.pdf"
                    }
                ]
            }
        }
        mock_get.return_value = mock_response
        
        results = await adapter.fetch("000001", "2024-01-01", "2024-01-31")
        assert len(results) == 1
        assert results[0].title == "测试公告"

def test_validate_response(adapter):
    """测试响应验证"""
    valid_response = {"code": 200, "data": {"records": []}}
    assert adapter.validate_response(valid_response) == True
    
    invalid_response = {"code": 500}
    assert adapter.validate_response(invalid_response) == False

def test_transform(adapter):
    """测试数据转换"""
    raw_data = {
        "secCode": "000001",
        "secName": "平安银行",
        "announcementTitle": "测试公告",
        "announcementTime": "2024-01-15 10:00:00",
        "adjunctUrl": "/finalpage/xxx.pdf",
        "announcementType": "重大资产重组"
    }
    announcement = adapter.transform(raw_data)
    assert announcement.stock_code == "000001"
    assert announcement.announcement_type == "reorganization"
    assert announcement.pdf_url.startswith("http://")
```

### Integration Tests

使用 Scrapy Contracts 测试整个流程：

```python
class CninfoSpider(scrapy.Spider):
    """基于适配器的 Scrapy 爬虫（用于契约测试）"""
    
    def parse(self, response):
        """
        @url https://webapi.cninfo.com.cn/api/sysapi/p_sysapi1090?scode=000001&sdate=2024-01-01&edate=2024-01-31
        @returns items 1 100
        @scrapes stock_code title publish_date pdf_url
        """
        adapter = AdapterFactory.create("refinancing", config)
        data = json.loads(response.text)
        
        for record in data.get("data", {}).get("records", []):
            announcement = adapter.transform(record)
            yield {
                "stock_code": announcement.stock_code,
                "title": announcement.title,
                "publish_date": announcement.publish_date,
                "pdf_url": announcement.pdf_url
            }
```

---

## Extensibility: Adding New Adapters

### Step-by-Step Guide

1. **创建适配器类**: 继承 `DataSourceAdapter` 并实现必需方法

```python
class NewSourceAdapter(DataSourceAdapter):
    async def fetch(...):
        # 实现获取逻辑
        pass
    
    def validate_response(...):
        # 实现验证逻辑
        pass
    
    def transform(...):
        # 实现转换逻辑
        pass
```

2. **配置数据源**: 在 `config/data_sources.py` 中添加配置

```python
DATA_SOURCES["new_source"] = DataSourceConfig(
    id="new_source",
    name="新数据源",
    api_url="https://new-api.com",
    # ...
)
```

3. **注册适配器**: 在 `adapters/__init__.py` 中注册

```python
from adapters.new_source import NewSourceAdapter
AdapterFactory.register("new_source", NewSourceAdapter)
```

4. **更新前端**: 前端通过 `/api/v1/sources` 自动获取新数据源，无需修改代码

---

## Summary

数据源适配器接口设计遵循以下原则：

1. **统一抽象**: 所有数据源通过统一接口访问，降低耦合
2. **易于扩展**: 新增数据源只需实现适配器，无需修改核心逻辑
3. **错误隔离**: 自定义异常体系，便于精细化错误处理
4. **可测试性**: 每个方法职责单一，易于单元测试
5. **性能优化**: 异步请求、请求延迟、User-Agent轮换等策略内置

通过适配器模式，系统具备良好的可维护性和扩展性，能够快速支持新的公告数据源。
