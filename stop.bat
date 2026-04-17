@echo off
setlocal
cd /d "%~dp0"

echo ==========================================
echo    STOPPING SYSTEM IMMUNE PLATFORM
echo ==========================================

:: Check if Docker is running
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Docker is not running. Please start Docker Desktop and try again.
    pause
    exit /b
)

echo [1/1] Stopping containers...
docker-compose down

if %errorlevel% neq 0 (
    echo [ERROR] Failed to stop containers. Check docker-compose command.
    pause
    exit /b
)

echo.
echo ==========================================
echo    SYSTEM STOPPED SUCCESSFULLY!
echo ==========================================
echo.
pause
