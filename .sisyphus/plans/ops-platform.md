# 运维平台 - AI驱动的多源告警分析系统

## 摘要

> **快速概述**: 构建一个集成运维平台，接收来自 Prometheus Alertmanager、Grafana Alerting 和华为云 CES 的告警数据，并提供 AI 驱动的分类、关联分析和根因分析功能。技术栈包括：Django 3.2 后端、React 18 前端（Ant Design）、PostgreSQL + TimescaleDB 存储、WebSocket 实时更新。
>
> **交付物**:
> - Docker Compose 环境（PostgreSQL、Redis、Elasticsearch）
> - Django 后端项目（包含 alerts、ai_analysis、integrations 三个应用）
> - React 前端项目（Ant Design UI）
> - 三个告警源的 API 客户端
> - 通用告警 schema 规范化管道
> - AI 分析引擎（分类、关联、摘要生成）
> - React 告警仪表盘
> - JWT 认证和基于角色的访问控制
>
> **预估工作量**: 大型
> **并行执行**: 是的 - 4 个阶段
> **关键路径**: Docker 搭建 → 后端基础 → 告警客户端 → AI 管道 → 前端仪表盘

---

## 背景

### 原始需求
构建一个运维平台，包含：
- 前端：登录功能、侧边栏导航、AI 告警分析仪表盘
- 后端：Python3 Django 架构
- 告警源：通过 API 从 3 个平台读取（Prometheus Alertmanager、Grafana Alerting、华为云 CES）
- AI 分析：对告警进行智能分析
- 在自定义平台上展示

### 关键决策
- **Python 版本**: 3.6.8 配合 Django 3.2 LTS（不升级）
- **测试策略**: 使用 pytest 进行完整的 TDD 工作流
- **基础设施**: Docker Compose（PostgreSQL、Redis、Elasticsearch）
- **目录结构**: 独立的 frontend/ 和 backend/ 目录
- **实时更新**: Django Channels + WebSocket
- **认证方式**: JWT（使用 djangorestframework-simplejwt）

### 研究发现
- **Prometheus**: API v2 接口 `/api/v2/alerts`，Basic Auth，基于指纹的去重
- **Grafana**: 服务账户令牌认证，`/api/prometheus/grafana/api/v1/rules`
- **华为云**: AK/SK 认证，`/V1.0/{project_id}/alarms`，SMN Webhook
- **通用告警 Schema**: 用于跨来源的数据规范化
- **AI 管道**: 去噪 → 分类 → 关联 → 根因分析

### Metis 审查 - 应用的安全边界
- 不添加额外的告警源（第二阶段）
- 不实现预测性告警（需要历史数据）
- 不添加短信/语音/移动端（第二阶段）
- 仅使用 Python 3.6 兼容的依赖项
- API 客户端必须实现熔断器模式
- 所有 AI 组件必须有基于规则的回退方案

---

## 工作目标

### 核心目标
1. 实时接收来自 Prometheus、Grafana、华为云 CES 的告警
2. 将所有告警规范化到通用告警 Schema
3. 应用 AI 驱动的分析（分类、关联、根因分析）
4. 在 React 仪表盘中通过 WebSocket 实时展示告警
5. 提供 JWT 认证和基于角色的访问控制

### 具体交付物
- `docker-compose.yml`（PostgreSQL、Redis、Elasticsearch）
- `backend/` Django 项目（alerts、ai_analysis、integrations 应用）
- `frontend/` React 项目（Ant Design UI）
- 三个告警源的 API 客户端
- 规范化管道（通用告警 Schema）
- AI 分析引擎（分类、关联、摘要生成）
- WebSocket 端点用于实时流传输
- JWT 认证系统

### 完成定义
- [ ] 成功从 3 个告警源接收告警
- [ ] 告警在接收后 2 秒内显示在 React 仪表盘中
- [ ] AI 分类准确率 > 85%
- [ ] WebSocket 更新在服务器处理后 1 秒内到达
- [ ] 所有测试通过（关键路径 80% 覆盖率）
- [ ] Docker Compose 成功启动所有服务

### 必须包含
- Django 3.2 + DRF 后端
- React 18 + Ant Design v5 前端
- 3 个告警源的告警接收
- 通用告警 Schema 规范化
- AI 分类（critical/warning/info）
- 实时 WebSocket 更新
- JWT 认证
- Docker Compose 环境
- 完整的 TDD 测试覆盖率

