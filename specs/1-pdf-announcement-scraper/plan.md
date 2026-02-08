# Implementation Plan: PDF公告数据采集与展示系统

**Branch**: `1-pdf-announcement-scraper` | **Date**: 2026年2月8日 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/1-pdf-announcement-scraper/spec.md`

## Summary

构建一个基于 Web 的交互式系统，支持从巨潮资讯网 API 采集股票PDF公告数据，提供用户友好的查询界面和结果导出功能。系统采用前后端分离架构，后端使用 Python + Scrapy 进行数据采集，前端提供现代化的交互界面，支持多种公告类型查询和批量数据导出。

## Technical Context

**Language/Version**: Python 3.11+ (后端), JavaScript/TypeScript (前端)
**Primary Dependencies**:  
- 后端: Scrapy 2.11+（网页爬取）, Flask/FastAPI（API服务）, Requests（HTTP 请求）, Pandas（数据处理）
- 前端: NEEDS CLARIFICATION（React/Vue.js 或纯 HTML/JavaScript）

**Storage**: 文件系统（CSV/JSON 缓存）+ NEEDS CLARIFICATION（是否需要数据库持久化历史查询）
**Testing**: pytest + pytest-cov（后端单元测试）, Scrapy Contract（爬虫契约测试）, NEEDS CLARIFICATION（前端测试框架）
**Target Platform**: Web 应用（浏览器访问），后端服务部署在 Linux/Windows 服务器
**Project Type**: Web 应用（前后端分离）
**Performance Goals**: 
- 单个查询响应时间 < 10秒（假设结果不超过 100 条）
- 支持至少 10 个并发用户
- 导出文件生成时间 < 5秒

**Constraints**: 
- 必须遵守目标网站的访问规则（robot.txt）
- 查询请求间隔需符合反爬虫策略（NEEDS CLARIFICATION: 具体延迟时间）
- 系统需处理目标网站可能的结构变化

**Scale/Scope**: 
- 支持至少 2 种公告源类型（可扩展）
- 预计单次查询返回 10-200 条结果，极端情况 500 条
- 历史查询记录存储（NEEDS CLARIFICATION: 是否需要持久化用户历史）

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Status**: ⚠️ 项目尚未建立 Constitution 文件

**说明**: 
- `.specify/memory/constitution.md` 文件存在但为空模板
- 无现有架构原则或约束需要检查
- 建议在项目成熟后建立 constitution 以规范后续开发

**临时原则（本功能遵循）**:
1. **简单优先**: 从最小可行功能（MVP）开始，P1 优先级功能先行
2. **模块化**: 爬虫逻辑与 API 服务分离，便于独立测试和维护
3. **可测试性**: 所有核心组件必须有单元测试覆盖

**Phase 1 后重新评估**: ✅ 通过（无宪法要求）

## Project Structure

### Documentation (this feature)

```text
specs/1-pdf-announcement-scraper/
├── plan.md              # 本文件 (实施计划)
├── research.md          # Phase 0 研究成果（技术选型、API分析）
├── data-model.md        # Phase 1 数据模型
├── quickstart.md        # Phase 1 快速开始指南
├── contracts/           # Phase 1 API 契约定义
│   ├── api-endpoints.yaml       # 后端 API 规范（OpenAPI）
│   └── data-source-adapters.md  # 数据源适配器接口
├── checklists/          # 检查清单
│   └── requirements.md  # 需求质量检查（已完成）
└── context/             # 上下文资料（预留）
```

### Source Code (repository root)

```text
backend/
├── scrapers/                  # Scrapy 爬虫模块
│   ├── cninfo_spider.py      # 巨潮资讯爬虫基类
│   ├── refinancing_spider.py # 再融资公告爬虫
│   ├── listing_spider.py     # 上市公司公告爬虫
│   ├── middlewares.py        # Scrapy 中间件（反爬虫处理）
│   └── pipelines.py          # 数据管道（清洗、存储）
├── api/                       # API 服务
│   ├── app.py                # Flask/FastAPI 应用入口
│   ├── routes.py             # API 路由定义
│   ├── schemas.py            # 请求/响应数据模型
│   └── services.py           # 业务逻辑（调用爬虫）
├── models/                    # 数据模型
│   ├── announcement.py       # 公告数据模型
│   └── query.py              # 查询请求模型
├── utils/                     # 工具函数
│   ├── validators.py         # 输入验证（股票代码、日期）
│   └── exporters.py          # 导出器（CSV、Excel）
├── config/                    # 配置文件
│   ├── settings.py           # Scrapy 配置
│   └── api_config.py         # API 配置
├── tests/                     # 测试
│   ├── unit/                 # 单元测试
│   ├── integration/          # 集成测试
│   └── contracts/            # Scrapy 契约测试
├── requirements.txt           # Python 依赖
└── README.md                  # 后端说明文档

