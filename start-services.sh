#!/bin/bash
#
# AI Ops Platform - Service Startup Script
# 智能运维平台 - 服务启动脚本
#
# 功能描述 / Function Description:
# - 快速启动前后端服务 / Quickly starts backend and frontend
# - 后台运行服务 / Runs services in background
# - PID跟踪和状态报告 / PID tracking and status reporting
# - 简洁的输出格式 / Concise output format
#
# 使用方法 / Usage:
#   ./start-services.sh
#
# @author AI Ops Team
# @version 1.0.0
# @license MIT
# @copyright 2024 AI Ops Platform
#

cd /Users/liusixuan/project/ai_project/ops-platform/backend || exit

echo "[1/2] Starting Django backend on port 8000..."
python manage.py runserver 0.0.0.0:8000 &
BACK_PID=$!
sleep 3
if ps -p $BACK_PID 2>/dev/null; then
    echo "[1/2] Backend started (PID: $BACK_PID_PID)"
else
    echo "[1/2] Backend failed"
    BACK_PID=""
fi

cd /Users/liusixuan/project/ai_project/ops-platform/frontend || exit

echo "[2/2] Starting React frontend on port 3000..."
npm run dev > frontend.log 2>&1 &
FRONT_PID=$!
sleep 5
if ps -p $FRONT_PID 2>/dev/null; then
    echo "[2/2] Frontend started (PID: $FRONT_PID_PID)"
else
    echo "[2/2] Frontend failed"
    FRONT_PID=""
fi

echo ""
echo "Services Status:"
echo "================"
echo "Backend: $([ -n "$BACK_PID" ] && echo "RUNNING (PID: $BACKEND_PID)" || echo "STOPPED")"
echo "Frontend: $([ -n "$FRONT_PID" ] && echo "RUNNING (PID: $FRONT_PID_PID)" || echo "STOPPED")"
echo ""
echo "Access URLs:"
echo "================"
echo "Frontend: http://localhost:3000"
echo "Backend API: http://localhost:8000/api/v1/"
echo "Health Check: http://localhost:8000/alerts/health/"
echo ""
echo "To stop all services:"
echo "  Press Ctrl+C"
echo "  Or run: kill $BACKEND_PID $FRONT_PID"
echo ""

wait $BACK_PID_PID 2>/dev/null
wait $FRONT_PID_PID 2>/dev/null
echo "All services stopped"
