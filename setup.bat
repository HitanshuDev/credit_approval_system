@echo off
REM Setup script for Windows

echo ==================================
echo Credit Approval System Setup
echo ==================================
echo.

echo Step 1: Building Docker images...
docker-compose build

echo Step 2: Starting services...
docker-compose up -d

echo Step 3: Waiting for database to be ready...
timeout /t 10

echo Step 4: Running migrations...
docker-compose exec -T web python manage.py migrate

echo Step 5: Loading initial data...
docker-compose exec -T web python manage.py load_data

echo Step 6: Creating superuser...
echo Enter superuser credentials:
docker-compose exec web python manage.py createsuperuser

echo Step 7: Collecting static files...
docker-compose exec -T web python manage.py collectstatic --noinput

echo.
echo ==================================
echo Setup Complete!
echo ==================================
echo.

echo Services are running:
echo   - Django API: http://localhost:8000
echo   - Admin Panel: http://localhost:8000/admin
echo   - PostgreSQL: localhost:5432
echo   - Redis: localhost:6379
echo.

echo Useful Commands:
echo   - View logs: docker-compose logs -f web
echo   - Stop services: docker-compose down
echo   - Run tests: docker-compose exec web python manage.py test
echo   - Access shell: docker-compose exec web python manage.py shell
echo.
