# AI Ops Platform - 系统架构文档 / System Architecture Document

> AI Ops Platform - 智能运维平台架构设计 / Architecture Design for Intelligent Operations Platform

## 概述 / Overview

AI Ops Platform 是一个智能运维平台，提供多源告警接收、AI 分析、实时监控等功能。

AI Ops Platform is an intelligent operations platform providing multi-source alert reception, AI analysis, and real-time monitoring.

**当前版本 / Current Version**: v1.0.0
**最后更新 / Last Updated**: 2024-01-29
**开发状态 / Development Status**: 开发完成，可用于演示 / Development Complete, Ready for Demo

---

## 技术栈 / Technology Stack

### 后端 / Backend

| 技术 Technology | 版本 Version | 用途 Purpose |
|----------------|--------------|--------------|
| Django | 4.2 | Web 框架 / Web Framework |
| Django REST Framework | 3.14 | REST API 框架 / REST API Framework |
| Django Channels | 4.0 | WebSocket 支持 / WebSocket Support |
| SQLite | 3+ | 开发数据库 / Development Database |
| PostgreSQL | 14+ (推荐) | 生产数据库 / Production Database (Recommended) |
| Redis | 7+ (可选) | 缓存和 Celery Broker / Cache & Celery Broker (Optional) |
| Elasticsearch | 8+ (可选) | 日志和搜索 / Logging & Search (Optional) |
| Celery | 5.3 | 异步任务 / Async Tasks (Optional) |

### 前端 / Frontend

| 技术 Technology | 版本 Version | 用途 Purpose |
|----------------|--------------|--------------|
| React | 18.2 | UI 框架 / UI Framework |
| Vite | 5.0 | 构建工具 / Build Tool |
| React Router | 6.20 | 路由管理 / Routing |
| Axios | 1.6 | HTTP 客户端 / HTTP Client |
| date-fns | 2.30 | 日期处理 / Date Handling |
| Socket.io Client | 4.7 | WebSocket 客户端 / WebSocket Client |
| Recharts | 2.10 | 图表库 / Chart Library |

### 基础设施 / Infrastructure

| 技术 Technology | 用途 Purpose |
|----------------|--------------|
| Docker | 容器化 / Containerization |
| Docker Compose | 本地编排 / Local Orchestration |
| Gunicorn | WSGI 服务器 / WSGI Server (Production) |
| Daphne | ASGI 服务器 / ASGI Server (WebSocket) |
| Nginx | 反向代理 / Reverse Proxy (Production) |

---

## 模块设计 / Module Design

### 1. 告警接收模块 / Alert Reception Module

```
integrations/
├── clients/
│   ├── __init__.py
│   ├── base.py              # 基础客户端类 / Base Client Class
│   │   ├── CircuitBreaker   # 熔断器模式 / Circuit Breaker Pattern
│   │   ├── ClientConfig     # 客户端配置 / Client Configuration
│   │   └── AlertPayload     # 告警载荷结构 / Alert Payload Structure
│   ├── prometheus.py        # Prometheus Alertmanager API v2
│   │   └── PrometheusClient # Prometheus 客户端实现
│   ├── grafana.py           # Grafana Alerting API
│   │   └── GrafanaClient    # Grafana 客户端实现
│   └── huawei.py            # Huawei Cloud CES API
│       └── HuaweiClient     # 华为云客户端实现
└── tests/
    └── test_clients.py      # 客户端单元测试 / Client Unit Tests
```

**关键特性 / Key Features:**
- Circuit Breaker Pattern - 熔断器模式，防止级联故障
- Automatic Retry - 自动重试机制
- Rate Limiting - 速率限制
- Configurable Timeout - 可配置超时

### 2. 告警管理模块 / Alert Management Module

