# Web聚潮 (webjuchao) Development Guidelines

Auto-generated from feature specifications. Last updated: 2026-02-08

## Project Overview

Web聚潮是一个股票公告数据采集与展示系统，用于从巨潮资讯网获取PDF公告并提供交互式查询界面。

## Active Technologies

### Backend
- **Language/Version**: Python 3.11+
- **Web Framework**: FastAPI 0.109.0
- **Data Processing**: Pandas 2.1.4, Pydantic 2.5.3
- **HTTP Client**: httpx 0.26.0 (for API requests), Requests
- **Web Scraping**: Scrapy 2.11.0 (mainly for contract testing)
- **Server**: Uvicorn 0.27.0 (ASGI server)

### Frontend
- **Stack**: Pure HTML/CSS/JavaScript (no framework for MVP)
- **UI Library**: Bootstrap 5 (CDN)
- **HTTP Client**: Native Fetch API

### Data Storage
- **Primary**: File-based cache (JSON files in `data/cache/`)
- **Optional**: SQLite (for query history, Phase 2 feature)

### Testing
- **Framework**: pytest 7.4.3, pytest-asyncio 0.21.1, pytest-cov
- **Coverage**: pytest-cov for code coverage reports
- **Contract Testing**: Scrapy Contracts (`scrapy check`)

### Development Tools
- **Version Control**: Git
- **Package Manager**: pip
- **Environment**: Python venv or Conda

## Project Structure

```text
webjuchao/
├── .github/                      # GitHub 配置
│   ├── agents/                   # AI Agent 指令
│   │   └── copilot-instructions.md  # 本文件
│   └── prompts/                  # 提示词模板
│       ├── speckit.specify.prompt.md
│       └── speckit.plan.prompt.md
├── .specify/                     # Speckit 框架配置
│   ├── memory/
│   │   └── constitution.md       # 项目宪法（待定义）
│   ├── scripts/
│   │   └── bash/                # 脚本工具
│   └── templates/               # 文档模板
├── specs/                        # 功能规格文档
│   └── 1-pdf-announcement-scraper/
│       ├── spec.md              # 功能规格
│       ├── plan.md              # 实施计划
│       ├── research.md          # 技术研究
│       ├── data-model.md        # 数据模型
│       ├── quickstart.md        # 快速开始
│       ├── contracts/           # API 契约
│       │   ├── api-endpoints.yaml
│       │   └── data-source-adapters.md
│       ├── checklists/
│       │   └── requirements.md
│       └── context/
├── backend/                      # 后端代码
│   ├── api/                     # API 服务层
│   │   ├── app.py              # FastAPI 应用入口
│   │   ├── routes.py           # API 路由
│   │   ├── schemas.py          # Pydantic 数据模型
│   │   └── services.py         # 业务逻辑
│   ├── adapters/                # 数据源适配器
│   │   ├── base.py             # 抽象基类
│   │   ├── factory.py          # 适配器工厂
│   │   ├── refinancing.py      # 再融资公告适配器
│   │   └── listing.py          # 上市公司公告适配器
│   ├── scrapers/                # Scrapy 爬虫（用于契约测试）
│   │   ├── cninfo_spider.py
│   │   ├── middlewares.py
│   │   └── pipelines.py
│   ├── models/                  # 数据模型
│   │   ├── announcement.py
│   │   └── query.py
│   ├── utils/                   # 工具函数
│   │   ├── validators.py       # 输入验证
│   │   └── exporters.py        # 数据导出
│   ├── config/                  # 配置文件
│   │   ├── settings.py
│   │   └── data_sources.py
│   ├── tests/                   # 测试代码
│   │   ├── unit/               # 单元测试
│   │   ├── integration/        # 集成测试
│   │   └── contracts/          # 契约测试
│   ├── requirements.txt         # Python 依赖
│   ├── .env.example            # 环境变量模板
│   └── README.md
└── frontend/                     # 前端代码
    ├── index.html               # 主页
    ├── css/
    │   └── app.css             # 自定义样式
    └── js/
        ├── api.js              # API 调用封装
        └── app.js              # 应用逻辑

data/                            # 数据目录（不提交到 Git）
└── cache/                      # 查询结果缓存

logs/                            # 日志目录（不提交到 Git）
└── app.log
```

## Commands

### Backend Development

```bash
# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows

# 安装依赖
pip install -r backend/requirements.txt

# 启动开发服务器（热重载）
cd backend
uvicorn api.app:app --reload --host 0.0.0.0 --port 8000

# 启动生产服务器（多进程）
uvicorn api.app:app --host 0.0.0.0 --port 8000 --workers 4
```

### Testing

```bash
# 运行所有测试
cd backend
pytest

# 运行单元测试（带覆盖率）
pytest tests/unit -v --cov=backend --cov-report=html

# 运行集成测试
pytest tests/integration -v

# 运行 Scrapy 契约测试
scrapy check

# 查看覆盖率报告（生成 htmlcov/ 目录）
open htmlcov/index.html  # macOS
start htmlcov/index.html # Windows
```

### Frontend Development

```bash
# 使用 Python 内置 HTTP 服务器
cd frontend
python -m http.server 3000

# 访问 http://localhost:3000
```

### API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health Check: http://localhost:8000/api/v1/health

