@echo off
REM Run Tests - Credit Approval System

echo.
echo =====================================
echo Credit Approval System - Run Tests
echo =====================================
echo.

docker-compose exec web python manage.py test

echo.
echo =====================================
echo Test run completed!
echo =====================================
echo.
pause