### 必须不包含（安全边界）
- **额外的告警源**（第二阶段）
- **预测性告警**（需要历史数据）
- **短信/语音通知**（第二阶段）
- **移动应用**（第二阶段）
- **多区域部署**（第二阶段）
- **运维手册自动化**（第二阶段）
- **自定义告警规则创建**（第一阶段：仅展示）
- **基于 GPU 的 ML 模型**（仅 CPU，简化部署）

---

## 验证策略（TDD）

### 测试基础设施
- 框架：pytest + pytest-django + pytest-cov
- 测试设置任务 0：安装 pytest，创建 conftest.py，用示例测试验证

### 每个任务的 TDD 工作流
1. **红色**: 编写失败的测试
2. **绿色**: 实现最少代码使测试通过
3. **重构**: 在保持绿色的情况下优化代码

---

## 执行策略

### 并行阶段

**第一阶段**（立即开始）:
- 任务 1: Docker Compose 搭建
- 任务 2: Django 后端基础
- 任务 7: React 前端基础

**第二阶段**（第一阶段后）:
- 任务 3: 告警源客户端
- 任务 8: 前端认证

**第三阶段**（第二阶段后）:
- 任务 4: 通用告警 Schema 和规范化
- 任务 5: AI 分析引擎
- 任务 9: 前端告警仪表盘

**第四阶段**（第三阶段后）:
- 任务 6: 实时 WebSocket 集成
- 任务 10: 集成测试和端到端测试
- 任务 11: 文档和清理

### 依赖矩阵

| 任务 | 依赖 | 阻塞 | 可并行 |
|------|------|------|--------|
| 1 | 无 | 2,3,4,5,6 | 无 |
| 2 | 1 | 3,4,5,6 | 7 |
| 3 | 2 | 4,5,6 | 8 |
| 4 | 3 | 5,6 | 9 |
| 5 | 3 | 6,10 | 9 |
| 6 | 4,5 | 10 | 无 |
| 7 | 1 | 8,9 | 2 |
| 8 | 7 | 9 | 3 |
| 9 | 7,8 | 10 | 4,5 |
| 10 | 6,9 | 无 | 无 |
| 11 | 10 | 无 | 无 |

---

## 待办任务

### 任务 1: Docker Compose 搭建

**内容**: 创建包含 PostgreSQL + TimescaleDB、Redis、Elasticsearch 的 docker-compose.yml。配置网络、卷、健康检查。创建 .env.example。

**必须不包含**: 不添加 Kubernetes 清单或监控堆栈。

**验收标准**:
- docker-compose config 验证通过
- docker-compose up -d → 3 个健康服务
- PostgreSQL: SELECT 1 返回 1
- Redis: redis-cli ping → PONG
- Elasticsearch: _cluster/health 返回状态

**提交**: 是
- 消息: `chore: add Docker Compose with PostgreSQL, Redis, Elasticsearch`
- 文件: docker-compose.yml, .env.example, .dockerignore

---

### 任务 2: Django 后端基础

**内容**: 创建 Django 3.2 项目，配置 PostgreSQL/Redis/ES，创建 alerts/ai_analysis/integrations 应用，配置 DRF 和序列化器，JWT 认证，基础模型，带角色的自定义 User 模型。

**必须不包含**: 不添加 OAuth/SAML 认证，不实现多租户模型。

**验收标准**:
- Django 服务器启动无错误
- GET /api/v1/ → 200 OK
- POST /api/v1/auth/token/ → 访问令牌 + 刷新令牌
- python manage.py migrate → 0 个未应用的迁移

**提交**: 是
- 消息: `feat: initialize Django project with DRF, JWT auth, core apps`
- 文件: ops_platform/, alerts/, ai_analysis/, integrations/

---

### 任务 3: 告警源客户端

**内容**: 实现 PrometheusAlertmanagerClient（API v2）、GrafanaAlertingClient（服务账户）、HuaweiCloudCESClient（AK/SK）。添加熔断器、Webhook 接收器、轮询回退、重试机制（指数退避）。

**必须不包含**: 不添加更多告警源，不实现双向操作。

