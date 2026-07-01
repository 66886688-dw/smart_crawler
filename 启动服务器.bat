@echo off
chcp 65001 >nul
title 智能爬虫与学习系统 - 后端服务器
echo ============================================================
echo   智能爬虫与学习系统 v2.0 启动中...
echo ============================================================
echo.
echo   项目位置: G:\PycharmProjects\smart_crawler
echo   Python位置: G:\Programs\Python\Python312
echo.
echo   访问地址:
echo     主页:     http://localhost:8000/
echo     前端页面: http://localhost:8000/static/index.html
echo     API文档:  http://localhost:8000/docs
echo.
echo   按 Ctrl+C 停止服务器
echo ============================================================
echo.

cd /d "G:\PycharmProjects\smart_crawler\backend"

REM 清理旧的进程占用8000端口
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8000 ^| findstr LISTENING') do (
    echo 清理端口占用进程 PID: %%a
    taskkill /F /PID %%a >nul 2>&1
)

timeout /t 1 /nobreak >nul

"G:\Programs\Python\Python312\python.exe" -m uvicorn main:app --host 0.0.0.0 --port 8000 --log-level info 2>&1 | more +0

echo.
echo 服务器已停止。
pause
