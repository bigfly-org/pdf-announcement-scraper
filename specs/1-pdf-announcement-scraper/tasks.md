# Tasks: PDF公告数据采集与展示系统

**Input**: Design documents from `/specs/1-pdf-announcement-scraper/`  
**Prerequisites**: ✅ plan.md, ✅ spec.md, ✅ research.md, ✅ data-model.md, ✅ contracts/

**Tests**: 根据规格说明，本项目**不包含**测试任务（未在 spec.md 中明确要求 TDD 或测试优先）。如需添加测试，请明确要求后更新此文档。

**Organization**: 任务按用户故事组织，每个故事独立可测试，支持增量交付。

---

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: 可并行执行（不同文件，无依赖）
- **[Story]**: 所属用户故事（US1, US2, US3, US4）
- **文件路径**: 每个任务包含具体文件路径

---

## Phase 1: Setup（项目初始化）

**目的**: 建立项目基础结构和开发环境

- [x] T001 创建后端目录结构：backend/{api,adapters,models,utils,config,scrapers,tests}
- [x] T002 创建前端目录结构：frontend/{css,js}，添加 index.html
- [x] T003 创建数据和日志目录：data/cache/, logs/，添加 .gitignore 排除这些目录
- [x] T004 初始化 Python 项目：创建 backend/requirements.txt 并列出所有依赖（fastapi, uvicorn, pydantic, httpx, scrapy, pandas, pytest, pytest-asyncio）
- [x] T005 [P] 创建环境变量模板：backend/.env.example，包含 API 配置、请求延迟、缓存目录等配置项
- [x] T006 [P] 创建后端 README：backend/README.md，包含安装、运行、测试说明
- [x] T007 [P] 创建前端 README：frontend/README.md，包含启动说明和 API 基础 URL 配置

---

## Phase 2: Foundational（基础设施 - 阻塞所有用户故事）

**目的**: 构建核心基础设施，必须在任何用户故事开始前完成

**⚠️ 关键**: 此阶段完成前，所有用户故事都被阻塞

### 配置与工具

- [x] T008 实现配置管理：backend/config/settings.py，加载环境变量（API_HOST, API_PORT, REQUEST_MIN_DELAY, CACHE_DIR 等）
- [x] T009 [P] 实现日志配置：backend/utils/logger.py，配置分级日志（INFO/ERROR），输出到控制台和文件
- [x] T010 [P] 创建数据源配置：backend/config/data_sources.py，定义 DATA_SOURCES 字典（refinancing 和 listing 的 API URL、ID、rate_limit）

### 异常体系

- [x] T011 实现自定义异常类：backend/utils/exceptions.py，定义 DataSourceError, NetworkError, ParseError, ValidationError, DataSourceUnavailableError

### 核心数据模型（Pydantic）

- [x] T012 [P] 实现 Announcement 模型：backend/models/announcement.py，包含所有字段、验证器（股票代码、日期、URL、枚举值）
- [x] T013 [P] 实现 QueryRequest 模型：backend/models/query.py，包含 QueryRequest 类（股票代码列表、日期范围、数据源类型）及验证
- [x] T014 [P] 实现 QueryResult 模型：backend/models/query.py，包含 QueryResult 类（announcements, total_count, status, query_time_ms）
- [x] T015 [P] 实现 ExportRequest 模型：backend/models/export.py，包含 ExportRequest 类（query_result_id, format, filename）

### 工具函数

- [x] T016 [P] 实现输入验证器：backend/utils/validators.py，函数包括 validate_stock_code(), validate_date_format(), validate_date_range()
- [x] T017 [P] 实现 ID 生成器：backend/utils/id_generator.py，函数 generate_announcement_id(source_type, publish_date, stock_code, sequence)

### FastAPI 基础设施

- [x] T018 创建 FastAPI 应用入口：backend/api/app.py，初始化 FastAPI 实例，配置 CORS 中间件，注册路由
- [x] T019 实现健康检查端点：backend/api/routes.py，添加 GET /api/v1/health 端点（返回 status, version, dependencies）
- [x] T020 实现数据源列表端点：backend/api/routes.py，添加 GET /api/v1/sources 端点（返回 DATA_SOURCES 的公开信息）

