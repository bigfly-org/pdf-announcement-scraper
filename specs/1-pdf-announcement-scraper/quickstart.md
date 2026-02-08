# Quickstart Guide: PDF公告数据采集与展示系统

**Date**: 2026年2月8日  
**Feature**: [spec.md](./spec.md) | [plan.md](./plan.md)

## 概述

本指南帮助开发者快速搭建和运行 PDF 公告数据采集与展示系统。完成本指南后，你将能够：

- ✅ 在本地运行后端 API 服务
- ✅ 使用前端界面查询股票公告
- ✅ 导出查询结果为 CSV 文件
- ✅ 运行单元测试和集成测试

**预计时间**: 30 分钟

---

## 前置条件

### 必需软件

| 软件 | 最低版本 | 安装验证命令 | 下载链接 |
|------|---------|-------------|---------|
| Python | 3.11+ | `python --version` | https://www.python.org/downloads/ |
| pip | 最新 | `pip --version` | 随 Python 安装 |
| Git | 2.0+ | `git --version` | https://git-scm.com/downloads |

### 可选软件

| 软件 | 用途 | 安装验证命令 |
|------|------|-------------|
| curl | API 测试 | `curl --version` |
| VS Code | 代码编辑 | https://code.visualstudio.com/ |

---

## 步骤 1: 克隆代码库

```bash
# 克隆 Git 仓库（假设代码已推送）
git clone https://github.com/your-org/webjuchao.git
cd webjuchao

# 切换到功能分支
git checkout 1-pdf-announcement-scraper
```

**项目结构预览**:
```
webjuchao/
├── backend/              # 后端代码
│   ├── api/             # API 服务
│   ├── scrapers/        # 爬虫模块
│   ├── models/          # 数据模型
│   ├── utils/           # 工具函数
│   └── tests/           # 测试代码
├── frontend/            # 前端代码
│   ├── index.html
│   ├── css/
│   └── js/
├── data/                # 数据缓存目录
├── requirements.txt     # Python 依赖
└── README.md
```

---

## 步骤 2: 配置 Python 环境

### 方式 A: 使用虚拟环境（推荐）

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# 确认虚拟环境已激活（命令行前应显示 (venv)）
```

### 方式 B: 使用 Conda（可选）

```bash
# 创建 Conda 环境
conda create -n webjuchao python=3.11

# 激活环境
conda activate webjuchao
```

---

## 步骤 3: 安装依赖

```bash
# 升级 pip 到最新版本
pip install --upgrade pip

# 安装项目依赖
pip install -r backend/requirements.txt

# 验证安装（应列出 fastapi, scrapy, pydantic 等）
pip list | grep -E "fastapi|scrapy|pydantic"
```

**requirements.txt 内容示例**:
```txt
fastapi==0.109.0
uvicorn[standard]==0.27.0
pydantic==2.5.3
httpx==0.26.0
scrapy==2.11.0
pandas==2.1.4
pytest==7.4.3
pytest-asyncio==0.21.1
```

---

## 步骤 4: 配置环境变量

创建 `.env` 文件（后端根目录）：

```bash
# 复制环境变量模板
cp backend/.env.example backend/.env

# 编辑 .env 文件
nano backend/.env  # 或使用其他编辑器
```

**.env 文件内容**:
```ini
# API 配置
API_HOST=0.0.0.0
API_PORT=8000
API_DEBUG=true

# 数据源配置
CNINFO_API_BASE_URL=https://webapi.cninfo.com.cn/api/sysapi/p_sysapi1090
REQUEST_MIN_DELAY=1.0
REQUEST_MAX_DELAY=2.0

# 文件缓存配置
CACHE_DIR=data/cache
CACHE_TTL_DAYS=7

# 日志配置
LOG_LEVEL=INFO
LOG_FILE=logs/app.log

# 可选：API 认证（如果数据源需要）
# CNINFO_API_KEY=your_api_key_here
```

---

## 步骤 5: 启动后端服务

### 开发模式（自动重载）

```bash
# 进入后端目录
cd backend

