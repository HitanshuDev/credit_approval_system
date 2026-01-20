@echo off
REM Check Status - Credit Approval System

echo.
echo =====================================
echo Credit Approval System - Service Status
echo =====================================
echo.

docker-compose ps

echo.
echo =====================================
echo Checking API Health
echo =====================================
echo.

REM Try to access the API
curl -s http://localhost:8000/api/register -X OPTIONS >nul 2>&1
if errorlevel 0 (
    echo [OK] API is responding
) else (
    echo [WARNING] API might not be ready yet
)

echo.
pause
