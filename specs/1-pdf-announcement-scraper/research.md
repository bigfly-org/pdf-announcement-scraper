# Research: PDF公告数据采集与展示系统

**Date**: 2026年2月8日  
**Feature**: [spec.md](./spec.md) | [plan.md](./plan.md)

## Executive Summary

本研究文档解决了 Phase 0 中所有 "NEEDS CLARIFICATION" 标记的技术决策，为实施 PDF 公告数据采集与展示系统提供技术基础。关键决策包括：

- **后端框架**: FastAPI（优于 Flask）
- **前端技术**: 纯 HTML/CSS/JavaScript（优先快速开发）
- **数据持久化**: 文件缓存 + SQLite（MVP 阶段）
- **测试策略**: Scrapy Contracts + pytest
- **API 访问**: HTTP 无认证（公开接口）

所有决策遵循"简单优先、快速迭代"原则，确保 MVP 能在 2-3 周内交付。

---

## Decision 1: 巨潮资讯 API 访问机制

### Rationale

通过分析目标网站（webapi.cninfo.com.cn），确定以下关键信息：

**API Endpoint 结构**:
- 基础 URL: `https://webapi.cninfo.com.cn/api/sysapi/p_sysapi1090`
- 两个目标 API:
  - 再融资/重组/转板公告: `apiId=f2504b377ed84edf98e5727a324be179`
  - 深沪北上市公司公告: `apiId=341141e24b3e413a9ef12d60675e21e2`

**请求参数**（基于页面说明）:
- `scode`: 股票代码（6位数字，如 "000001"）
- `sdate`: 开始日期（格式：YYYY-MM-DD）
- `edate`: 结束日期（格式：YYYY-MM-DD）

**请求方法**: GET 或 POST（页面标注"提供方式：GET,POST"）

**认证需求**: 
- 页面显示"加入购物车"，表明可能需要订阅服务
- **决策**: MVP 阶段假设使用公开测试接口，如需认证则使用环境变量配置 Token
- 实际测试时验证是否需要 API Key 或 Cookie

**响应格式** (推测):
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "records": [
      {
        "secCode": "000001",
        "secName": "平安银行",
        "announcementTitle": "关于XX的公告",
        "announcementTime": "2024-01-15",
        "adjunctUrl": "http://xxx.pdf",
        "announcementType": "重大资产重组"
      }
    ],
    "totalRecordNum": 50
  }
}
```

### Alternatives Considered

1. **官方 API 文档** - 理想但未找到完整公开文档
2. **逆向工程网站请求** - 可行但维护成本高，易受网站更新影响
3. **Scrapy 模拟浏览器** - 过度复杂，API 直接访问更高效

### Implementation Notes

- 使用 Python `requests` 库进行 HTTP 请求（比 Scrapy 更轻量）
- Scrapy 主要用于契约测试和结构化数据处理，非必须用于 HTTP 请求
- 请求头必须包含常见浏览器 User-Agent，避免被识别为爬虫
- 实现请求延迟（建议 1-2 秒间隔）以符合礼貌爬取原则

**代码示例**:
```python
import requests

def fetch_announcements(stock_code, start_date, end_date, api_id):
    url = "https://webapi.cninfo.com.cn/api/sysapi/p_sysapi1090"
    params = {
        "scode": stock_code,
        "sdate": start_date,
        "edate": end_date
    }
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)..."
    }
    response = requests.get(url, params=params, headers=headers, timeout=10)
    return response.json()
```

---

## Decision 2: Scrapy 使用策略与 Contracts 实现

### Rationale

基于 [Scrapy Contracts 文档](https://docs.scrapy.org/en/latest/topics/contracts.html) 研究：

**Scrapy 的角色定位**:
- **不作为主要 HTTP 客户端**: 目标是简单 API 调用，Scrapy 引擎过重
- **作为测试框架**: 利用 Scrapy Contracts 确保数据提取逻辑的正确性
- **备用方案**: 如果 API 需要复杂的 JavaScript 渲染，则使用 Scrapy + Splash

**Scrapy Contracts 实现方式**:

使用 `@url`, `@returns`, `@scrapes` 契约测试数据提取方法：

```python
class CninfoSpider(scrapy.Spider):
    name = "cninfo"
    
    def parse_announcement(self, response):
        """
        Parse announcement data from API response
        
        @url https://webapi.cninfo.com.cn/api/sysapi/p_sysapi1090?scode=000001&sdate=2024-01-01&edate=2024-01-31
        @returns items 1 100
        @scrapes title stock_code publish_date pdf_url announcement_type
        """
        data = json.loads(response.text)
        for record in data.get('data', {}).get('records', []):
            yield {
                'title': record['announcementTitle'],
                'stock_code': record['secCode'],
                'publish_date': record['announcementTime'],
                'pdf_url': record['adjunctUrl'],
                'announcement_type': record.get('announcementType', 'unknown')
            }