# 启动 FastAPI 服务（热重载）
uvicorn api.app:app --reload --host 0.0.0.0 --port 8000
```

**预期输出**:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [12345] using WatchFiles
INFO:     Started server process [12346]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### 生产模式（推荐用于部署）

```bash
# 使用多个工作进程
uvicorn api.app:app --host 0.0.0.0 --port 8000 --workers 4
```

---

## 步骤 6: 访问 API 文档

打开浏览器访问以下地址：

1. **Swagger UI（交互式文档）**: http://localhost:8000/docs
   - 提供所有 API 端点的可视化测试界面
   - 可以直接在浏览器中发送请求并查看响应

2. **ReDoc（美观的文档）**: http://localhost:8000/redoc
   - 适合阅读和打印的 API 文档

3. **健康检查**: http://localhost:8000/api/v1/health
   - 快速验证服务是否正常运行

---

## 步骤 7: 首次查询测试

### 方式 A: 使用 Swagger UI（推荐新手）

1. 访问 http://localhost:8000/docs
2. 展开 `POST /api/v1/announcements/query`
3. 点击 "Try it out"
4. 填入示例数据：
   ```json
   {
     "stock_codes": ["000001"],
     "start_date": "2024-01-01",
     "end_date": "2024-01-31",
     "source_type": "listing"
   }
   ```
5. 点击 "Execute"
6. 查看响应结果

### 方式 B: 使用 curl（命令行）

```bash
curl -X POST http://localhost:8000/api/v1/announcements/query \
  -H "Content-Type: application/json" \
  -d '{
    "stock_codes": ["000001"],
    "start_date": "2024-01-01",
    "end_date": "2024-01-31",
    "source_type": "listing"
  }'
```

### 方式 C: 使用 Python（脚本）

```python
import requests

url = "http://localhost:8000/api/v1/announcements/query"
payload = {
    "stock_codes": ["000001"],
    "start_date": "2024-01-01",
    "end_date": "2024-01-31",
    "source_type": "listing"
}

response = requests.post(url, json=payload)
print(response.json())
```

**预期响应示例**:
```json
{
  "announcements": [
    {
      "id": "listing_20240115_000001_001",
      "title": "平安银行股份有限公司关于...的公告",
      "stock_code": "000001",
      "stock_name": "平安银行",
      "publish_date": "2024-01-15",
      "announcement_type": "general",
      "pdf_url": "http://static.cninfo.com.cn/finalpage/xxx.pdf",
      "source_type": "listing",
      "fetch_time": "2026-02-08T14:30:00Z"
    }
  ],
  "total_count": 1,
  "status": "success",
  "query_time_ms": 3456
}
```

---

## 步骤 8: 启动前端界面

### 静态文件服务（简单方式）

```bash
# 使用 Python 内置 HTTP 服务器
cd frontend
python -m http.server 3000

