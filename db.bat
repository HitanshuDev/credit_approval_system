@echo off
REM Database Shell - Credit Approval System

echo.
echo =====================================
echo Credit Approval System - Database Shell
echo =====================================
echo.
echo Connecting to PostgreSQL database...
echo.

docker-compose exec db psql -U postgres -d credit_system
