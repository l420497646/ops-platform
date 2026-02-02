# AI Ops Platform - 项目速览文档

> 本文档用于AI大模型快速理解项目情况，结构化呈现核心信息。

## 📋 项目概览

| 属性 | 值 |
|------|------|
| **项目名称** | AI Ops Platform (智能运维平台) |
| **项目类型** | 多源告警智能分析系统 |
| **当前状态** | 初级阶段完成，可部署 |
| **开发模式** | 前后端分离 |
| **代码语言** | 中文注释 + 英文代码 |

## 🛠 技术栈

### 后端
```
框架: Django 4.x + Django REST Framework
认证: JWT (Simple JWT)
WebSocket: Django Channels + Redis
数据库: SQLite(开发) / PostgreSQL / MySQL
缓存: Redis / LocMem
任务队列: Celery (预留)
```

### 前端
```
框架: React 18 + Vite
状态管理: React Context
HTTP客户端: Axios
UI组件: 原生CSS + 自定义
图表: Chart.js (预留)
```

### 部署
```
容器化: Docker + Docker Compose
服务编排: 多环境支持 (开发/生产/简化)
监控栈: Prometheus + Grafana (可选)
```

## 📁 项目结构

```
ops-platform/
├── backend/                    # Django后端
│   ├── ops_platform/          # Django项目配置
│   │   ├── settings.py        # 主配置 (支持MySQL/PostgreSQL/SQLite)
│   │   ├── urls.py            # URL路由
│   │   ├── asgi.py            # ASGI配置 (WebSocket支持)
│   │   ├── wsgi.py            # WSGI配置
│   │   └── exceptions.py      # 自定义异常处理
│   ├── alerts/                # 告警管理模块
│   │   ├── models.py          # Alert, User, AlertHistory模型
│   │   ├── serializers.py     # DRF序列化器
│   │   ├── normalizers.py     # 多源告警格式标准化
│   │   ├── schema.py          # Common Alert Schema定义
│   │   ├── views.py           # API视图
│   │   ├── consumers.py       # WebSocket消费者
│   │   └── urls.py            # 路由配置
│   ├── ai_analysis/           # AI分析模块
│   │   ├── engine.py          # AI分析引擎 (主入口)
│   │   ├── classifiers.py     # 告警分类器
│   │   ├── correlation.py     # 告警关联分析
│   │   ├── summarizer.py      # 告警摘要生成
│   │   ├── analyzers.py       # 根因分析器
│   │   └── views.py           # API视图
│   └── integrations/          # 第三方集成模块
│       ├── clients/           # 告警源客户端
│       │   ├── base.py        # 客户端基类
│       │   ├── prometheus.py  # Prometheus Alertmanager客户端
│       │   ├── grafana.py     # Grafana Alerting客户端
│       │   └── huawei.py      # 华为云CES客户端
│       ├── models.py          # SourceCredential, WebhookEndpoint
│       ├── views.py           # API视图
│       └── serializers.py     # 序列化器
├── frontend/                  # React前端
│   ├── src/
│   │   ├── main.jsx          # 应用入口
│   │   ├── App.jsx           # 根组件
│   │   ├── components/       # 通用组件
│   │   │   ├── Layout.jsx    # 布局组件
│   │   │   ├── AlertTable.jsx # 告警表格
│   │   │   ├── StatCard.jsx   # 统计卡片
│   │   │   └── SeverityChart.jsx # 严重级别图表
│   │   ├── pages/            # 页面组件
│   │   │   ├── Dashboard.jsx # 仪表盘
│   │   │   ├── AlertList.jsx  # 告警列表
│   │   │   ├── AlertDetail.jsx # 告警详情
│   │   │   ├── Integration.jsx # 集成管理 ⭐已修复
│   │   │   ├── Analytics.jsx  # 分析报告
│   │   │   └── Settings.jsx   # 系统设置
│   │   ├── services/         # 服务层
│   │   │   ├── api.js        # API封装
│   │   │   └── websocket.js  # WebSocket服务
│   │   └── context/          # 状态管理
│   │       └── AlertContext.jsx
│   └── nginx.conf            # Nginx配置
├── docker-compose.yml         # 完整部署 (含数据库/Redis/ES/监控)
├── docker-compose.minimal.yml # 简化部署 (仅前后端)
├── docker-compose.production.yml # 生产部署
├── .env.mysql.example         # MySQL环境变量模板
├── .env.postgres.example      # PostgreSQL环境变量模板
└── DEPLOYMENT.md              # 部署指南
```

## 🔗 API端点

### 告警管理 `/api/v1/alerts/`
| 方法 | 端点 | 功能 |
|------|------|------|
| GET | / | 告警列表 |
| GET | /{id}/ | 告警详情 |
| POST | / | 创建告警 |
| POST | /acknowledge/ | 批量确认 |
| GET | /stats/ | 告警统计 |
| GET | /active/ | 活跃告警 |
| GET | /health/ | 健康检查 ✅ |

