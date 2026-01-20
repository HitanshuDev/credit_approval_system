@echo off
REM Django Shell - Credit Approval System

echo.
echo =====================================
echo Credit Approval System - Django Shell
echo =====================================
echo.

docker-compose exec web python manage.py shell