### 文件缓存机制

- [x] T021 实现缓存管理器：backend/utils/cache.py，函数包括 save_query_result(data), load_query_result(query_id), cleanup_old_cache(days=7)

**Checkpoint**: 基础设施完成，用户故事实现可以开始（各用户故事可并行）

---

## Phase 3: User Story 1 - 股票公告查询与展示 (Priority: P1) 🎯 MVP

**目标**: 用户通过界面输入股票代码和时间范围，查询并展示该股票的PDF公告列表

**独立测试**: 输入股票代码"000001"、日期范围"2024-01-01"至"2024-12-31"，点击查询后展示公告列表，包含标题、日期、类型、PDF链接

### 数据源适配器基础

- [x] T022 [P] [US1] 创建适配器抽象基类：backend/adapters/base.py，定义 DataSourceAdapter 抽象类（fetch, validate_response, transform 方法）
- [x] T023 [P] [US1] 实现适配器工厂：backend/adapters/factory.py，实现 AdapterFactory 类（register 和 create 方法）

### Listing 数据源适配器（选用 listing 作为 MVP 数据源）

- [x] T024 [US1] 实现 ListingAdapter：backend/adapters/listing.py，实现 fetch() 方法（构造请求、调用巨潮 API、解析响应）
- [x] T025 [US1] 实现 ListingAdapter 验证：backend/adapters/listing.py，实现 validate_response() 方法（检查响应格式和必需字段）
- [x] T026 [US1] 实现 ListingAdapter 转换：backend/adapters/listing.py，实现 transform() 方法（将原始数据映射为 Announcement 对象）
- [x] T027 [US1] 实现公告类型映射：backend/adapters/listing.py，添加 _map_announcement_type() 辅助方法（原始类型 → 标准枚举）
- [x] T028 [US1] 实现 URL 标准化：backend/adapters/listing.py，添加 _normalize_pdf_url() 辅助方法（处理相对路径）
- [x] T029 [US1] 实现 User-Agent 轮换：backend/adapters/listing.py，添加 _get_random_headers() 辅助方法（随机选择 UA）
- [x] T030 [US1] 注册 ListingAdapter：backend/adapters/__init__.py，导入并注册 ListingAdapter 到工厂

### 后端 API - 查询服务

- [x] T031 [US1] 实现查询业务逻辑：backend/api/services.py，函数 query_announcements(request: QueryRequest) 调用适配器并缓存结果
- [x] T032 [US1] 实现查询 API 端点：backend/api/routes.py，添加 POST /api/v1/announcements/query 端点（调用 services.query_announcements）
- [x] T033 [US1] 添加错误处理：backend/api/routes.py，捕获 NetworkError, ParseError, ValidationError 并返回统一格式错误响应

### 前端 - 查询界面

- [x] T034 [P] [US1] 创建 HTML 结构：frontend/index.html，包含查询表单（股票代码、开始日期、结束日期输入框，查询按钮）和结果表格
- [x] T035 [P] [US1] 添加 Bootstrap 样式：frontend/index.html，引入 Bootstrap 5 CDN，应用表单和表格样式类
- [x] T036 [P] [US1] 创建自定义样式：frontend/css/app.css，添加加载动画、错误提示框等自定义样式
- [x] T037 [US1] 实现 API 调用模块：frontend/js/api.js，封装 fetch 请求，函数 queryAnnouncements(params) 调用后端 /api/v1/announcements/query
- [x] T038 [US1] 实现前端主逻辑：frontend/js/app.js，处理表单提交事件，调用 API，渲染结果表格，显示加载状态和错误信息
- [x] T039 [US1] 实现结果渲染：frontend/js/app.js，函数 renderResults(announcements) 将公告数据填充到表格（标题、股票代码、日期、PDF链接）
- [x] T040 [US1] 实现输入验证：frontend/js/app.js，函数 validateForm() 验证股票代码格式（6位数字）和日期范围逻辑
- [x] T041 [US1] 实现错误提示：frontend/js/app.js，函数 showError(message) 使用 Bootstrap Alert 显示友好错误信息