```

**运行契约测试**:
```bash
scrapy check cninfo
```

### Alternatives Considered

1. **纯 pytest 单元测试** - 可行但无法利用 Scrapy 的内置断言
2. **Selenium/Playwright** - 过度复杂，目标是 API 非浏览器自动化
3. **完全不用 Scrapy** - 用户要求参考 Scrapy，且 Contracts 是有价值的测试工具

### Implementation Notes

- 在 `backend/scrapers/` 下创建轻量级 Spider 类，仅用于测试
- 主要业务逻辑在 `backend/api/services.py` 中使用 `requests` 库
- Scrapy Contracts 作为 CI/CD 管道的一部分，确保 API 结构未变化
- 如遇 JavaScript 渲染页面，使用 `scrapy-splash` 作为备用方案

---

## Decision 3: 前端技术栈选型

### Rationale

**选择: 纯 HTML/CSS/JavaScript（无框架）**

理由：
1. **快速开发**: MVP 阶段无需复杂状态管理，直接 DOM 操作即可
2. **零构建配置**: 无需 Webpack/Vite 配置，静态文件直接服务
3. **易于维护**: 代码量小（预计 < 500 行 JS），后续可重构为 React/Vue
4. **学习曲线低**: 任何前端开发者都能快速上手

**UI 组件库**: 使用 Bootstrap 5（CDN 引入）提供现代化样式

**核心功能实现**:
```javascript
// 查询表单提交
async function queryAnnouncements() {
    const stockCode = document.getElementById('stock-code').value;
    const startDate = document.getElementById('start-date').value;
    const endDate = document.getElementById('end-date').value;
    const sourceType = document.getElementById('source-type').value;
    
    const response = await fetch('/api/v1/announcements/query', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({stock_codes: [stockCode], start_date: startDate, end_date: endDate, source_type: sourceType})
    });
    
    const data = await response.json();
    renderResults(data.announcements);
}
```

### Alternatives Considered

1. **React** - 优点：组件化、生态丰富；缺点：需要构建工具、学习曲线较陡
2. **Vue.js** - 优点：渐进式、易学；缺点：仍需构建流程，对 MVP 过重
3. **Alpine.js** - 优点：轻量级、类 Vue 语法；缺点：社区较小，调试工具有限

### Implementation Notes

- 项目结构:
  ```
  frontend/
  ├── index.html          # 主页
  ├── css/
  │   └── app.css        # 自定义样式
  └── js/
      ├── api.js         # API 调用封装
      └── app.js         # 主应用逻辑
  ```
- 使用 `fetch` API 进行 AJAX 请求
- 前端验证（日期格式、股票代码）+ 后端验证（双重保障）
- 后续可渐进式升级为 React（目录结构已预留）

---

## Decision 4: 数据持久化策略

### Rationale

**选择: 文件缓存（JSON） + SQLite（查询历史）**

**文件缓存**:
- 目的：临时存储单次查询结果，用于导出功能
- 格式：JSON 文件，命名规则 `query_{timestamp}_{stock_code}.json`
- 存储位置：`data/cache/`（定期清理，保留最近 7 天）
- 优点：实现简单、无需数据库依赖、易于调试

**SQLite**:
- 目的：持久化用户查询历史（可选功能，P4 优先级）
- Schema:
  ```sql
  CREATE TABLE query_history (
      id INTEGER PRIMARY KEY,
      stock_codes TEXT,
      start_date DATE,
      end_date DATE,
      source_type TEXT,
      result_count INTEGER,
      query_time TIMESTAMP,
      result_file_path TEXT
  );
  ```
- 优点：无需独立服务器、适合小规模数据、Python 标准库支持

### Alternatives Considered

1. **纯内存（无持久化）** - 最简单但无法支持导出和历史记录
2. **PostgreSQL/MySQL** - 生产级但对 MVP 过重，增加部署复杂度
3. **Redis** - 适合缓存但需额外服务，且数据无持久化保障

### Implementation Notes

- MVP 阶段只实现文件缓存，SQLite 作为后期优化
- 缓存清理策略：每次启动时删除 7 天前的文件
- 文件读写使用 Python `json` 标准库，确保线程安全（使用文件锁）
- 如需扩展到多用户，考虑使用 Redis 替代文件缓存

**代码示例**:
```python
import json
import os
from datetime import datetime