**验收标准**:
- Prometheus: fetch_alerts() 返回 JSON
- Grafana: fetch_alerts() 返回 JSON
- Huawei: fetch_alerts() 返回 JSON
- 连续失败时熔断器打开

**提交**: 是
- 消息: `feat: implement alert source clients for Prometheus, Grafana, Huawei Cloud`
- 文件: integrations/clients/*.py, integrations/webhooks.py

---

### 任务 4: 通用告警 Schema 和规范化

**内容**: 定义 NormalizedAlert 数据类，为每个源实现转换器（prometheus_transformer、grafana_transformer、huawei_transformer），去重逻辑，严重程度映射，时间戳标准化。

**必须不包含**: 不添加超出通用告警 Schema 的自定义字段。

**验收标准**:
- 所有 3 个源规范化到相同的 schema
- 去重移除重复的指纹
- 严重程度映射：源严重程度 → 标准严重程度

**提交**: 是
- 消息: `feat: implement Common Alert Schema normalization pipeline`
- 文件: alerts/normalizers.py, alerts/schema.py

---

### 任务 5: AI 分析引擎

**内容**: 实现 AlertClassifier（基于规则 + 关键词匹配回退）、AlertCorrelator（时间窗口聚类）、RootCauseAnalyzer（简单标签传播）、AISummaryGenerator（基于模板）。所有组件都有规则回退。

**必须不包含**: 不添加预测性告警，不实现复杂的因果推断。

**验收标准**:
- 分类: critical/warning/info 分配
- 关联: 按指纹/时间聚类告警
- 根因: 建议的根因标签
- 所有 AI 组件都有基于规则的回退

**提交**: 是
- 消息: `feat: implement AI analysis engine with classification, correlation, root cause`
- 文件: ai_analysis/classifier.py, ai_analysis/correlation.py, ai_analysis/analyzer.py

---

### 任务 6: 实时 WebSocket 集成

**内容**: 使用 Redis 通道层设置 Django Channels，创建用于 WebSocket 连接的 AlertConsumer，实现用于广播的 alert_group，序列化告警用于 JSON 传输，处理断开/重连。

**必须不包含**: 不在 JWT 之外添加 WebSocket 认证。

**验收标准**:
- WebSocket 连接: ws://localhost:8000/ws/alerts/
- 新告警在 1 秒内广播到所有连接的客户端
- 客户端重连恢复流

**提交**: 是
- 消息: `feat: implement real-time WebSocket integration with Django Channels`
- 文件: alerts/consumers.py, alerts/routing.py

---

### 任务 7: React 前端基础

**内容**: 使用 Vite 创建 React 18 项目，安装 Ant Design v5、TanStack Query、Zustand，使用 React Router 设置路由，创建基础布局（Header、Sidebar、Content），设置 API 服务层。

**必须不包含**: 不添加复杂的 UI 组件。

**验收标准**:
- npm run dev → React 应用运行
- 登录页面显示
- 侧边栏导航工作
- API 服务向后端发送请求

**提交**: 是
- 消息: `feat: initialize React frontend with Ant Design, routing, state management`
- 文件: frontend/src/App.tsx, frontend/src/components/*

---

### 任务 8: 前端认证

**内容**: 使用 Ant Design 表单实现登录页面，JWT 令牌存储（localStorage），Axios 拦截器用于认证头，ProtectedRoute 组件，Zustand 的 AuthStore，注销功能。

**必须不包含**: 不添加 OAuth SSO，不添加记住我功能。

**验收标准**:
- 登录表单提交到 /api/v1/auth/token/
- 令牌存储并随 API 请求发送
- 未认证用户重定向到登录
- 注销清除令牌并重定向

**提交**: 是
- 消息: `feat: implement frontend authentication with JWT`
- 文件: frontend/src/pages/Login.tsx, frontend/src/stores/auth.ts

---

### 任务 9: 前端告警仪表盘

**内容**: 创建带有 Ant Design Table 的 AlertList 组件，通过 WebSocket 实现实时更新（TanStack Query invalidateQueries）、AlertDetail 抽屉、AlertFilter 侧边栏（严重程度、源、状态）、AI 分析面板显示分类/结果。

**必须不包含**: 不添加自定义仪表盘小部件，不添加保存的搜索。

**验收标准**:
- 告警列表显示所有接收的告警
- 新告警在 2 秒内出现（WebSocket）
- 筛选器工作：严重程度、源、状态
- 每个告警可见 AI 分析结果

**提交**: 是
- 消息: `feat: implement alert dashboard with real-time updates and AI analysis display`
- 文件: frontend/src/pages/Alerts.tsx, frontend/src/components/AlertList.tsx

---

### 任务 10: 集成测试和端到端测试

**内容**: 为告警接收管道编写集成测试（3 个源 → 规范化 → AI → 存储），使用 Playwright 进行端到端测试（登录 → 查看告警 → 筛选 → 注销），使用 1000 条告警/秒进行负载测试，使用 pytest-cov 生成覆盖率报告。

**必须不包含**: 不将负载测试添加到 CI 管道（仅手动）。

**验收标准**:
- 所有集成测试通过
- Playwright 端到端测试通过
- pytest --cov → 在 alerts、ai_analysis 上达到 80% 覆盖率
- 负载测试：1000 条告警/秒持续 10 分钟无错误

**提交**: 是
- 消息: `test: add integration and E2E tests with 80% coverage`
- 文件: backend/tests/integration/*, backend/tests/e2e/*

---

### 任务 11: 文档和清理

**内容**: 创建 README.md 包含设置说明，API 文档（DRF 架构），架构图，添加 requirements.txt，添加 .gitignore，清理未使用的代码，完善 .env.example 包含所有变量文档。

**必须不包含**: 不添加部署文档（第二阶段）。

**验收标准**:
- README.md 包含完整的设置步骤
- API 端点已文档化
- 架构图已包含
- requirements.txt 包含所有依赖

**提交**: 是
- 消息: `docs: finalize documentation and project cleanup`
- 文件: README.md, requirements.txt, ARCHITECTURE.md

---

## 提交策略

| 任务后 | 消息 | 文件 |
|--------|------|------|
| 1 | `chore: add Docker Compose with PostgreSQL, Redis, Elasticsearch` | docker-compose.yml, .env.example, .dockerignore |
| 2 | `feat: initialize Django project with DRF, JWT auth, core apps` | ops_platform/, alerts/, ai_analysis/, integrations/ |
| 3 | `feat: implement alert source clients for Prometheus, Grafana, Huawei Cloud` | integrations/clients/*.py, integrations/webhooks.py |
| 4 | `feat: implement Common Alert Schema normalization pipeline` | alerts/normalizers.py, alerts/schema.py |
| 5 | `feat: implement AI analysis engine with classification, correlation, root cause` | ai_analysis/*.py |
| 6 | `feat: implement real-time WebSocket integration with Django Channels` | alerts/consumers.py, alerts/routing.py |
| 7 | `feat: initialize React frontend with Ant Design, routing, state management` | frontend/src/* |
| 8 | `feat: implement frontend authentication with JWT` | frontend/src/pages/Login.tsx, frontend/src/stores/auth.ts |
| 9 | `feat: implement alert dashboard with real-time updates and AI analysis display` | frontend/src/pages/Alerts.tsx, frontend/src/components/* |
| 10 | `test: add integration and E2E tests with 80% coverage` | backend/tests/* |
| 11 | `docs: finalize documentation and project cleanup` | README.md, requirements.txt, ARCHITECTURE.md |

---

## 成功标准

### 验证命令
```bash
# 基础设施
docker-compose up -d && docker-compose ps
docker-compose exec postgres psql -U postgres -c "SELECT 1"
docker-compose exec redis redis-cli ping
curl -s http://localhost:9200/_cluster/health

# 后端
python manage.py check
pytest --cov=alerts,ai_analysis,integrations --cov-report=term-missing
pytest tests/integration/ tests/e2e/

# 前端
npm run build
npm run test
```

### 最终检查清单
- [ ] 所有 3 个告警源成功接收告警
- [ ] 告警在 2 秒内显示在 React 仪表盘中
- [ ] AI 分类准确率 > 85%
- [ ] WebSocket 更新在 1 秒内到达
- [ ] alerts、ai_analysis、integrations 上 80% 测试覆盖率
- [ ] Docker Compose 成功启动所有服务
- [ ] 所有文档完成