**Checkpoint**: User Story 1 完成 - 用户可通过界面查询单个股票的公告并查看结果（MVP 可交付）

---

## Phase 4: User Story 2 - 多类型公告源支持 (Priority: P2)

**目标**: 用户可选择不同公告源类型（再融资公告 或 上市公司公告）进行查询

**独立测试**: 在界面中切换公告源类型，使用相同的查询参数，获取不同类型的公告数据

### Refinancing 数据源适配器

- [x] T042 [P] [US2] 实现 RefinancingAdapter：backend/adapters/refinancing.py，实现 fetch() 方法（调用再融资公告 API）
- [x] T043 [P] [US2] 实现 RefinancingAdapter 验证：backend/adapters/refinancing.py，实现 validate_response() 方法
- [x] T044 [P] [US2] 实现 RefinancingAdapter 转换：backend/adapters/refinancing.py，实现 transform() 方法和类型映射
- [x] T045 [US2] 注册 RefinancingAdapter：backend/adapters/__init__.py，导入并注册 RefinancingAdapter 到工厂

### 前端 - 数据源选择器

- [x] T046 [US2] 添加数据源选择器：frontend/index.html，在查询表单中添加下拉菜单或单选按钮（选项：listing, refinancing）
- [x] T047 [US2] 实现数据源动态加载：frontend/js/app.js，调用 GET /api/v1/sources 获取可用数据源列表并渲染选择器
- [x] T048 [US2] 更新查询逻辑：frontend/js/app.js，将选中的 source_type 包含在查询请求参数中

**Checkpoint**: User Stories 1 和 2 均独立可用 - 用户可查询两种类型的公告源

---

## Phase 5: User Story 3 - 查询结果导出下载 (Priority: P3)

**目标**: 用户可将查询结果导出为 CSV 文件并下载

**独立测试**: 完成查询后，点击"导出"按钮，浏览器下载包含所有查询结果的 CSV 文件

### 后端 - 导出功能

- [x] T049 [P] [US3] 实现 CSV 导出器：backend/utils/exporters.py，函数 export_to_csv(announcements, output_path) 使用 csv 模块生成文件
- [x] T050 [US3] 实现导出业务逻辑：backend/api/services.py，函数 export_query_result(export_request) 从缓存读取数据并生成导出文件
- [x] T051 [US3] 实现导出 API 端点：backend/api/routes.py，添加 POST /api/v1/announcements/export 端点（返回文件流，设置 Content-Disposition 头）
- [x] T052 [US3] 处理空结果导出：backend/api/routes.py，当查询结果为空时返回 400 错误或空 CSV 文件并说明

### 前端 - 导出按钮

- [x] T053 [P] [US3] 添加导出按钮：frontend/index.html，在结果表格下方添加"导出结果"按钮（初始隐藏，查询成功后显示）
- [x] T054 [US3] 实现导出功能：frontend/js/app.js，函数 exportResults(queryResultId) 调用导出 API 并触发浏览器下载
- [x] T055 [US3] 保存查询结果 ID：frontend/js/app.js，查询成功后保存 query_result_id（从缓存文件路径生成），供导出使用

**Checkpoint**: User Stories 1-3 均可用 - 用户可查询、展示并导出公告数据

---

## Phase 6: User Story 4 - 批量股票查询 (Priority: P4)

**目标**: 用户可一次性输入多个股票代码（逗号分隔），查询所有股票的公告汇总

**独立测试**: 输入"000001,600000,000002"，查询后展示三只股票的所有公告，每条公告标识所属股票代码

### 后端 - 批量查询逻辑

- [x] T056 [US4] 优化查询业务逻辑：backend/api/services.py，修改 query_announcements() 支持遍历多个股票代码并聚合结果
- [x] T057 [US4] 添加部分失败处理：backend/api/services.py，当部分股票代码查询失败时，返回 status="partial_success" 并列出失败代码
- [x] T058 [US4] 优化请求延迟：backend/api/services.py，确保批量查询时每个股票代码请求之间有延迟（防止被封）