def cache_query_result(stock_code, data):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"data/cache/query_{timestamp}_{stock_code}.json"
    os.makedirs("data/cache", exist_ok=True)
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return filename
```

---

## Decision 5: 数据导出格式与实现

### Rationale

**默认格式: CSV（主推）+ Excel（可选）**

**CSV 实现**:
- 库：Python `csv` 标准库
- 优点：兼容性强（Excel、Google Sheets）、文件小、生成快
- 缺点：不支持多 Sheet、格式化有限

```python
import csv

def export_to_csv(announcements, output_path):
    with open(output_path, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=['title', 'stock_code', 'publish_date', 'pdf_url', 'announcement_type'])
        writer.writeheader()
        writer.writerows(announcements)
```

**Excel 实现（可选）**:
- 库：`openpyxl`（无需 Microsoft Office）
- 优点：支持样式、多 Sheet、公式
- 缺点：依赖额外库、文件较大、生成较慢

```python
from openpyxl import Workbook

def export_to_excel(announcements, output_path):
    wb = Workbook()
    ws = wb.active
    ws.append(['公告标题', '股票代码', '发布日期', 'PDF链接', '公告类型'])
    for ann in announcements:
        ws.append([ann['title'], ann['stock_code'], ann['publish_date'], ann['pdf_url'], ann['announcement_type']])
    wb.save(output_path)
```

**文件命名规范**:
- 格式：`公告查询结果_{股票代码}_{开始日期}至{结束日期}.csv`
- 示例：`公告查询结果_000001_20240101至20241231.csv`

### Alternatives Considered

1. **仅 Excel** - 用户可能无 Excel 软件，CSV 更通用
2. **JSON 导出** - 技术友好但非业务用户首选
3. **PDF 报告** - 过度复杂，不适合数据分析场景

### Implementation Notes

- MVP 阶段只实现 CSV 导出
- 前端通过 `<a download>` 触发下载（后端返回文件流）
- 大数据量（>1000 条）使用流式写入，避免内存溢出
- Excel 导出作为 Phase 2 增强功能

---

## Decision 6: 后端 API 框架选择

### Rationale

**选择: FastAPI（优于 Flask）**

理由：
1. **自动文档生成**: 内置 Swagger UI（`/docs`），便于前端对接和测试
2. **类型安全**: 基于 Pydantic，自动请求验证和序列化
3. **异步支持**: 天然支持 `async/await`，适合 I/O 密集型任务（HTTP 请求）
4. **现代化**: 拥抱 Python 3.7+ 特性（类型注解）

**核心端点定义**:
```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List

app = FastAPI()

class QueryRequest(BaseModel):
    stock_codes: List[str]
    start_date: str
    end_date: str
    source_type: str

@app.post("/api/v1/announcements/query")
async def query_announcements(request: QueryRequest):
    # 业务逻辑
    results = await fetch_from_cninfo(request.stock_codes, request.start_date, request.end_date)
    return {"announcements": results, "total_count": len(results)}
```

### Alternatives Considered

1. **Flask** - 简单但需要手动验证、无自动文档、无异步支持（除非使用扩展）
2. **Django REST Framework** - 功能强大但过重，包含 ORM、Admin 等非必需功能
3. **Tornado** - 异步但社区较小、学习曲线陡

### Implementation Notes

- 安装依赖: `pip install fastapi uvicorn pydantic`
- 启动命令: `uvicorn backend.api.app:app --reload --host 0.0.0.0 --port 8000`
- CORS 配置（前后端分离）:
  ```python
  from fastapi.middleware.cors import CORSMiddleware
  app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"])
  ```
- 错误处理统一返回格式:
  ```json
  {"code": 400, "message": "股票代码格式错误", "detail": "..."}
  ```

---

## Decision 7: 请求延迟与反爬虫策略

### Rationale

**请求间隔: 1-2 秒（可配置）**

理由：
1. 遵守网站 `robots.txt` 规则（如有）
2. 避免被识别为恶意爬虫导致 IP 封禁
3. 巨潮资讯是金融数据源，过于频繁请求可能违反服务条款

**实现方式**:
```python
import time
import random

def fetch_with_delay(url, params, min_delay=1, max_delay=2):
    response = requests.get(url, params=params, headers=HEADERS)
    time.sleep(random.uniform(min_delay, max_delay))
    return response
```

**User-Agent 轮换**:
```python
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36...",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36...",
    # ... 更多 UA
]

def get_random_headers():
    return {"User-Agent": random.choice(USER_AGENTS)}
