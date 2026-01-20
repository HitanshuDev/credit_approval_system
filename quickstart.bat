@echo off
REM Quick Startup Script for Windows - Credit Approval System
REM This script starts the application quickly if already initialized

setlocal enabledelayedexpansion

echo.
echo =====================================
echo Credit Approval System - Quick Start
echo =====================================
echo.

REM Check if Docker is running
docker ps >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker is not running!
    echo Please start Docker Desktop first.
    pause
    exit /b 1
)

echo [1/3] Starting Docker containers...
docker-compose up -d
if errorlevel 1 (
    echo [ERROR] Failed to start containers
    pause
    exit /b 1
)

echo [2/3] Waiting for services to be ready...
timeout /t 5 /nobreak

echo [3/3] Checking service status...
docker-compose ps

echo.
echo =====================================
echo Services Started Successfully!
echo =====================================
echo.
echo Access the application at:
echo   - API: http://localhost:8000/api/
echo   - Admin: http://localhost:8000/admin/
echo.
echo Useful commands:
echo   - View logs: docker-compose logs -f web
echo   - Stop services: run stop.bat
echo   - Check status: run status.bat
echo   - Restart services: run restart.bat
echo.

pause
