#!/bin/bash
#
# AI Ops Platform - Manual Service Startup Script
# 智能运维平台 - 手动启动服务脚本
#
# 功能描述 / Function Description:
# - 手动启动Django后端服务 / Manually starts Django backend
# - 手动启动React前端服务 / Manually starts React frontend
# - 进程清理和健康检查 / Process cleanup and health check
# - 详细的日志输出 / Detailed log output
# - 服务状态显示 / Service status display
#
# 使用方法 / Usage:
#   ./start-manually.sh
#
# @author AI Ops Team
# @version 1.0.0
# @license MIT
# @copyright 2024 AI Ops Platform
#

echo "======================================"
echo "AI Ops Platform - 服务启动脚本"
echo "======================================"
echo ""

# 检查目录
cd /Users/liusixuan/project/ai_project/ops-platform/backend || exit 1

# 清理可能的僵尸进程
echo "[INFO] 清理旧进程..."
pkill -f "python.*manage.py.*runserver" || true
sleep 1

# 启动后端
echo "[1/2] Starting Django backend..."
echo "Command: python manage.py runserver 0.0.0.0:8000"
python manage.py runserver 0.0.0.0:8000 > backend.log 2>&1 &
BACKEND_PID=$!
sleep 2

# 检查后端是否启动成功
if ps -p $BACKEND_PID > /dev/null 2>&1; then
    echo "[1/2] Backend started successfully (PID: $BACKEND_PID)"
    lsof -i:8000 | head -5
else
    echo "[1/2] Backend failed to start"
    cat backend.log | tail -20
    BACKEND_PID=""
fi

echo ""
echo "[2/2] Starting React frontend..."
echo "Command: cd ../frontend && npm run dev"
cd ../frontend

# 清理可能的端口占用
fuser -k 3000/tcp > /dev/null 2>&1 || true

# 后台启动前端
npm run dev > frontend.log 2>&1 &
FRONTEND_PID=$!
sleep 3

echo ""
echo "======================================"
echo "服务启动状态："
echo "======================================"

if [ -n "$BACKEND_PID" ] && ps -p $BACKEND_PID > /dev/null; then
    echo "✅ 后端: 运行中 (PID: $BACKEND_PID)"
    echo "   端口: 8000"
    echo "   日志: backend.log"
else
    echo "❌ 后端: 启动失败"
fi

if [ -n "$FRONTEND_PID" ] && ps -p $FRONTEND_PID > /dev/null; then
    echo "✅ 前端: 运行中 (PID: $FRONTEND_PID)"
    echo "   端口: 3000"
    echo "   日志: frontend.log"
else
    echo "❌ 前端: 启动失败"
    cat frontend.log | tail -10
fi

echo ""
echo "======================================"
echo "访问地址："
echo "======================================"
echo "前端界面: http://localhost:3000"
echo "后端API: http://localhost:8000/api/v1/"
echo "健康检查: http://localhost:8000/alerts/health/"
echo ""
echo "停止服务："
echo "  按 Ctrl+C 可停止所有服务"
echo "  或分别执行: kill $BACKEND_PID (后端)"
echo "  或分别执行: kill $FRONTEND_PID (前端)"
echo "======================================"

# 等待任一进程
if [ -n "$BACKEND_PID" ]; then
    wait $BACKEND_PID 2>/dev/null
    echo "[1/2] Backend stopped"
fi
if [ -n "$FRONTEND_PID" ]; then
    wait $FRONTEND_PID 2>/dev/null
    echo "[2/2] Frontend stopped"
fi

echo ""
echo "======================================"
echo "所有服务已停止"
echo "======================================"