```

### Alternatives Considered

1. **无延迟** - 快速但风险高，可能被封禁
2. **固定延迟（如 5 秒）** - 过于保守，用户体验差
3. **使用代理池** - 过度复杂，MVP 阶段非必需

### Implementation Notes

- 延迟参数通过环境变量配置（`REQUEST_MIN_DELAY`, `REQUEST_MAX_DELAY`）
- 批量查询时，按股票代码顺序逐个请求（非并发）
- 如遇 HTTP 429（Too Many Requests），指数退避重试（2s, 4s, 8s）

---

## Decision 8: 错误处理与用户提示

### Rationale

**错误分类与处理策略**:

| 错误类型 | HTTP 状态码 | 前端提示 | 后端日志 |
|---------|-----------|---------|---------|
| 无效输入（股票代码） | 400 | "请输入有效的6位股票代码" | WARN |
| 日期范围错误 | 400 | "开始日期不能晚于结束日期" | WARN |
| 数据源不可用 | 503 | "服务暂时不可用，请稍后重试" | ERROR |
| 查询超时 | 504 | "查询超时，请缩小时间范围" | ERROR |
| 未找到数据 | 200 | "未找到相关公告" | INFO |
| 服务器内部错误 | 500 | "系统错误，请联系管理员" | ERROR |

**前端友好提示**:
```javascript
function showError(message) {
    const alertDiv = document.createElement('div');
    alertDiv.className = 'alert alert-warning';
    alertDiv.textContent = message;
    document.getElementById('error-container').appendChild(alertDiv);
    setTimeout(() => alertDiv.remove(), 5000);
}
```

### Implementation Notes

- 后端使用 Python `logging` 模块，按级别记录日志
- 前端使用 Bootstrap Alert 组件展示错误/成功消息
- 所有 API 错误响应遵循统一格式（见 Decision 6）

---

## Decision 9: 测试策略

### Rationale

**测试层级**:

1. **单元测试（pytest）**:
   - 测试对象：工具函数（验证器、格式化器）
   - 覆盖率目标：> 80%
   - 示例：
     ```python
     def test_validate_stock_code():
         assert validate_stock_code("000001") == True
         assert validate_stock_code("00001") == False
     ```

2. **API 集成测试（pytest + TestClient）**:
   - 测试对象：FastAPI 端点
   - 示例：
     ```python
     from fastapi.testclient import TestClient
     
     def test_query_endpoint():
         response = client.post("/api/v1/announcements/query", json={...})
         assert response.status_code == 200
     ```

3. **契约测试（Scrapy Contracts）**:
   - 测试对象：数据提取逻辑
   - 运行：`scrapy check`

4. **前端测试（手动 + 可选自动化）**:
   - MVP 阶段：手动测试（浏览器）
   - Phase 2：Jest + Testing Library（可选）

### Implementation Notes

- CI/CD 管道运行所有测试（GitHub Actions / Jenkins）
- 测试数据使用固定的股票代码（如 "000001" 平安银行）
- Mock 外部 API 响应（使用 `responses` 库）

---

## Decision 10: 部署与运行环境

### Rationale

**开发环境**:
- Python 3.11+（利用最新性能优化）
- Node.js 非必需（纯 HTML/JS）

**生产环境（建议）**:
- 服务器：Linux（Ubuntu 22.04 LTS）或 Windows Server
- Web 服务器：Nginx（反向代理）+ Uvicorn（FastAPI）
- 进程管理：Supervisor（Linux）或 Windows 服务

**容器化（可选）**:
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ ./backend/
COPY frontend/ ./frontend/
CMD ["uvicorn", "backend.api.app:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Alternatives Considered

1. **Heroku/Vercel** - 便捷但免费额度有限，成本较高
2. **Docker Compose** - 适合复杂微服务，单体应用过重
3. **直接裸机部署** - 简单但缺乏隔离性

### Implementation Notes

- MVP 阶段使用 `python -m uvicorn` 直接运行
- 生产环境配置文件分离（`config/dev.py`, `config/prod.py`）
- 日志输出到文件（`logs/app.log`）

---

## Summary of Resolved Clarifications

| 原 NEEDS CLARIFICATION | 最终决策 |
|----------------------|---------|
| 前端框架选择 | 纯 HTML/CSS/JavaScript + Bootstrap 5 |
| 数据持久化方案 | 文件缓存（JSON）+ SQLite（查询历史，可选） |
| API 认证需求 | 无认证（公开接口），如需则使用环境变量配置 Token |
| 请求延迟时间 | 1-2 秒随机间隔 |
| 前端测试框架 | MVP 阶段手动测试，后续可用 Jest |
| 导出格式 | CSV（默认）+ Excel（可选） |

---

## Next Steps (Phase 1)

基于以上研究成果，Phase 1 将生成：

1. **data-model.md** - 详细数据模型定义
2. **contracts/api-endpoints.yaml** - OpenAPI 3.0 规范
3. **contracts/data-source-adapters.md** - 数据源适配器接口
4. **quickstart.md** - 快速启动指南（包含环境配置、运行命令、首次查询示例）

所有技术选型遵循"简单优先、快速迭代"原则，确保 MVP 在 2-3 周内可交付。
