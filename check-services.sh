#!/bin/bash
#
# AI Ops Platform - Service Health Check Script
# 智能运维平台 - 服务健康检查脚本
#
# 功能描述 / Function Description:
# - 检查端口占用情况 / Checks port usage
# - 检查服务健康状态 / Checks service health status
# - 检查进程/Docker容器 / Checks processes/Docker containers
# - 检查外部数据库连接 / Checks external database connectivity
# - 检查外部Redis连接 / Checks external Redis connectivity
# - 提供故障排查建议 / Provides troubleshooting suggestions
# - 详细的诊断输出 / Detailed diagnostic output
#
# 使用方法 / Usage:
#   ./check-services.sh              # 检查本地服务
#   ./check-services.sh docker       # 检查Docker容器
#   ./check-services.sh all          # 检查所有（包括外部服务）
#
# @author AI Ops Team
# @version 1.0.0
# @license MIT
# @copyright 2024 AI Ops Platform
#

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 模式选择
MODE=${1:-local}

echo -e "${BLUE}=== AI Ops Platform 服务状态检查 ===${NC}"
echo ""

# 初始化检查结果
TOTAL_CHECKS=0
PASSED_CHECKS=0
FAILED_CHECKS=0

check_passed() {
    ((TOTAL_CHECKS++))
    ((PASSED_CHECKS++))
    echo -e "  ${GREEN}✓${NC} $1"
}

check_failed() {
    ((TOTAL_CHECKS++))
    ((FAILED_CHECKS++))
    echo -e "  ${RED}✗${NC} $1"
}

check_warning() {
    ((TOTAL_CHECKS++))
    echo -e "  ${YELLOW}⚠${NC} $1"
}

# ========================
# 检查本地服务
# ========================
check_local_services() {
    echo -e "${BLUE}--- 本地服务检查 ---\\n${NC}"
    
    # 检查端口占用
    echo "端口占用情况："
    echo "  8000 (后端): $(lsof -i:8000 2>/dev/null | tail -n +2 | head -1 || echo '空闲')"
    echo "  3000 (前端): $(lsof -i:3000 2>/dev/null | tail -n +2 | head -1 || echo '空闲')"
    echo "  80 (Nginx): $(lsof -i:80 2>/dev/null | tail -n +2 | head -1 || echo '空闲')"
    echo ""
    
    # 检查后端健康
    echo "后端服务健康检查："
    BACKEND_HEALTH=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/api/v1/alerts/health/ 2>/dev/null || echo "000")
    if [[ "$BACKEND_HEALTH" == "200" ]]; then
        check_passed "后端服务运行正常 (HTTP 200)"
        HEALTH_MSG=$(curl -s http://localhost:8000/api/v1/alerts/health/ 2>/dev/null | head -c 200)
        echo -e "    ${GREEN}响应: $HEALTH_MSG${NC}"
    else
        check_failed "后端服务未响应 (HTTP $BACKEND_HEALTH)"
        echo "    正确URL: http://localhost:8000/api/v1/alerts/health/"
    fi
    echo ""
    
    # 检查前端健康
    echo "前端服务健康检查："
    FRONTEND_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:3000 2>/dev/null || echo "000")
    if [[ "$FRONTEND_STATUS" == "200" ]]; then
        check_passed "前端服务运行正常 (HTTP 200)"
    else
        check_warning "前端服务未响应 (HTTP $FRONTEND_STATUS)，可能正在编译中"
    fi
    echo ""
    
    # 检查进程
    echo "进程状态："
    BACKEND_PROC=$(ps aux | grep "[p]ython.*manage.py.*runserver.*8000" | head -1)
    FRONTEND_PROC=$(ps aux | grep "[n]ode.*frontend" | head -1)
    
    if [[ -n "$BACKEND_PROC" ]]; then
        check_passed "后端进程运行中"
    else
        check_warning "后端进程未运行"
    fi
    
    if [[ -n "$FRONTEND_PROC" ]]; then
        check_passed "前端进程运行中"
    else
        check_warning "前端进程未运行"
    fi
    echo ""
}

# ========================
# 检查Docker容器
# ========================
check_docker_containers() {
    echo -e "${BLUE}--- Docker 容器检查 ---\\n${NC}"
    
    # 检查Docker是否运行
    if ! command -v docker &> /dev/null; then
        check_warning "Docker 未安装"
        return
    fi
    
    if ! docker info &> /dev/null; then
        check_warning "Docker 服务未运行"
        return
    fi
    
    check_passed "Docker 服务运行正常"
    echo ""
    
    # 检查容器状态
    echo "容器状态："
    
    # 后端容器
    BACKEND_CONTAINER=$(docker ps --filter "name=ops-platform-backend" --format "{{.Names}}" | head -1)
    if [[ -n "$BACKEND_CONTAINER" ]]; then
        BACKEND_STATUS=$(docker inspect --format='{{.State.Status}}' "$BACKEND_CONTAINER" 2>/dev/null)
        if [[ "$BACKEND_STATUS" == "running" ]]; then
            check_passed "后端容器运行正常 ($BACKEND_CONTAINER)"
        else
            check_failed "后端容器状态: $BACKEND_STATUS"
        fi
    else
        check_warning "后端容器未运行"
    fi
    
    # 前端容器
    FRONTEND_CONTAINER=$(docker ps --filter "name=ops-platform-frontend" --format "{{.Names}}" | head -1)
    if [[ -n "$FRONTEND_CONTAINER" ]]; then
        FRONTEND_STATUS=$(docker inspect --format='{{.State.Status}}' "$FRONTEND_CONTAINER" 2>/dev/null)
        if [[ "$FRONTEND_STATUS" == "running" ]]; then
            check_passed "前端容器运行正常 ($FRONTEND_CONTAINER)"
        else
            check_failed "前端容器状态: $FRONTEND_STATUS"
        fi
    else
        check_warning "前端容器未运行"
    fi
    
    # 检查完整版Docker Compose的容器
    echo ""
    echo "完整部署容器（如有）："
    CONTAINERS=$(docker ps --filter "name=ops-platform-" --format "{{.Names}}" 2>/dev/null)
    if [[ -n "$CONTAINERS" ]]; then
        echo "$CONTAINERS" | while read -r container; do
            status=$(docker inspect --format='{{.State.Status}}' "$container" 2>/dev/null)
            if [[ "$status" == "running" ]]; then
                check_passed "$container: 运行中"
            else
                check_failed "$container: $status"
            fi
        done
    else
        check_warning "未检测到 ops-platform 相关容器"
    fi
    echo ""
}

