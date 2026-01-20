#!/bin/bash

# Wait for database
echo "Waiting for PostgreSQL..."
while ! pg_isready -h db -p 5432; do
  sleep 1
done
echo "PostgreSQL started"

# Wait for Redis
echo "Waiting for Redis..."
while ! redis-cli -h redis ping; do
  sleep 1
done
echo "Redis started"

# Run migrations
echo "Running migrations..."
python manage.py migrate

# Load initial data
echo "Loading initial data..."
python manage.py load_data

# Create superuser (optional)
# python manage.py createsuperuser --noinput --username admin --email admin@example.com

echo "Starting Django development server..."
python manage.py runserver 0.0.0.0:8000