frontend/
├── src/
│   ├── components/           # UI 组件
│   │   ├── QueryForm.js     # 查询表单组件
│   │   ├── ResultTable.js   # 结果展示表格
│   │   └── SourceSelector.js # 公告源选择器
│   ├── pages/               # 页面
│   │   └── HomePage.js      # 主页（查询+结果）
│   ├── services/            # API 调用服务
│   │   └── api.js           # 后端 API 封装
│   ├── utils/               # 前端工具
│   │   └── formatters.js    # 数据格式化
│   └── App.js               # 应用入口
├── public/
│   └── index.html           # HTML 模板
├── package.json             # 前端依赖
└── README.md                # 前端说明文档

data/                          # 数据存储（如需要）
└── cache/                    # 查询结果缓存（可选）

docs/                          # 额外文档（可选）
└── api-usage.md              # API 使用示例
```

**Structure Decision**: 
- 选择 **Web 应用架构**（前后端分离）
- 理由：用户需求明确要求"界面可以交互"，需要提供Web UI
- 后端负责数据采集（Scrapy）和 API 服务，前端负责用户交互
- 目录 `backend/scrapers/` 存放所有爬虫逻辑，`backend/api/` 提供 RESTful API
- 目录 `frontend/src/` 包含前端交互界面，支持独立开发和部署

## Complexity Tracking

> **无需填写**: Constitution Check 无违规项（因项目尚无 constitution）

## Phase 0: Research & Analysis

### Research Tasks

以下研究任务将在 Phase 0 中完成，成果输出到 `research.md`：

#### 1. 巨潮资讯 API 分析
- **任务**: 分析目标 API 的请求机制、参数格式、响应结构
- **目标**: 
  - 明确 API endpoint（`/interface?packageId=207&apiId=xxx`）
  - 确定请求参数编码方式（scode, sdate, edate）
  - 解析响应数据格式（JSON/HTML）
  - 识别反爬虫机制（请求头、频率限制、验证码）
- **决策点**: NEEDS CLARIFICATION - API 是否需要认证/Token

#### 2. Scrapy 最佳实践研究
- **任务**: 研究 Scrapy 的 Contract Testing、中间件配置、数据管道设计
- **目标**:
  - 确定 Scrapy Contract 测试实现方式
  - 设计反爬虫中间件（User-Agent 轮换、请求延迟）
  - 数据清洗和验证管道设计
- **参考文档**: https://docs.scrapy.org/en/latest/topics/contracts.html

#### 3. 前端技术选型
- **任务**: NEEDS CLARIFICATION - 确定前端框架（React/Vue.js/纯JS）
- **目标**:
  - 评估开发效率 vs 复杂度
  - 确定是否需要 UI 组件库（Ant Design/Element UI）
  - 决定打包工具（Webpack/Vite）
- **决策标准**: 快速开发 + 易维护

#### 4. 数据导出方案
- **任务**: 研究 Python 数据导出库（pandas、openpyxl、csv）
- **目标**:
  - 选择 CSV vs Excel 的默认格式
  - 确定大数据量导出的流式处理方案
  - 设计导出文件命名规范
- **决策点**: 是否支持多格式导出（CSV + Excel）

#### 5. 数据持久化策略
- **任务**: NEEDS CLARIFICATION - 评估是否需要数据库
- **目标**:
  - 如不需要数据库，设计文件缓存机制
  - 如需要数据库，选择 SQLite（轻量）vs PostgreSQL（生产级）
  - 确定查询历史记录的存储策略
- **决策标准**: MVP 阶段倾向文件缓存（简单）

#### 6. 错误处理与重试机制
- **任务**: 设计网络请求失败、数据源不可用的处理策略
- **目标**:
  - Scrapy 重试配置（次数、间隔）
  - API 层错误响应格式
  - 前端友好的错误提示设计

### Research Output

所有研究成果将整合到 `research.md`，格式如下：

```markdown
## Decision: [决策主题]
**Rationale**: [选择理由]
**Alternatives considered**: [评估的其他方案]
**Implementation notes**: [实施注意事项]
```

## Phase 1: Design & Contracts

### Phase 1.1: Data Model (`data-model.md`)

定义核心实体的数据模型：

#### Announcement（公告）
- **字段**: 
  - `id`: 唯一标识（生成规则：源类型 + 日期 + 序号）
  - `title`: 公告标题（字符串）
  - `stock_code`: 股票代码（6位数字字符串）
  - `publish_date`: 发布日期（ISO 8601 格式）
  - `announcement_type`: 公告类型（枚举：再融资、重组、上市公司公告等）
  - `pdf_url`: PDF 文件链接（URL 字符串）
  - `source_type`: 数据源类型（枚举值）
  - `fetch_time`: 数据获取时间（时间戳）

- **验证规则**:
  - `stock_code` 必须为 6 位数字
  - `publish_date` 不能晚于当前日期
  - `pdf_url` 必须为有效 URL

- **关系**: 无（独立实体）

#### QueryRequest（查询请求）
- **字段**:
  - `stock_codes`: 股票代码列表（字符串数组）
  - `start_date`: 开始日期（YYYY-MM-DD）
  - `end_date`: 结束日期（YYYY-MM-DD）
  - `source_type`: 公告源类型（字符串）
  - `timestamp`: 请求时间戳

- **验证规则**:
  - `start_date` <= `end_date`
  - 日期范围不超过 5 年
  - `stock_codes` 每个元素必须为 6 位数字

#### QueryResult（查询结果集）
- **字段**:
  - `announcements`: 公告列表（Announcement 数组）
  - `total_count`: 总数量（整数）
  - `query_params`: 查询参数引用（QueryRequest 对象）
  - `status`: 查询状态（成功/失败/部分成功）
  - `error_message`: 错误信息（可选，字符串）

### Phase 1.2: API Contracts (`contracts/api-endpoints.yaml`)

定义后端 RESTful API 规范（OpenAPI 3.0 格式）：

**核心端点**:
1. `POST /api/v1/announcements/query` - 查询公告
2. `GET /api/v1/announcements/export` - 导出结果
3. `GET /api/v1/sources` - 获取可用公告源列表
4. `GET /api/v1/health` - 健康检查

**示例**:
```yaml
paths:
  /api/v1/announcements/query:
    post:
      summary: 查询股票公告
      requestBody:
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/QueryRequest'
      responses:
        '200':
          description: 查询成功
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/QueryResult'
```

### Phase 1.3: Data Source Adapters (`contracts/data-source-adapters.md`)

定义不同公告源的适配器接口：

**接口规范**:
- 每个数据源实现统一的 `DataSourceAdapter` 接口
- 方法: `fetch(stock_code, start_date, end_date) -> List[Announcement]`
- 错误处理: 返回标准异常类型（NetworkError, ParseError, ValidationError）

**实现类**:
- `RefinancingAdapter` - 再融资公告适配器
- `ListingAdapter` - 上市公司公告适配器

### Phase 1.4: Quickstart Guide (`quickstart.md`)

提供开发者快速启动指南：
- 环境配置（Python 3.11+, Node.js）
- 依赖安装（`pip install -r requirements.txt`, `npm install`）
- 后端启动（`python backend/api/app.py`）
- 前端启动（`npm run dev`）
- 首次查询示例（curl 命令 + 前端操作）
- 运行测试（`pytest backend/tests`）

### Phase 1.5: Agent Context Update

运行 `.specify/scripts/bash/update-agent-context.sh copilot` 更新 agent 上下文：
- 添加技术栈: Python 3.11, Scrapy 2.11, Flask/FastAPI
- 添加前端技术（根据 Phase 0 研究结果）
- 保留手动添加的内容（如有）

## Phase 2: Task Breakdown (Not in /speckit.plan scope)

**注意**: Phase 2（任务分解）由 `/speckit.tasks` 命令生成，不在本计划范围内。

Phase 2 将基于本计划生成 `tasks.md`，包含：
- 详细的开发任务清单
- 任务依赖关系
- 预估工时
- 测试策略

## Next Steps

1. ✅ **计划完成**: 本 `plan.md` 已创建
2. 🔄 **执行 Phase 0**: 生成 `research.md`（解决所有 NEEDS CLARIFICATION）
3. 🔄 **执行 Phase 1**: 生成 `data-model.md`, `contracts/`, `quickstart.md`
4. 🔄 **更新 Agent Context**: 运行 agent 脚本
5. ⏸️ **停止**: Phase 2 由后续命令处理

## Notes

- 所有 NEEDS CLARIFICATION 标记将在 Phase 0 研究中解决
- 前端框架选择将影响 Phase 1 的 quickstart.md 内容
- 数据持久化策略（文件 vs 数据库）是关键架构决策
- Scrapy Contracts 测试是质量保证的核心，必须在 Phase 0 中明确实现方式
