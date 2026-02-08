# PDF公告数据采集与展示系统

巨潮资讯网PDF公告数据采集与展示系统，支持按股票代码、日期范围查询深沪北上市公司公告和再融资/重组公告，并提供CSV导出功能。

## 快速启动

```bash
# 1. 创建虚拟环境
python -m venv .venv

# Windows
.venv\Scripts\activate
# Linux/Mac
source .venv/bin/activate

# 2. 安装依赖
pip install -r backend/requirements.txt

# 3. 配置环境变量
cp backend/.env.example backend/.env

# 4. 启动服务
uvicorn backend.api.app:app --host 127.0.0.1 --port 8000
```

浏览器访问 http://127.0.0.1:8000 即可使用前端界面。

API 文档: http://127.0.0.1:8000/docs

## 功能特性

- **多数据源查询**: 支持上市公司公告和再融资/重组/转板公告
- **批量查询**: 支持同时查询最多10个股票代码
- **CSV导出**: 查询结果一键导出为CSV文件（UTF-8编码，兼容Excel）
- **结果缓存**: 文件缓存机制，7天自动清理
- **反爬保护**: 请求延迟、随机UA、频率控制

## 架构

```
webjuchao/
├── backend/              # Python 后端
│   ├── api/              # FastAPI 应用、路由、业务逻辑
│   ├── adapters/         # 数据源适配器（巨潮资讯API）
│   ├── models/           # Pydantic 数据模型
│   ├── config/           # 配置管理
│   └── utils/            # 工具（缓存、日志、导出、验证）
├── frontend/             # 纯HTML/CSS/JS前端
│   ├── index.html        # 主页面
│   ├── css/app.css       # 样式
│   └── js/               # API调用与应用逻辑
├── data/cache/           # 查询缓存
└── logs/                 # 日志文件
```

## 技术栈

| 组件     | 技术                      |
|----------|---------------------------|
| 后端框架 | FastAPI + Uvicorn         |
| 数据模型 | Pydantic v2               |
| HTTP客户端 | httpx (async)           |
| 前端     | HTML + Bootstrap 5 + JS   |
| 缓存     | 文件JSON缓存              |
| 数据源   | 巨潮资讯网 API            |

## API 端点

| 方法 | 路径                           | 说明         |
|------|--------------------------------|------------|
| GET  | `/api/v1/health`               | 健康检查     |
| GET  | `/api/v1/sources`              | 数据源列表   |
| POST | `/api/v1/announcements/query`  | 查询公告     |
| POST | `/api/v1/announcements/export` | 导出结果     |

## 配置

通过 `backend/.env` 文件配置：

```env
API_HOST=0.0.0.0
API_PORT=8000
CACHE_TTL_DAYS=7
LOG_LEVEL=INFO
DEBUG=false
```

## License

MIT