### 前端 - 批量输入支持

- [x] T059 [US4] 更新输入提示：frontend/index.html，修改股票代码输入框 placeholder 为"输入股票代码（多个用逗号分隔，如 000001,600000）"
- [x] T060 [US4] 实现批量解析：frontend/js/app.js，函数 parseStockCodes(input) 将用户输入（逗号分隔字符串）拆分为数组
- [x] T061 [US4] 更新表格显示：frontend/js/app.js，确保结果表格每行显示股票代码，方便区分不同股票的公告
- [x] T062 [US4] 显示部分失败提示：frontend/js/app.js，当 status="partial_success" 时，显示警告信息列出失败的股票代码

**Checkpoint**: 所有用户故事完成 - 系统功能完整

---

## Phase N: Polish & Cross-Cutting Concerns（优化与完善）

**目的**: 改进用户体验和系统健壮性

### 文档与部署

- [x] T063 [P] 更新项目根 README：创建根目录 README.md，包含项目简介、快速启动、架构图、贡献指南
- [x] T064 [P] 验证 quickstart.md：按照 specs/1-pdf-announcement-scraper/quickstart.md 步骤完整验证，确保所有命令可执行
- [x] T065 [P] 创建部署文档：docs/deployment.md，包含 Nginx 配置、Supervisor 配置、Docker 配置（可选）

### 性能与安全

- [x] T066 优化缓存清理：backend/utils/cache.py，添加定时任务或启动时自动调用 cleanup_old_cache()
- [x] T067 [P] 添加请求日志：backend/api/app.py，使用中间件记录所有 API 请求（方法、路径、状态码、耗时）
- [x] T068 [P] 添加 API 速率限制（可选）：backend/api/app.py，使用 slowapi 库限制单个 IP 的请求频率（如 10 req/min）
- [x] T069 前端加载优化：frontend/js/app.js，添加防抖功能（避免用户快速多次点击查询按钮）

### 错误处理增强

- [x] T070 完善前端错误处理：frontend/js/app.js，区分不同错误类型（网络错误、超时、400/503 等）并显示针对性提示
- [x] T071 [P] 添加后端全局异常处理器：backend/api/app.py，使用 FastAPI exception_handler 捕获未处理异常并返回统一响应
- [x] T072 [P] 实现重试机制：backend/adapters/base.py，在适配器基类中添加指数退避重试逻辑（NetworkError 时自动重试3次）

### 可选增强功能

- [x] T073 [P] 实现 Excel 导出（可选）：backend/utils/exporters.py，函数 export_to_excel(announcements, output_path) 使用 openpyxl
- [x] T074 [P] 实现查询历史记录（可选）：backend/models/history.py，创建 SQLite 表 query_history，记录用户查询参数和结果
- [x] T075 [P] 添加前端分页（可选）：frontend/js/app.js，当结果超过 50 条时，实现客户端分页显示
- [x] T076 [P] Scrapy 契约测试（可选）：backend/scrapers/cninfo_spider.py，创建基于 Scrapy Contracts 的测试爬虫，运行 `scrapy check`

### 代码质量

- [x] T077 代码审查与重构：审查所有代码，重构重复逻辑，确保符合 PEP 8 规范
- [x] T078 [P] 添加类型注解：确保所有函数都有完整的类型注解（Type Hints），通过 mypy 检查
- [x] T079 [P] 添加 docstring：为所有公开函数和类添加详细的 docstring（遵循 Google 风格或 NumPy 风格）

---

## Dependencies & Execution Order

### Phase Dependencies

```
Phase 1 (Setup) 
    ↓
Phase 2 (Foundational) ⚠️ 阻塞所有用户故事
    ↓
    ├─→ Phase 3 (US1 - P1) 🎯 MVP 核心
    ├─→ Phase 4 (US2 - P2) ✓ 可并行（依赖 US1 部分组件但独立可测）
    ├─→ Phase 5 (US3 - P3) ✓ 可并行（依赖 US1 查询结果）
    └─→ Phase 6 (US4 - P4) ✓ 可并行（US1 的变体）
    ↓
Phase N (Polish) - 依赖所有用户故事完成
```

