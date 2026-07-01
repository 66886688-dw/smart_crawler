# Smart Crawler System - PowerShell Startup Script
# All dependencies installed to G drive, no C drive usage

$ErrorActionPreference = "Continue"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "    Smart Crawler System - Startup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$PROJECT_DIR = "G:\PycharmProjects\smart_crawler"
$LIB_DIR = "G:\lib"
$PIP_CACHE = "G:\pip_cache"

Write-Host "[Config] Project Dir: $PROJECT_DIR" -ForegroundColor Green
Write-Host "[Config] Library Dir: $LIB_DIR" -ForegroundColor Green
Write-Host "[Config] Cache Dir: $PIP_CACHE" -ForegroundColor Green
Write-Host ""

Write-Host "[1/4] Creating directories..." -ForegroundColor Yellow
if (!(Test-Path $LIB_DIR)) { New-Item -ItemType Directory -Path $LIB_DIR -Force | Out-Null }
if (!(Test-Path $PIP_CACHE)) { New-Item -ItemType Directory -Path $PIP_CACHE -Force | Out-Null }
if (!(Test-Path "$PROJECT_DIR\data")) { New-Item -ItemType Directory -Path "$PROJECT_DIR\data" -Force | Out-Null }
if (!(Test-Path "$PROJECT_DIR\venv")) { New-Item -ItemType Directory -Path "$PROJECT_DIR\venv" -Force | Out-Null }
Write-Host "Done." -ForegroundColor Green
Write-Host ""

Write-Host "[2/4] Detecting Python environment..." -ForegroundColor Yellow
$PYTHON_CMD = $null

if (Get-Command python -ErrorAction SilentlyContinue) {
    $PYTHON_CMD = "python"
    Write-Host "Using system Python" -ForegroundColor Green
} elseif (Test-Path "G:\lib\venv\Scripts\python.exe") {
    $PYTHON_CMD = "G:\lib\venv\Scripts\python.exe"
    Write-Host "Using G drive venv Python: $PYTHON_CMD" -ForegroundColor Green
} elseif (Test-Path "$PROJECT_DIR\venv\Scripts\python.exe") {
    $PYTHON_CMD = "$PROJECT_DIR\venv\Scripts\python.exe"
    Write-Host "Using project venv Python: $PYTHON_CMD" -ForegroundColor Green
} else {
    Write-Host ""
    Write-Host "[ERROR] No Python interpreter found!" -ForegroundColor Red
    Write-Host "Please install Python 3.8+ to G drive." -ForegroundColor Red
    Write-Host "Download: https://www.python.org/downloads/" -ForegroundColor White
    Write-Host "Check 'Add Python to PATH' during installation." -ForegroundColor White
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host ""

Write-Host "[3/4] Setting env vars and installing dependencies..." -ForegroundColor Yellow
$env:PYTHONPATH = "$PROJECT_DIR;$LIB_DIR;$env:PYTHONPATH"
$env:PIP_CONFIG_FILE = "$PROJECT_DIR\pip.ini"
$env:PIP_TARGET = $LIB_DIR
$env:PIP_CACHE_DIR = $PIP_CACHE

Write-Host "Installing/updating dependencies to G drive..." -ForegroundColor Cyan
& $PYTHON_CMD -m pip install --upgrade pip --target=$LIB_DIR --cache-dir=$PIP_CACHE
& $PYTHON_CMD -m pip install -r "$PROJECT_DIR\requirements.txt" --target=$LIB_DIR --cache-dir=$PIP_CACHE

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "[WARNING] Dependency installation may have issues, trying to continue..." -ForegroundColor Yellow
    Write-Host ""
} else {
    Write-Host "Dependencies installed." -ForegroundColor Green
}
Write-Host ""

Write-Host "[4/4] Starting Smart Crawler Service..." -ForegroundColor Yellow
Write-Host ""
Write-Host "After service starts, visit:" -ForegroundColor Cyan
Write-Host "  Frontend: http://localhost:8000/static/index.html" -ForegroundColor White
Write-Host "  API Docs: http://localhost:8000/docs" -ForegroundColor White
Write-Host "  Root: http://localhost:8000/" -ForegroundColor White
Write-Host ""
Write-Host "Press Ctrl+C to stop service" -ForegroundColor Yellow
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

try {
    Set-Location "$PROJECT_DIR\backend"
    & $PYTHON_CMD main.py
} catch {
    Write-Host ""
    Write-Host "[ERROR] Service failed to start!" -ForegroundColor Red
    Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please check:" -ForegroundColor Yellow
    Write-Host "  1. Port 8000 is not in use" -ForegroundColor White
    Write-Host "  2. All dependencies are installed correctly" -ForegroundColor White
    Write-Host "  3. Run test_env.py to check environment" -ForegroundColor White
    Write-Host ""
}

Read-Host "Press Enter to exit"