```
alerts/
├── __init__.py
├── schema.py                # 统一告警Schema / Unified Alert Schema
│   └── NormalizedAlert      # 规范化告警数据类
├── normalizers.py           # 告警转换器 / Alert Transformers
│   ├── PrometheusNormalizer
│   ├── GrafanaNormalizer
│   └── HuaweiNormalizer
├── models.py                # Django 数据模型 / Django Models
│   ├── Alert               # 告警实体 / Alert Entity
│   ├── AlertHistory        # 告警历史 / Alert History
│   └── IntegrationConfig   # 集成配置 / Integration Config
├── serializers.py           # DRF 序列化器 / DRF Serializers
├── views.py                 # API 视图 / API Views (470+ lines)
├── urls.py                  # 路由配置 / URL Routing (40+ lines)
├── consumers.py             # WebSocket 消费者 / WebSocket Consumers
└── tests/
    ├── test_normalizer.py  # 规范化器测试
    └── __init__.py
```

**数据模型 / Data Models:**

```python
# Alert 告警
- id: UUID                   # 告警唯一标识
- title: str                 # 告警标题
- description: str           # 告警描述
- severity: str              # 严重程度 (critical/warning/info)
- status: str                # 状态 (firing/pending/resolved/acknowledged)
- source: str                # 数据源 (prometheus/grafana/huawei_cloud)
- entity_type: str           # 实体类型
- entity_id: str             # 实体ID
- labels: JSON               # 标签
- annotations: JSON          # 注解
- starts_at: DateTime        # 开始时间
- ends_at: DateTime          # 结束时间
- created_at: DateTime       # 创建时间
- updated_at: DateTime       # 更新时间
```

### 3. AI 分析模块 / AI Analysis Module

```
ai_analysis/
├── __init__.py
├── engine.py                # 主分析引擎 / Main Analysis Engine (826 lines)
│   └── AIAnalysisEngine    # AI分析主引擎类
├── classifiers.py           # 告警分类器 / Alert Classifier (702 lines)
│   └── AlertClassifier     # 基于规则的分类器
├── correlation.py           # 告警关联器 / Alert Correlator (450+ lines)
│   ├── EntityCorrelator    # 实体关联
│   ├── TimeCorrelator      # 时间关联
│   └── PatternCorrelator   # 模式关联
├── summarizer.py            # 告警摘要生成器 / Summarizer (300+ lines)
│   └── AlertSummarizer     # 摘要生成实现
├── analyzers.py             # 根因分析器 / Root Cause Analyzer (150+ lines)
│   └── RootCauseAnalyzer   # 根因分析实现
└── tests/
    └── test_ai_analysis.py # AI分析模块测试 (24 tests)
```

**AI 功能 / AI Features:**

| 功能 Function | 说明 Description | 算法 Algorithm |
|--------------|-----------------|----------------|
| 告警分类 | 性能/可用性/安全/容量 | Rule-based / 基于规则 |
| 关联分析 | 实体/时间/模式关联 | Entity/Time/Pattern Matching |
| 摘要生成 | 告警摘要生成 | Template-based / 模板生成 |
| 根因分析 | 根因识别和修复建议 | Heuristic / 启发式 |

### 4. 前端模块 / Frontend Module

```
frontend/src/
├── main.jsx                 # 应用入口 / Application Entry Point
├── App.jsx                  # 根组件 / Root Component
├── App.css                  # 应用样式 / App Styles
├── index.css                # 全局样式 / Global Styles
│   ├── Variables           # CSS 变量
│   ├── Reset               # 重置样式
│   ├── Components          # 通用组件样式
│   └── Dark Theme          # 深色主题 / Dark Theme Support
├── components/              # 通用组件 / Common Components
│   ├── Layout.jsx/css      # 主布局 (侧边栏+顶部栏)
│   ├── StatCard.jsx/css    # 统计卡片
│   ├── AlertTable.jsx/css  # 告警表格
│   └── SeverityChart.jsx   # 严重程度图表
├── pages/                   # 页面组件 / Page Components
│   ├── Dashboard.jsx/css   # 仪表盘首页
│   ├── AlertList.jsx/css   # 告警列表
│   ├── AlertDetail.jsx/css # 告警详情
│   ├── Integration.jsx/css # 集成管理
│   ├── Analytics.jsx/css   # 分析报告
│   └── Settings.jsx/css    # 系统设置 (含深色主题)
├── services/                # API 服务 / API Services
│   ├── api.js              # REST API 封装
│   └── websocket.js        # WebSocket 服务 (开发环境简化)
├── context/                 # 状态管理 / State Management
│   └── AlertContext.jsx    # 告警状态上下文
└── hooks/                   # 自定义 Hooks (可选)
    └── useAlerts.js        # 告警相关 Hook
```

