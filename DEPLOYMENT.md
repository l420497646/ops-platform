# AI Ops Platform - 外部数据库部署指南

## 📋 概述

本指南说明如何配置 AI Ops Platform 使用外部数据库服务（MySQL/PostgreSQL + Redis + Elasticsearch）。

## 🚀 快速开始

### 方式一：使用外部 MySQL

```bash
# 1. 复制环境变量模板
cp .env.mysql.example .env

# 2. 编辑配置
vim .env

# 3. 构建并启动
docker-compose -f docker-compose.minimal.yml up -d --build
```

### 方式二：使用外部 PostgreSQL

```bash
# 1. 复制环境变量模板
cp .env.postgres.example .env

# 2. 编辑配置
vim .env

# 3. 构建并启动
docker-compose -f docker-compose.minimal.yml up -d --build
```

## 📁 新增文件说明

| 文件 | 说明 |
|------|------|
| `docker-compose.minimal.yml` | 仅包含前后端的 Docker Compose 配置 |
| `backend/Dockerfile.minimal` | 简化的后端 Dockerfile（支持 MySQL） |
| `frontend/Dockerfile.minimal` | 简化的前端 Dockerfile |
| `frontend/nginx.conf` | Nginx 配置（API 代理） |
| `.env.mysql.example` | MySQL 环境变量模板 |
| `.env.postgres.example` | PostgreSQL 环境变量模板 |

## 🗄️ 数据库准备

### MySQL

```sql
-- 创建数据库和用户
CREATE DATABASE ops_platform CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'ops_user'@'%' IDENTIFIED BY 'YourStrongPassword123';
GRANT ALL PRIVILEGES ON ops_platform.* TO 'ops_user'@'%';
FLUSH PRIVILEGES;
```

### PostgreSQL

```sql
-- 创建数据库和用户
CREATE DATABASE ops_platform;
CREATE USER ops_user WITH ENCRYPTED PASSWORD 'YourStrongPassword123';
GRANT ALL PRIVILEGES ON DATABASE ops_platform TO ops_user;
```

### Redis

```bash
# 如果需要密码
redis-cli CONFIG SET requirepass YourRedisPassword123
```

## 🔧 环境变量配置

### 必须配置

```bash
# 数据库连接
DATABASE_ENGINE=django.db.backends.mysql  # 或 postgresql
DATABASE_HOST=mysql.yourdomain.com
DATABASE_PORT=3306
DATABASE_NAME=ops_platform
DATABASE_USER=ops_user
DATABASE_PASSWORD=YourStrongPassword123

# Redis (可选)
USE_REDIS=true
REDIS_HOST=redis.yourdomain.com
REDIS_PORT=6379

# 应用配置
SECRET_KEY=your-very-secure-secret-key-at-least-50-characters
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,api.yourdomain.com
```

## 🌐 生产环境部署

### 1. 准备外部服务

```bash
# 确保数据库、Redis、ES 已在外部准备就绪
# 记录连接信息
```

### 2. 配置环境变量

```bash
cp.example .env
 .env.mysql# 编辑 .env 文件，填入实际连接信息
```

### 3. 构建镜像

```bash
docker-compose -f docker-compose.minimal.yml build
```

### 4. 启动服务

```bash
docker-compose -f docker-compose.minimal.yml up -d
```

### 5. 验证服务

```bash
# 检查容器状态
docker-compose -f docker-compose.minimal.yml ps

# 检查后端健康
curl http://localhost:8000/alerts/health/

# 检查前端
curl http://localhost:80/
```

## 🔒 安全建议

1. **使用强密码** - 数据库和 Redis 密码至少 32 位
2. **启用 SSL/TLS** - 生产环境使用 HTTPS
3. **限制网络访问** - 配置防火墙规则
4. **定期备份** - 设置数据库自动备份
5. **环境变量保密** - 不要将 .env 文件提交到代码仓库

## 📊 与完整版对比

| 特性 | 完整版 (docker-compose.yml) | 简化版 (docker-compose.minimal.yml) |
|------|---------------------------|-----------------------------------|
| 数据库 | 内置 PostgreSQL | 外部数据库 |
| Redis | 内置 Redis | 外部 Redis |
| Elasticsearch | 内置 ES | 外部 ES |
| 监控 | Prometheus + Grafana | 无 |
| 适用场景 | 开发/测试 | 生产部署 |
| 资源占用 | 高 | 低 |

## 🆘 常见问题

### Q: 连接数据库失败
A: 检查环境变量中的主机地址、端口、用户名、密码是否正确

### Q: MySQL 驱动错误
A: 确保已安装 `mysqlclient` 或 `pymysql`

### Q: Redis 连接被拒绝
A: 确认 Redis 服务已启动且网络可达

## 📞 支持

如有问题，请查看日志：
```bash
docker-compose -f docker-compose.minimal.yml logs backend
docker-compose -f docker-compose.minimal.yml logs frontend
```