# ========================
# 检查外部数据库连接
# ========================
check_external_services() {
    echo -e "${BLUE}--- 外部服务连接检查 ---\\n${NC}"
    
    # 读取环境变量
    source .env 2>/dev/null || true
    
    # 检查数据库连接
    echo "数据库连接检查："
    
    DATABASE_ENGINE=${DATABASE_ENGINE:-}
    DATABASE_HOST=${DATABASE_HOST:-localhost}
    DATABASE_PORT=${DATABASE_PORT:-3306}
    
    if [[ -n "$DATABASE_ENGINE" ]]; then
        if [[ "$DATABASE_ENGINE" == *"mysql"* ]]; then
            # 检查MySQL连接
            if command -v mysql &> /dev/null; then
                if mysql -h "$DATABASE_HOST" -P "$DATABASE_PORT" -u "$DATABASE_USER" -p"$DATABASE_PASSWORD" -e "SELECT 1;" &>/dev/null; then
                    check_passed "MySQL 连接成功 ($DATABASE_HOST:$DATABASE_PORT)"
                else
                    check_failed "MySQL 连接失败 ($DATABASE_HOST:$DATABASE_PORT)"
                fi
            else
                check_warning "mysql 客户端未安装，跳过MySQL连接检查"
            fi
        elif [[ "$DATABASE_ENGINE" == *"postgresql"* ]]; then
            # 检查PostgreSQL连接
            if command -v psql &> /dev/null; then
                if PGPASSWORD="$DATABASE_PASSWORD" psql -h "$DATABASE_HOST" -p "$DATABASE_PORT" -U "$DATABASE_USER" -d "$DATABASE_NAME" -c "SELECT 1;" &>/dev/null; then
                    check_passed "PostgreSQL 连接成功 ($DATABASE_HOST:$DATABASE_PORT)"
                else
                    check_failed "PostgreSQL 连接失败 ($DATABASE_HOST:$DATABASE_PORT)"
                fi
            else
                check_warning "psql 客户端未安装，跳过PostgreSQL连接检查"
            fi
        fi
    else
        check_warning "未配置数据库引擎 (DATABASE_ENGINE)"
    fi
    echo ""
    
    # 检查Redis连接
    echo "Redis 连接检查："
    USE_REDIS=${USE_REDIS:-true}
    REDIS_HOST=${REDIS_HOST:-localhost}
    REDIS_PORT=${REDIS_PORT:-6379}
    
    if [[ "$USE_REDIS" == "true" ]]; then
        if command -v redis-cli &> /dev/null; then
            if redis-cli -h "$REDIS_HOST" -p "$REDIS_PORT" ping &>/dev/null; then
                check_passed "Redis 连接成功 ($REDIS_HOST:$REDIS_PORT)"
            else
                check_failed "Redis 连接失败 ($REDIS_HOST:$REDIS_PORT)"
            fi
        else
            check_warning "redis-cli 未安装，跳过Redis连接检查"
        fi
    else
        check_warning "Redis 未启用 (USE_REDIS=false)"
    fi
    echo ""
}

# ========================
# 显示总结
# ========================
show_summary() {
    echo -e "${BLUE}=== 检查总结 ===\\n${NC}"
    echo "总计检查: $TOTAL_CHECKS"
    echo -e "通过: ${GREEN}$PASSED_CHECKS${NC}"
    if [[ $FAILED_CHECKS -gt 0 ]]; then
        echo -e "失败: ${RED}$FAILED_CHECKS${NC}"
    else
        echo -e "失败: $FAILED_CHECKS"
    fi
    echo ""
    
    if [[ $FAILED_CHECKS -eq 0 ]]; then
        echo -e "${GREEN}所有检查通过！✓${NC}"
    else
        echo -e "${YELLOW}有 $FAILED_CHECKS 项检查失败，请查看上面详情${NC}"
        echo ""
        echo "故障排查建议："
        echo "  1. 检查 .env 配置文件是否正确"
        echo "  2. 确认外部服务（数据库、Redis）已启动"
        echo "  3. 查看日志：docker-compose logs [服务名]"
        echo "  4. 尝试重启服务：docker-compose restart [服务名]"
    fi
}

# ========================
# 主程序
# ========================
case "$MODE" in
    docker)
        check_docker_containers
        check_external_services
        ;;
    all)
        check_local_services
        check_docker_containers
        check_external_services
        ;;
    local|*)
        check_local_services
        ;;
esac

show_summary
