# AI Ops Platform - 智能运维平台 / Intelligent Operations Platform

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Django](https://img.shields.io/badge/Django-4.2-green.svg)](https://www.djangoproject.com/)
[![React](https://img.shields.io/badge/React-18-blue.svg)](https://reactjs.org/)

一个基于 AI 的智能运维平台，用于接收、处理和分析来自多个告警源的告警数据。

An AI-powered intelligent operations platform for receiving, processing, and analyzing alert data from multiple sources.

---

## ✨ 功能特性 / Features

- **多源告警接收 / Multi-source Alert Reception**: 支持 Prometheus Alertmanager、Grafana Alerting、Huawei Cloud CES
- **AI 智能分析 / AI Intelligent Analysis**: 自动告警分类、关联分析、根因识别
- **实时监控 / Real-time Monitoring**: WebSocket 实时告警推送 (开发环境简化支持)
- **可视化界面 / Visual Interface**: 现代化 React 前端仪表盘
- **完整 API / Complete API**: RESTful API + WebSocket 接口
- **深色主题 / Dark Theme**: 完整的深色模式支持

---

## 📊 当前开发状态 / Current Development Status

| 模块 | 状态 | Status |
|------|------|--------|
| 后端 API | ✅ 完成 | Backend API |
| 前端界面 | ✅ 完成 | Frontend UI |
| 告警接收 | ✅ 完成 | Alert Reception |
| AI 分析 | ✅ 完成 | AI Analysis |
| WebSocket | ⚠️ 开发环境简化 | WebSocket (Simplified in Dev) |
| 用户认证 | 🔲 待开发 | User Auth (Pending) |
| 完整部署 | 🔲 待完善 | Full Deployment (Pending) |

---

## 🚀 快速开始 / Quick Start

### 环境要求 / Environment Requirements

- Python 3.10+
- Node.js 18+
- SQLite (开发环境) / SQLite for development
- PostgreSQL + Redis (生产环境推荐 / Production recommended)

### 1. 开发环境启动 / Development Startup

```bash
# 后端 Backend
cd backend
python3 manage.py migrate
USE_REDIS=false python3 manage.py runserver 0.0.0.0:8000

# 前端 Frontend (新终端 new terminal)
cd frontend
npm install
npm run dev
```

**访问 / Access**: http://localhost:3000

**API 地址 / API**: http://localhost:8000

**健康检查 / Health Check**: http://localhost:8000/api/v1/alerts/health/

### 2. Docker 启动 (生产环境) / Docker Startup (Production)

```bash
# 开发环境 Development
docker-compose up -d

# 生产环境 Production
docker-compose -f docker-compose.production.yml up -d --build
```

**访问 / Access**: http://localhost

---

## 🏗️ 架构 / Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   Frontend (React + Vite)                   │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐        │
│  │Dashboard│  │Alerts   │  │Analytics│  │Settings │        │
│  └────┬────┘  └────┬────┘  └────┬────┘  └────┬────┘        │
└───────┼────────────┼────────────┼────────────┼─────────────┘
        │            │            │            │
        └────────────┴────────────┴────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                  Backend (Django 4.2)                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   REST API   │  │  WebSocket   │  │  AI Engine   │      │
│  │              │  │  (daphne)    │  │   (规则引擎)  │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└──────────────────────────┬─────────────────────────────────┘
                           │
         ┌─────────────────┼─────────────────┐
         ▼                 ▼                 ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   SQLite     │  │    Redis     │  │ Elasticsearch│
│  (开发/开发)  │  │  (生产/可选)  │  │  (生产/可选)  │
└──────────────┘  └──────────────┘  └──────────────┘
```

---

## 📁 项目结构 / Project Structure

```
ops-platform/
├── backend/                 # Django 后端 / Django Backend
│   ├── alerts/             # 告警管理 / Alert Management
│   │   ├── models.py       # 数据模型 / Data Models
│   │   ├── views.py        # API 视图 / API Views
│   │   ├── serializers.py  # 数据序列化 / Serializers
│   │   ├── urls.py         # 路由配置 / URL Routing
│   │   └── consumers.py    # WebSocket 消费者 / WebSocket
│   ├── ai_analysis/        # AI 分析引擎 / AI Analysis Engine
│   │   ├── engine.py       # 主分析引擎 / Main Engine
│   │   ├── classifiers.py  # 告警分类器 / Alert Classifier
│   │   ├── correlation.py  # 关联分析 / Correlation Analysis
│   │   └── summarizer.py   # 摘要生成 / Summarization
│   ├── integrations/       # 告警源集成 / Alert Source Integration
│   │   └── clients/        # 客户端实现 / Client Implementations
│   │       ├── prometheus.py
│   │       ├── grafana.py
│   │       └── huawei.py
│   └── ops_platform/       # Django 配置 / Django Settings
├── frontend/               # React 前端 / React Frontend
│   ├── src/
│   │   ├── components/     # 通用组件 / Common Components
│   │   │   ├── Layout.jsx  # 主布局 / Main Layout
│   │   │   ├── AlertTable.jsx
│   │   │   └── StatCard.jsx
│   │   ├── pages/          # 页面组件 / Page Components
│   │   │   ├── Dashboard.jsx
│   │   │   ├── AlertList.jsx
│   │   │   ├── AlertDetail.jsx
│   │   │   ├── Integration.jsx
│   │   │   ├── Analytics.jsx
│   │   │   └── Settings.jsx (含深色主题 / with Dark Theme)
│   │   ├── services/       # API 服务 / API Services
│   │   ├── context/        # 状态管理 / State Management
│   │   └── styles/         # 全局样式 / Global Styles
│   └── vite.config.js
├── monitoring/             # 监控配置 / Monitoring Config
├── docker-compose.yml      # Docker 开发环境 / Dev Environment
├── docker-compose.production.yml  # 生产环境 / Production
└── README.md
```

---

## 🔌 API 文档 / API Documentation

### 告警 API / Alert API

| 端点 Endpoint | 方法 Method | 说明 Description |
|--------------|-------------|-----------------|
| `/api/v1/alerts/` | GET | 告警列表 / Alert List |
| `/api/v1/alerts/` | POST | 创建告警 / Create Alert |
| `/api/v1/alerts/stats/` | GET | 告警统计 / Alert Statistics |
| `/api/v1/alerts/active/` | GET | 活跃告警 / Active Alerts |
| `/api/v1/alerts/{id}/` | GET | 告警详情 / Alert Detail |
| `/api/v1/alerts/{id}/acknowledge/` | POST | 确认告警 / Acknowledge |

### Webhook 端点 / Webhook Endpoints

| 端点 Endpoint | 方法 Method | 说明 Description |
|--------------|-------------|-----------------|
| `/api/v1/alerts/webhook/prometheus/` | POST | Prometheus Webhook |
| `/api/v1/alerts/webhook/grafana/` | POST | Grafana Webhook |
| `/api/v1/alerts/webhook/huawei/` | POST | Huawei Cloud Webhook |

### AI 分析端点 / AI Analysis Endpoints

| 端点 Endpoint | 方法 Method | 说明 Description |
|--------------|-------------|-----------------|
| `/api/v1/alerts/analyze/` | POST | AI 单个告警分析 / Single Alert Analysis |
| `/api/v1/alerts/analyze/batch/` | POST | AI 批量分析 / Batch Analysis |
| `/api/v1/alerts/correlate/` | POST | 告警关联分析 / Correlation Analysis |
| `/api/v1/alerts/summarize/` | POST | 告警摘要生成 / Summarization |

### 集成管理 / Integration Management

| 端点 Endpoint | 方法 Method | 说明 Description |
|--------------|-------------|-----------------|
| `/api/v1/alerts/integrations/` | GET | 集成列表 / Integration List |
| `/api/v1/alerts/integrations/` | POST | 创建集成 / Create Integration |
| `/api/v1/alerts/integrations/{id}/` | PUT | 更新集成 / Update Integration |
| `/api/v1/alerts/integrations/{id}/` | DELETE | 删除集成 / Delete Integration |

---

## 🧪 测试 / Testing

```bash
# 后端测试 Backend Tests
cd backend
python3 -m pytest alerts/tests/ ai_analysis/tests/ -v

# 前端测试 Frontend Tests
cd frontend
npm test
```

---

## 🔧 配置 / Configuration

### 环境变量 / Environment Variables

```bash
# 后端 Backend
SECRET_KEY=your-secret-key                    # Django 密钥
DATABASE_NAME=ops_platform                    # 数据库名
DATABASE_USER=postgres                        # 数据库用户
DATABASE_PASSWORD=your-password               # 数据库密码
REDIS_HOST=redis                              # Redis 主机
REDIS_PORT=6379                               # Redis 端口
ALLOWED_HOSTS=*                               # 允许的主机

# 开发环境 Development
USE_SQLITE=true                               # 使用 SQLite (开发)
USE_REDIS=false                               # 使用 Redis (生产)

# 前端 Frontend
VITE_API_URL=http://localhost:8000            # API 地址
```

### 开发环境配置 / Development Configuration

开发环境使用 SQLite 和本地内存缓存，无需外部服务：

```bash
USE_SQLITE=true USE_REDIS=false python3 manage.py runserver 0.0.0.0:8000
```

---

## 📦 部署 / Deployment

### Docker Compose (生产 / Production)

```bash
# 设置环境变量 Set environment variables
export SECRET_KEY=your-secret-key

# 启动 Start
docker-compose -f docker-compose.production.yml up -d

# 查看日志 View logs
docker-compose -f docker-compose.production.yml logs -f
```

### 手动部署 / Manual Deployment

```bash
# 后端 Backend
cd backend
pip install -r requirements.txt
python3 manage.py migrate --run-syncdb
gunicorn ops_platform.wsgi:application -b 0.0.0.0:8000

# 前端 Frontend
cd frontend
npm install
npm run build
# 使用 Nginx 或其他服务器提供静态文件
```

---

## 🎨 深色主题 / Dark Theme

系统支持完整的深色主题，可在系统设置中切换：

System supports complete dark theme, configurable in Settings:

```javascript
// 主题选项 Theme Options
- light  // 浅色 Light
- dark   // 深色 Dark
- auto   // 跟随系统 Follow System
```

---

## 📈 AI 分析功能 / AI Analysis Features

### 告警分类 / Alert Classification

| 分类 Type | 说明 Description |
|----------|-----------------|
| performance | 性能告警 (CPU/内存/磁盘/网络) |
| availability | 可用性告警 (服务宕机/超时) |
| security | 安全告警 (认证失败/权限问题) |
| capacity | 容量告警 (存储空间/连接数) |

### 关联分析 / Correlation Analysis

- **实体关联**: 同一主机/服务的告警
- **时间关联**: 短时间内连续告警
- **模式关联**: 相似告警模式

### 根因分析 / Root Cause Analysis

自动识别可能的根因并提供修复建议。

---

## 🤝 贡献 / Contributing

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

---

## 📄 许可证 / License

本项目采用 MIT 许可证 - 详见 LICENSE 文件

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 📞 联系方式 / Contact

- 项目维护者 / Maintainer: AI Ops Team
- 邮箱 / Email: ops-team@example.com

---

## 🏷️ 版本历史 / Changelog

### v1.0.0 (2024-01)

- ✅ 初始版本发布
- ✅ 多源告警接收 (Prometheus/Grafana/Huawei Cloud)
- ✅ AI 智能分析引擎
- ✅ React 前端仪表盘
- ✅ 完整 REST API
- ✅ 深色主题支持
- ✅ 开发环境简化配置
