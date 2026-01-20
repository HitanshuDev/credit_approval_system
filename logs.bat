@echo off
REM View Logs - Credit Approval System

echo.
echo =====================================
echo Credit Approval System - View Logs
echo =====================================
echo.
echo Displaying Django Web Server logs...
echo (Press Ctrl+C to stop)
echo.

docker-compose logs -f web