---

## 数据流 / Data Flow

### 告警接收流程 / Alert Reception Process

```
1. Webhook/API 接收 / Webhook/API Reception
   ↓
2. 验证和认证 / Validation & Authentication
   ↓
3. 规范化 / Normalization
   - 转换为统一格式 / Convert to unified format
   ↓
4. 去重 / Deduplication
   ↓
5. 保存到数据库 / Save to Database
   ↓
6. AI 分析 (异步) / AI Analysis (Async)
   ↓
7. WebSocket 推送 / WebSocket Push
   ↓
8. 前端更新 / Frontend Update
```

### AI 分析流程 / AI Analysis Process

```
┌─────────────────────────────────────┐
│         Alert Data / 告警数据         │
└──────────────────┬──────────────────┘
                   ↓
┌─────────────────────────────────────┐
│     分类器 / Classifier              │
│  - Performance / 性能               │
│  - Availability / 可用性             │
│  - Security / 安全                   │
│  - Capacity / 容量                   │
└──────────────────┬──────────────────┘
                   ↓
┌─────────────────────────────────────┐
│     关联器 / Correlator              │
│  - Entity / 实体关联                 │
│  - Time / 时间关联                   │
│  - Pattern / 模式关联                │
└──────────────────┬──────────────────┘
                   ↓
┌─────────────────────────────────────┐
│     摘要生成器 / Summarizer          │
│  - 生成告警摘要                      │
│  - Generate alert summary            │
└──────────────────┬──────────────────┘
                   ↓
┌─────────────────────────────────────┐
│     根因分析器 / Root Cause Analyzer │
│  - 识别根因                          │
│  - 提供修复建议                       │
└──────────────────┬──────────────────┘
                   ↓
         Storage / 存储结果
```

---

## 开发环境配置 / Development Environment Configuration

### 本地开发 / Local Development

```bash
# 后端 Backend
cd backend
python3 manage.py migrate --run-syncdb
USE_REDIS=false python3 manage.py runserver 0.0.0.0:8000

# 前端 Frontend
cd frontend
npm install
npm run dev
```

### 技术选型说明 / Technology Selection Rationale

| 组件 Component | 选择 Choice | 原因 Reason |
|---------------|-------------|-------------|
| 数据库 (开发) | SQLite | 零配置，无需外部服务 |
| 缓存 (开发) | Local Memory | 开发环境简化 |
| WebSocket (开发) | 禁用 | 需 daphne 服务器 |
| 数据库 (生产) | PostgreSQL + TimescaleDB | 时序数据优化 |
| 缓存 (生产) | Redis | 高性能缓存 |
| WebSocket (生产) | Daphne | ASGI 服务器 |

---

## 性能考虑 / Performance Considerations

### 后端优化 / Backend Optimization

- 数据库索引 / Database Indexing: 复合索引优化查询
- 查询优化 / Query Optimization: select_related, prefetch_related
- 缓存策略 / Caching: Redis 缓存热点数据
- 异步处理 / Async Processing: Celery 处理 AI 分析

### 前端优化 / Frontend Optimization

- 代码分割 / Code Splitting: Vite 自动代码分割
- 懒加载 / Lazy Loading: 路由级别懒加载
- WebSocket 实时更新 / Real-time Updates
- 分页 / Pagination: 列表分页加载

---

## 安全考虑 / Security Considerations

### 认证和授权 / Authentication & Authorization

| 环境 Environment | 认证方式 Authentication |
|-----------------|------------------------|
| 开发 / Development | 无认证 (AllowAny) |
| 生产 / Production | JWT Token + Session |

### 数据安全 / Data Security

- HTTPS/TLS 加密传输
- 敏感信息加密存储
- API 密钥管理

### 应用安全 / Application Security

