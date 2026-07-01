@echo off
chcp 65001
echo ========================================
echo     智能爬虫系统 - 启动脚本
echo ========================================
echo.

set PROJECT_DIR=G:\PycharmProjects\smart_crawler
set LIB_DIR=G:\lib
set PIP_CACHE=G:\pip_cache

echo [配置] 项目目录: %PROJECT_DIR%
echo [配置] 依赖目录: %LIB_DIR%
echo [配置] 缓存目录: %PIP_CACHE%
echo.

echo [1/4] 创建必要目录...
if not exist "%LIB_DIR%" mkdir "%LIB_DIR%"
if not exist "%PIP_CACHE%" mkdir "%PIP_CACHE%"
if not exist "%PROJECT_DIR%\data" mkdir "%PROJECT_DIR%\data"
if not exist "%PROJECT_DIR%\venv" mkdir "%PROJECT_DIR%\venv"
echo 完成.
echo.

echo [2/4] 检测Python环境...
set PYTHON_CMD=python
where python >nul 2>nul
if errorlevel 1 (
    echo 未找到系统Python，尝试使用G盘虚拟环境...
    if exist "G:\lib\venv\Scripts\python.exe" (
        set PYTHON_CMD=G:\lib\venv\Scripts\python.exe
        echo 使用G:\lib\venv\Scripts\python.exe
    ) else if exist "%PROJECT_DIR%\venv\Scripts\python.exe" (
        set PYTHON_CMD=%PROJECT_DIR%\venv\Scripts\python.exe
        echo 使用 %PROJECT_DIR%\venv\Scripts\python.exe
    ) else (
        echo.
        echo [错误] 未找到可用的Python解释器！
        echo 请先安装Python 3.8+，确保所有依赖都安装到G盘。
        echo 下载地址: https://www.python.org/downloads/
        echo 安装时请选择 "Add Python to PATH"
        echo.
        pause
        exit /b 1
    )
) else (
    echo 使用系统Python: %PYTHON_CMD%
)
echo.

echo [3/4] 设置环境变量并安装依赖...
set PYTHONPATH=%PROJECT_DIR%;%LIB_DIR%;%PYTHONPATH%
set PIP_CONFIG_FILE=%PROJECT_DIR%\pip.ini

echo 正在安装/更新依赖到G盘...
%PYTHON_CMD% -m pip install --upgrade pip --target=%LIB_DIR% --cache-dir=%PIP_CACHE%
%PYTHON_CMD% -m pip install -r "%PROJECT_DIR%\requirements.txt" --target=%LIB_DIR% --cache-dir=%PIP_CACHE%

if errorlevel 1 (
    echo.
    echo [警告] 依赖安装可能遇到问题，尝试继续启动...
    echo.
) else (
    echo 依赖安装完成.
)
echo.

echo [4/4] 启动智能爬虫服务...
echo.
echo 服务启动后，请在浏览器访问:
echo   前端页面: http://localhost:8000/static/index.html
echo   API文档: http://localhost:8000/docs
echo   根地址: http://localhost:8000/
echo.
echo 按 Ctrl+C 停止服务
echo.
echo ========================================
echo.

cd /d "%PROJECT_DIR%\backend"
%PYTHON_CMD% main.py

if errorlevel 1 (
    echo.
    echo [错误] 服务启动失败！
    echo 请检查:
    echo   1. 端口8000是否被占用
    echo   2. 所有依赖是否正确安装
    echo   3. 运行 test_env.py 检查环境
    echo.
)

pause