### User Story Dependencies

- **US1 (P1)**: 仅依赖 Foundational - **无其他用户故事依赖**
- **US2 (P2)**: 依赖 Foundational + 复用 US1 的适配器基类和 API 结构 - **独立可测**
- **US3 (P3)**: 依赖 Foundational + 需要 US1 的查询结果缓存 - **独立可测**
- **US4 (P4)**: 依赖 Foundational + 是 US1 的扩展（批量版本） - **独立可测**

### Critical Path（关键路径 - 最短 MVP）

```
T001-T007 (Setup)
→ T008-T021 (Foundational)
→ T022-T023 (适配器基础)
→ T024-T030 (ListingAdapter)
→ T031-T033 (后端查询 API)
→ T034-T041 (前端查询界面)
= MVP 完成！
```

**预估时间**: 假设单人开发，2-3 周可完成 MVP（Phase 1-3）

### Parallel Opportunities（并行机会）

#### Phase 1 (Setup)
所有标记 [P] 的任务可并行：T005, T006, T007

#### Phase 2 (Foundational)
可并行组合：
- **组1**: T009 (logger), T010 (data_sources), T011 (exceptions) - 不同文件
- **组2**: T012, T013, T014, T015 - 不同数据模型文件
- **组3**: T016 (validators), T017 (id_generator), T021 (cache) - 不同工具文件

#### Phase 3 (US1)
可并行组合：
- **组1**: T022 (base adapter), T023 (factory) - 同时开发适配器基础设施
- **组2**: T034, T035, T036 - 前端 HTML/CSS 可同时进行
- **组3**: T037, T040, T041 - 前端不同 JS 模块

#### 跨 Phase 并行（团队协作）
当 Phase 2 完成后，可分配：
- **开发者A**: Phase 3 (US1) - 后端查询功能
- **开发者B**: Phase 3 (US1) - 前端界面
- **开发者C**: Phase 4 (US2) - RefinancingAdapter

---

## Parallel Example: Phase 2 (Foundational)

假设3名开发者同时工作：

```bash
# 开发者 A - 配置与工具
T008 (settings.py)
T009 (logger.py)
T010 (data_sources.py)
T021 (cache.py)

# 开发者 B - 数据模型
T012 (announcement.py)
T013, T014 (query.py)
T015 (export.py)

# 开发者 C - API 基础 + 工具
T011 (exceptions.py)
T016 (validators.py)
T017 (id_generator.py)
T018, T019, T020 (FastAPI app + routes)
```

---

## Parallel Example: Phase 3 (User Story 1)

前后端可并行开发：

```bash
# 后端开发者
T022-T030 (ListingAdapter 完整实现)
T031-T033 (API 查询端点)

# 前端开发者（同时进行）
T034-T036 (HTML 结构和样式)
T037-T041 (JavaScript 交互逻辑)
```

---

## Implementation Strategy

### 策略 1: MVP First（推荐单人或小团队）

1. ✅ **Week 1**: 完成 Phase 1 (Setup) + Phase 2 (Foundational)
2. ✅ **Week 2-3**: 完成 Phase 3 (US1) - MVP 核心功能
3. 🚀 **MVP 交付**: 部署并演示单股票查询功能
4. **Week 4**: 添加 Phase 4 (US2) - 多数据源支持
5. **Week 5**: 添加 Phase 5 (US3) - 导出功能
6. **Week 6**: 添加 Phase 6 (US4) - 批量查询（可选）
7. **Week 7**: Phase N (Polish) - 优化和文档完善

### 策略 2: Incremental Delivery（增量交付）

每完成一个 Phase 立即部署和演示：

1. **里程碑 1**: Setup + Foundational → 基础设施就绪
2. **里程碑 2**: + US1 → 🎯 **MVP 可演示**（单股票查询）
3. **里程碑 3**: + US2 → 增值功能（多数据源）
4. **里程碑 4**: + US3 → 增值功能（数据导出）
5. **里程碑 5**: + US4 → 完整功能（批量查询）
6. **里程碑 6**: + Polish → 生产就绪

### 策略 3: Parallel Team（团队并行）

