# 部署指南

## 开发环境

```bash
# 安装依赖
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r backend/requirements.txt

# 启动开发服务器
uvicorn backend.api.app:app --reload --host 127.0.0.1 --port 8000
```

## 生产部署

### 方式一：Uvicorn + Supervisor (Linux)

**1. 安装依赖**
```bash
python3 -m venv /opt/webjuchao/.venv
source /opt/webjuchao/.venv/bin/activate
pip install -r backend/requirements.txt
```

**2. Supervisor 配置** (`/etc/supervisor/conf.d/webjuchao.conf`)
```ini
[program:webjuchao]
command=/opt/webjuchao/.venv/bin/uvicorn backend.api.app:app --host 127.0.0.1 --port 8000 --workers 2
directory=/opt/webjuchao
user=www-data
autostart=true
autorestart=true
stderr_logfile=/var/log/webjuchao/error.log
stdout_logfile=/var/log/webjuchao/access.log
```

**3. Nginx 反向代理** (`/etc/nginx/sites-available/webjuchao`)
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### 方式二：Docker (可选)

**Dockerfile**
```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "backend.api.app:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
```

```bash
docker build -t webjuchao .
docker run -d -p 8000:8000 --name webjuchao webjuchao
```

## 环境变量

| 变量名 | 默认值 | 说明 |
|--------|--------|------|
| API_HOST | 0.0.0.0 | 监听地址 |
| API_PORT | 8000 | 监听端口 |
| CACHE_TTL_DAYS | 7 | 缓存保留天数 |
| LOG_LEVEL | INFO | 日志级别 |
| DEBUG | false | 调试模式 |
