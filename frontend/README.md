# PDF公告数据查询系统 - 前端

## 技术栈

- 纯 HTML/CSS/JavaScript
- Bootstrap 5 (CDN)

## 启动

前端为纯静态文件，可通过以下方式访问：

### 方式1: Python HTTP 服务器

```bash
cd frontend
python -m http.server 3000
```

访问 http://localhost:3000

### 方式2: 通过 FastAPI 静态文件服务

后端启动后，前端页面自动通过 FastAPI 提供服务。

## API 基础 URL

默认配置：`http://localhost:8000`

如需修改，编辑 `js/api.js` 中的 `API_BASE_URL` 常量。

## 目录结构

```
frontend/
├── index.html    # 主页面
├── css/
│   └── app.css   # 自定义样式
└── js/
    ├── api.js    # API 调用封装
    └── app.js    # 主应用逻辑
```