适合 3-4 人团队：

1. **全员**: 一起完成 Phase 1 + Phase 2（1-2 周）
2. **分工**（Foundational 完成后）:
   - **后端负责人**: Phase 3 后端（T022-T033）
   - **前端负责人**: Phase 3 前端（T034-T041）
   - **数据源专家**: Phase 4 (US2 - RefinancingAdapter)
3. **集成**: US1 完成后合并，测试 MVP
4. **继续分工**: US2, US3, US4 可同时进行
5. **收敛**: 全员参与 Phase N (Polish)

---

## Task Statistics

### 总览

- **总任务数**: 79 个任务
- **MVP 核心任务**: 41 个任务 (T001-T041)
- **可并行任务**: 24 个任务（标记 [P]）
- **Phase 分布**:
  - Phase 1 (Setup): 7 个任务
  - Phase 2 (Foundational): 14 个任务
  - Phase 3 (US1 - P1): 20 个任务 🎯
  - Phase 4 (US2 - P2): 7 个任务
  - Phase 5 (US3 - P3): 7 个任务
  - Phase 6 (US4 - P4): 7 个任务
  - Phase N (Polish): 17 个任务

### 优先级分布

- **P1 (MVP 必需)**: Phase 1 + Phase 2 + Phase 3 = 41 个任务
- **P2 (重要增值)**: Phase 4 = 7 个任务
- **P3 (重要增值)**: Phase 5 = 7 个任务
- **P4 (可选增值)**: Phase 6 = 7 个任务
- **优化完善**: Phase N = 17 个任务

---

## Notes

### 关键注意事项

1. **[P] 标记**: 表示该任务可与同 Phase 内其他 [P] 任务并行执行（不同文件，无直接依赖）
2. **[Story] 标记**: 只出现在 Phase 3-6（用户故事阶段），标识任务所属用户故事
3. **文件路径**: 每个任务都包含具体文件路径，确保任务明确可执行
4. **独立可测**: 每个用户故事设计为独立可测试，可单独部署和演示

### 验证清单

完成每个 Phase 后验证：

- ✅ **Phase 1**: 目录结构清晰，依赖文件齐全，README 完整
- ✅ **Phase 2**: 运行 `python backend/api/app.py` 无错误，访问 `/health` 返回 200
- ✅ **Phase 3**: 前端界面可访问，输入有效参数查询成功，结果正确展示
- ✅ **Phase 4**: 切换数据源类型，查询结果符合预期（不同 API）
- ✅ **Phase 5**: 点击导出按钮，CSV 文件下载成功并包含正确数据
- ✅ **Phase 6**: 输入多个股票代码，查询结果包含所有股票的公告

### 提交建议

- 每完成一个任务或逻辑组合，立即 commit
- Commit message 格式：`feat: [TaskID] 任务描述`，如 `feat: T012 implement Announcement model`
- 每个 checkpoint 创建 Git tag，如 `v0.1-mvp`, `v0.2-multi-source`

### 故障排除

遇到阻塞时：
1. 检查 Phase 2 (Foundational) 是否完全完成
2. 确认环境变量 `.env` 文件已正确配置
3. 验证依赖是否全部安装（`pip list`）
4. 查看日志文件 `logs/app.log`
5. 使用 Swagger UI (`/docs`) 测试后端 API

---

## Summary

本任务清单为 **PDF公告数据采集与展示系统** 提供了完整的实施路径：

- ✅ **组织方式**: 按用户故事组织，每个故事独立可测
- ✅ **MVP 策略**: Phase 1-3 (41 个任务) 实现核心查询功能
- ✅ **增量交付**: 每个 Phase 完成即可部署演示
- ✅ **并行机会**: 24 个任务可并行，支持团队协作
- ✅ **可追溯性**: 每个任务标记所属用户故事，便于优先级管理

**建议执行顺序**: Setup → Foundational → US1 (MVP) → US2 → US3 → US4 → Polish

**预估时间**: 
- MVP（单人）: 2-3 周
- 完整功能（单人）: 5-7 周
- 完整功能（3人团队）: 3-4 周
