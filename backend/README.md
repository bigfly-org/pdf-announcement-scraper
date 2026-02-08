# PDF公告数据采集系统 - 后端

## 技术栈

- Python 3.11+
- FastAPI 0.109.0
- Pydantic 2.5.3
- httpx 0.26.0

## 安装

```bash
cd backend
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/Mac
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
```

## 运行

```bash
uvicorn backend.api.app:app --reload --host 0.0.0.0 --port 8000
```

访问 Swagger 文档: http://localhost:8000/docs

## 测试

```bash
pytest backend/tests/ -v
```

## 项目结构

```
backend/
├── api/          # FastAPI 应用和路由
├── adapters/     # 数据源适配器
├── models/       # Pydantic 数据模型
├── utils/        # 工具函数
├── config/       # 配置管理
├── scrapers/     # Scrapy 契约测试
└── tests/        # 单元测试
```
