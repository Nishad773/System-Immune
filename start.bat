@echo off
setlocal
cd /d "%~dp0"

echo ==========================================
echo    STARTING SYSTEM IMMUNE PLATFORM
echo ==========================================

:: Check if Docker is running
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Docker is not running. Please start Docker Desktop and try again.
    pause
    exit /b
)

echo [1/3] Building and starting containers...
docker-compose up -d --build

if %errorlevel% neq 0 (
    echo [ERROR] Failed to start Docker containers. Check docker-compose.yml or Docker logs.
    pause
    exit /b
)

echo [2/3] Waiting for services to initialize...
timeout /t 5 /nobreak >nul

echo [3/3] Launching Dashboard...
start http://localhost:5001

echo.
echo ==========================================
echo    SYSTEM IS RUNNING!
echo    Dashboard: http://localhost:5001
echo    Backend API: http://localhost:5000
echo ==========================================
echo.
echo Press any key to exit this window (containers will keep running).
pause >nul
