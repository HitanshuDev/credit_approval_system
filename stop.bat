@echo off
REM Stop Services - Credit Approval System

echo.
echo Stopping Credit Approval System services...
docker-compose down

echo.
echo All services stopped!
echo.
pause