### Git Workflow

```bash
# 当前功能分支
git checkout 1-pdf-announcement-scraper

# 查看变更状态
git status

# 提交规范（使用 Conventional Commits）
git commit -m "feat(api): add announcement query endpoint"
git commit -m "fix(scraper): handle empty response gracefully"
git commit -m "docs(readme): update installation guide"
```

## Code Style

### Python (PEP 8 + Type Hints)

```python
# 使用类型注解
from typing import List, Optional

async def fetch_announcements(
    stock_code: str,
    start_date: str,
    end_date: str
) -> List[Announcement]:
    """
    获取股票公告
    
    Args:
        stock_code: 股票代码（6位数字）
        start_date: 开始日期（YYYY-MM-DD）
        end_date: 结束日期（YYYY-MM-DD）
    
    Returns:
        公告列表
    
    Raises:
        NetworkError: 网络请求失败
        ValidationError: 参数验证失败
    """
    pass

# 使用 Pydantic 模型验证
from pydantic import BaseModel, Field, validator

class QueryRequest(BaseModel):
    stock_codes: List[str] = Field(..., min_items=1, max_items=10)
    start_date: str = Field(..., regex=r"^\d{4}-\d{2}-\d{2}$")
    
    @validator('stock_codes', each_item=True)
    def validate_stock_code(cls, v):
        if not v.isdigit() or len(v) != 6:
            raise ValueError(f"无效的股票代码: {v}")
        return v

# 异步编程（FastAPI + httpx）
import httpx

async def fetch_data(url: str) -> dict:
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(url)
        response.raise_for_status()
        return response.json()

# 错误处理
try:
    data = await fetch_data(url)
except httpx.TimeoutException as e:
    logger.error(f"请求超时: {e}")
    raise NetworkError("连接超时，请稍后重试")
except Exception as e:
    logger.exception("未知错误")
    raise
```

### JavaScript (ES6+)

```javascript
// 使用 async/await
async function queryAnnouncements(params) {
    try {
        const response = await fetch('/api/v1/announcements/query', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(params)
        });
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('查询失败:', error);
        showError(error.message);
        throw error;
    }
}

// 使用解构赋值和默认参数
function renderResults({announcements = [], total_count = 0} = {}) {
    const tableBody = document.getElementById('results-body');
    tableBody.innerHTML = '';
    
    announcements.forEach(ann => {
        const row = createTableRow(ann);
        tableBody.appendChild(row);
    });
}

// 使用箭头函数和模板字符串
const createTableRow = (ann) => {
    return `
        <tr>
            <td>${ann.stock_code}</td>
            <td>${ann.title}</td>
            <td>${ann.publish_date}</td>
            <td><a href="${ann.pdf_url}" target="_blank">查看PDF</a></td>
        </tr>
    `;
};
```

## Architecture Principles

### Backend Design

1. **Adapter Pattern**: 所有数据源通过统一的 `DataSourceAdapter` 接口访问
2. **Separation of Concerns**: API 层、业务逻辑层、数据访问层分离
3. **Dependency Injection**: 使用 FastAPI 的依赖注入系统
4. **Async First**: 所有 I/O 操作使用 async/await
5. **Explicit Error Handling**: 自定义异常类层次结构

### Data Flow

```
用户请求 → API 路由 → 参数验证（Pydantic）
         ↓
  业务逻辑（services.py）
         ↓
  适配器工厂（AdapterFactory.create）
         ↓
  数据源适配器（fetch → validate → transform）
         ↓
  HTTP 请求（httpx）→ 巨潮资讯 API
         ↓
  响应转换 → Announcement 模型
         ↓
  QueryResult 聚合 → JSON 响应
```

### Testing Strategy

1. **Unit Tests**: 测试纯函数和工具方法（validators, exporters）
2. **API Tests**: 使用 FastAPI TestClient 测试端点
3. **Contract Tests**: Scrapy Contracts 验证数据提取逻辑
4. **Integration Tests**: Mock 外部 API，测试完整流程

## Recent Changes

### Feature 1-pdf-announcement-scraper (Active Development)

**Added**:
- FastAPI 后端 API 框架
- Scrapy 契约测试基础设施
- 数据源适配器模式（RefinancingAdapter, ListingAdapter）
- Pydantic 数据模型（Announcement, QueryRequest, QueryResult）
- 文件缓存机制（JSON 格式）
- CSV 导出功能
- 前端纯 HTML/JS 界面（Bootstrap 5）

**Technologies Introduced**:
- Python 3.11+, FastAPI, Scrapy, Pydantic, httpx
- Bootstrap 5 for UI

**Key Decisions**:
- 选择 FastAPI 而非 Flask（自动文档、类型安全、异步支持）
- 前端暂不使用框架（快速开发，后续可重构为 React）
- 文件缓存 + SQLite（可选）而非数据库（简化 MVP）
- 请求延迟 1-2 秒防止被封禁

<!-- MANUAL ADDITIONS START -->
<!-- 
以下内容由开发者手动添加，更新 agent context 时会保留此部分。
可以在这里添加：
- 项目特定的约定和规范
- 团队协作指南
- 部署流程说明
- 特殊的业务逻辑注意事项
-->

<!-- MANUAL ADDITIONS END -->