# 访问 http://localhost:3000
```

### 使用 Live Server（VS Code 扩展）

1. 安装 VS Code 扩展 "Live Server"
2. 右键点击 `frontend/index.html`
3. 选择 "Open with Live Server"
4. 浏览器自动打开 http://localhost:5500

### 使用 Nginx（生产环境）

```nginx
server {
    listen 80;
    server_name localhost;

    # 前端静态文件
    location / {
        root /path/to/webjuchao/frontend;
        index index.html;
        try_files $uri $uri/ /index.html;
    }

    # 反向代理后端 API
    location /api/ {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## 步骤 9: 前端界面操作

### 查询公告

1. 打开前端页面（如 http://localhost:3000）
2. 在"股票代码"输入框填入：`000001`
3. 在"开始日期"选择：`2024-01-01`
4. 在"结束日期"选择：`2024-01-31`
5. 在"公告类型"下拉菜单选择：`深沪北上市公司公告`
6. 点击"查询"按钮
7. 等待加载（通常 3-10 秒）
8. 查看结果表格

### 导出结果

1. 完成查询后，点击"导出结果"按钮
2. 选择导出格式（CSV 或 Excel）
3. 浏览器自动下载文件
4. 使用 Excel 或文本编辑器打开查看

---

## 步骤 10: 运行测试

### 单元测试

```bash
# 运行所有单元测试
cd backend
pytest tests/unit -v

# 运行特定测试文件
pytest tests/unit/test_validators.py -v

# 运行特定测试函数
pytest tests/unit/test_validators.py::test_validate_stock_code -v

# 查看测试覆盖率
pytest --cov=backend --cov-report=html
```

### 集成测试

```bash
# 运行 API 集成测试
pytest tests/integration -v

# 使用测试数据库（如果配置了）
pytest tests/integration --env=test -v
```

### Scrapy 契约测试

```bash
# 运行 Scrapy 契约测试
cd backend
scrapy check

# 运行特定爬虫的契约测试
scrapy check cninfo
```

**预期输出**:
```
----------------------------------------------------------------------
Ran 3 contracts in 0.234s

OK
```

---

## 常见问题排查

### 问题 1: `ModuleNotFoundError: No module named 'fastapi'`

**原因**: 依赖未正确安装或虚拟环境未激活

**解决方案**:
```bash
# 确认虚拟环境已激活
which python  # Linux/macOS
where python  # Windows

# 重新安装依赖
pip install -r backend/requirements.txt
```

---

### 问题 2: 端口 8000 已被占用

**错误信息**: `[Errno 48] Address already in use`

**解决方案**:
```bash
# 方式 A: 更换端口
uvicorn api.app:app --port 8001

# 方式 B: 杀死占用进程（Linux/macOS）
lsof -ti:8000 | xargs kill -9

# 方式 B: 杀死占用进程（Windows）
netstat -ano | findstr :8000
taskkill /PID <PID号> /F
```

---

### 问题 3: 查询返回 503 错误

**错误信息**: `{"code": 503, "message": "数据源服务暂时不可用"}`

**可能原因**:
1. 巨潮资讯 API 暂时不可用
2. 网络连接问题
3. API 请求过于频繁被限流

**解决方案**:
```bash
# 1. 检查网络连接
curl https://webapi.cninfo.com.cn

# 2. 增加请求延迟（修改 .env 文件）
REQUEST_MIN_DELAY=2.0
REQUEST_MAX_DELAY=4.0

# 3. 等待几分钟后重试
```

---

### 问题 4: 前端无法连接后端

**错误信息**: `Failed to fetch` 或 `CORS error`

**解决方案**:
1. 确认后端服务正在运行（访问 http://localhost:8000/api/v1/health）
2. 检查前端 API 基础 URL 配置（`frontend/js/api.js`）:
   ```javascript
   const API_BASE_URL = "http://localhost:8000";  // 确保端口正确
   ```
3. 如果是 CORS 错误，确认后端已配置 CORS 中间件（FastAPI）:
   ```python
   from fastapi.middleware.cors import CORSMiddleware
   app.add_middleware(CORSMiddleware, allow_origins=["*"])
   ```

---

### 问题 5: 测试失败

**错误信息**: `AssertionError` 或 `Test failed`

**解决方案**:
```bash
# 1. 查看详细错误信息
pytest tests/unit/test_xxx.py -v -s

# 2. 重新安装测试依赖
pip install pytest pytest-asyncio pytest-cov

# 3. 清理缓存后重试
pytest --cache-clear
```

---

## 下一步

恭喜！你已成功运行PDF公告数据采集与展示系统。接下来可以：

1. **阅读代码**: 
   - 从 `backend/api/app.py` 开始理解 API 结构
   - 查看 `backend/adapters/` 了解数据源适配器

2. **自定义配置**:
   - 修改 `.env` 文件调整请求延迟、缓存策略等
   - 添加新的数据源（参考 [data-source-adapters.md](./contracts/data-source-adapters.md)）

3. **扩展功能**:
   - 实现批量股票查询（User Story 4）
   - 添加 Excel 导出功能（当前仅支持 CSV）
   - 实现查询历史记录（使用 SQLite）

4. **部署到生产**:
   - 使用 Docker 容器化
   - 配置 Nginx 反向代理
   - 设置 Supervisor 进程管理

5. **学习资源**:
   - [FastAPI 官方文档](https://fastapi.tiangolo.com/)
   - [Scrapy 官方文档](https://docs.scrapy.org/)
   - [项目完整文档](./plan.md)

---

## 贡献指南

欢迎贡献代码！请遵循以下流程：

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交代码 (`git commit -m 'Add some amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 开启 Pull Request

---

## 支持与反馈

- **问题反馈**: [GitHub Issues](https://github.com/your-org/webjuchao/issues)
- **功能建议**: [GitHub Discussions](https://github.com/your-org/webjuchao/discussions)
- **邮件联系**: support@example.com

---

## License

本项目采用 MIT 许可证。详见 [LICENSE](../LICENSE) 文件。
