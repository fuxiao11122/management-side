@echo off
chcp 65001 >nul
echo 启动景区AI数字人导览系统...

echo 清理残留进程...
taskkill /f /im node.exe >nul 2>&1
taskkill /f /im python.exe >nul 2>&1

start "后端" cmd /k "cd /d D:\Desktop\数字人\backend && uvicorn main:app --reload --port 8000"
start "前端" cmd /k "cd /d D:\Desktop\数字人\frontend && npm run dev"

echo 等待服务启动...
timeout /t 10 /nobreak >nul

start http://localhost:5173
