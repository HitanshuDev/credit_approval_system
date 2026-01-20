@echo off
REM Restart Services - Credit Approval System

echo.
echo =====================================
echo Restarting Credit Approval System
echo =====================================
echo.

echo Stopping services...
docker-compose down

echo.
echo Starting services...
docker-compose up -d

echo.
echo Waiting for services to be ready...
timeout /t 5 /nobreak

echo.
echo Service Status:
docker-compose ps

echo.
echo =====================================
echo Services Restarted Successfully!
echo =====================================
echo.
pause