- 输入验证 (Django Forms/Serializers)
- SQL 注入防护 (Django ORM)
- XSS 防护 (React 自动转义)
- CORS 配置 (django-cors-headers)

---

## 扩展性 / Scalability

### 水平扩展 / Horizontal Scaling

- Django 无状态设计
- Redis 集群支持
- PostgreSQL 主从复制

### 微服务准备 / Microservice Ready

- 模块化设计
- API 版本管理 (/api/v1/)
- 服务发现兼容

---

## 深色主题 / Dark Theme

前端完整支持深色主题，包含以下组件：

Frontend fully supports dark theme including:

- 侧边栏 / Sidebar: `#0f172a` → `#1e293b`
- 顶部栏 / Top Bar: `white` → `#1e293b`
- 主内容区 / Main Content: `#f5f6fa` → `#0f172a`
- 卡片组件 / Cards: `white` → `#1e293b`
- 文字颜色 / Text: `#333` → `#e2e8f0`

配置位置 / Configuration: `Settings.jsx` → Theme Selection

---

## 部署架构 / Deployment Architecture

### 开发环境 / Development Environment

```
本地主机 / Local Host
├── Backend (8000)
│   ├── SQLite
│   └── In-Memory Cache
└── Frontend (3000)
    └── Vite Dev Server
```

### 生产环境 / Production Environment

```
Nginx (80/443)
├── Frontend (Static)
│   └── /var/www/ops-platform/
└── Backend (Proxy)
    ├── Gunicorn (8000)
    ├── Daphne (8001, WebSocket)
    ├── PostgreSQL
    ├── Redis
    └── Elasticsearch
```

### Docker 部署 / Docker Deployment

```bash
# 开发 Development
docker-compose up -d

# 生产 Production
docker-compose -f docker-compose.production.yml up -d --build
```

---

## 监控和告警 / Monitoring & Alerting

### 监控端点 / Monitoring Endpoints

| 服务 Service | 端口 Port | 地址 URL |
|-------------|----------|----------|
| 应用 / Application | 8000 | http://localhost:8000 |
| 前端 / Frontend | 3000 | http://localhost:3000 |
| Prometheus | 9090 | http://localhost:9090 |
| Grafana | 3000 | http://localhost:3000 |
| Alertmanager | 9093 | http://localhost:9093 |

### 告警规则 / Alert Rules

- `HighErrorRate`: 错误率 > 5%
- `HighLatency`: P95 延迟 > 2s
- `ApplicationDown`: 服务不可用
- `DatabaseConnectionIssues`: 连接数过高

---

## 故障恢复 / Disaster Recovery

### 数据库恢复 / Database Recovery

- 自动备份 / Automatic Backup
- 时间点恢复 / Point-in-Time Recovery
- 主从切换 / Master-Slave Failover

### 应用恢复 / Application Recovery

- 健康检查 / Health Checks
- 自动重启 / Auto Restart
- 熔断降级 / Circuit Breaker Fallback

### 数据恢复 / Data Recovery

- 备份策略 / Backup Strategy: 每日全量 + 增量
- 保留周期 / Retention: 30 天
- RTO / 恢复时间目标: 1 小时
- RPO / 恢复点目标: 15 分钟

---

## 文件编码 / File Encoding

- Python 文件: UTF-8 with Chinese comments
- JavaScript 文件: UTF-8 with Chinese comments
- 配置文件: UTF-8
- 文档: UTF-8 (Markdown)

---

## 更新日志 / Changelog

### v1.0.0 (2024-01-29)

- ✅ 初始版本发布 / Initial Release
- ✅ 多源告警接收 / Multi-source Alert Reception
- ✅ AI 智能分析引擎 / AI Analysis Engine
- ✅ React 前端仪表盘 / React Frontend Dashboard
- ✅ 深色主题支持 / Dark Theme Support
- ✅ 开发环境简化配置 / Simplified Development Configuration
- ✅ 完整 REST API / Complete REST API

---

## 许可证 / License

MIT License - 详见 LICENSE 文件

---

*文档最后更新: 2024-01-29*
*Document Last Updated: 2024-01-29*