### AI分析 `/api/v1/ai/`
| 方法 | 端点 | 功能 |
|------|------|------|
| POST | /analyze/ | 单个告警分析 |
| POST | /analyze/batch/ | 批量分析 |
| POST | /correlate/ | 关联分析 |
| POST | /summarize/ | 摘要生成 |

### 集成管理 `/api/v1/integrations/sources/`
| 方法 | 端点 | 功能 |
|------|------|------|
| GET | / | 集成列表 ⭐已修复 |
| POST | / | 创建集成 ⭐已修复 |
| POST | /test/ | 测试连接 ⭐已修复 |

### Webhook接收
| 方法 | 端点 | 功能 |
|------|------|------|
| POST | /webhook/prometheus/ | Prometheus Webhook |
| POST | /webhook/grafana/ | Grafana Webhook |
| POST | /webhook/huawei/ | 华为云 Webhook |
| POST | /webhook/generic/ | 通用 Webhook |

## 🎯 核心功能状态

### ✅ 已完成功能
- 多源告警接收与标准化
- 告警分类 (类型/优先级/领域)
- 告警关联分析
- 告警摘要生成
- 根因分析
- 实时告警推送 (WebSocket)
- 集成管理 (Prometheus/Grafana/华为云)
- 前后端认证 (JWT)
- 多环境Docker部署

### 🔧 已知问题/待优化
1. **认证问题**: DEBUG模式已临时禁用JWT认证，需在生产环境重新启用
2. **数据库**: 当前使用SQLite，生产环境需切换为MySQL/PostgreSQL
3. **监控栈**: 完整监控栈需单独部署
4. **前端集成页面**: 刚修复数据展示问题

## 🚀 启动方式

### 完整部署 (含数据库)
```bash
docker-compose up -d
# 后端: http://localhost:8000
# 前端: http://localhost:80
# Grafana: http://localhost:3000
# Prometheus: http://localhost:9090
```

### 简化部署 (仅前后端，外部数据库)
```bash
# 使用MySQL
cp .env.mysql.example .env
# 编辑.env填入数据库连接信息
docker-compose -f docker-compose.minimal.yml up -d
# 后端: http://localhost:8000
# 前端: http://localhost:80
```

### 本地开发
```bash
# 后端
cd backend
python3 manage.py runserver 0.0.0.0:8000

# 前端
cd frontend
npm run dev
```

## 📊 数据模型

### Alert (告警)
```
id, title, description, severity, status, source
source_type, fingerprint, labels, annotations
starts_at, ends_at, resolved_at
created_at, updated_at
```

### SourceCredential (集成凭据)
```
id, source (unique), name, credentials (JSON)
is_active, expires_at
```

### WebhookEndpoint (Webhook端点)
```
id, source, name, endpoint_url, secret_key
is_enabled, verify_ssl
```

## ⚙️ 配置说明

### 数据库配置
```bash
# SQLite (开发)
USE_SQLITE=true

# MySQL (生产)
DATABASE_ENGINE=django.db.backends.mysql
DATABASE_HOST=mysql.example.com
DATABASE_PORT=3306
DATABASE_NAME=ops_platform
DATABASE_USER=ops_user
DATABASE_PASSWORD=your_password

# PostgreSQL (生产)
DATABASE_ENGINE=django.db.backends.postgresql
```

### 缓存配置
```bash
# Redis (生产)
USE_REDIS=true
REDIS_HOST=redis.example.com
REDIS_PORT=6379

# LocMem (开发)
USE_REDIS=false
```

## 🔐 测试账号

| 服务 | 用户名 | 密码 |
|------|--------|------|
| 后端API | admin@example.com | admin123 |
| Grafana | admin | admin |

## 📝 最近更新

- ✅ 修复集成管理页面数据展示问题
- ✅ 添加Grafana集成功能
- ✅ 修复后端create
- ✅ 方法缺失修正serializer字段名不匹配问题
- ✅ 添加配置模板自动填充功能
- ✅ 添加JSON语法验证和错误提示
- ✅ 创建简化版docker-compose.minimal.yml支持外部数据库

## 🆘 常见问题

### Q: 前端显示"认证失败"?
A: 当前DEBUG模式已禁用认证，直接使用即可

### Q: 数据库连接失败?
A: 检查.env中的数据库配置，确保数据库已创建

### Q: 如何添加新的告警源?
A: 在backend/integrations/clients/下创建新的客户端类，继承BaseAlertClient

### Q: 如何测试添加集成?
A: 使用API测试或访问前端页面:
```bash
curl -X POST http://localhost:8000/api/v1/integrations/sources/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Grafana 测试",
    "source": "grafana",
    "credentials": {"base_url": "...", "api_token": "..."},
    "is_active": true
  }'
```

---

> 文档更新时间: 2024-01-30
