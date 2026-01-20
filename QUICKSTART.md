# Project initialization and quick start guide

## Quick Start (Using Docker - Recommended)

### Prerequisites
- Docker Desktop installed and running
- Git installed

### Steps

1. **Clone/Navigate to the project:**
   ```bash
   cd credit_approval_system
   ```

2. **Copy environment file:**
   ```bash
   cp .env.example .env
   ```

3. **Run setup script:**
   
   **On Linux/Mac:**
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```
   
   **On Windows:**
   ```bash
   setup.bat
   ```

4. **Access the application:**
   - API: http://localhost:8000/api/
   - Admin: http://localhost:8000/admin/
   - Documentation: See API_DOCUMENTATION.md

### Manual Docker Setup (Alternative)

```bash
# Build and start all services
docker-compose up -d

# Run migrations
docker-compose exec web python manage.py migrate

# Load initial data
docker-compose exec web python manage.py load_data

# Create superuser
docker-compose exec web python manage.py createsuperuser

# Collect static files
docker-compose exec web python manage.py collectstatic
```

---

## Quick Start (Local Development)

### Prerequisites
- Python 3.11+
- PostgreSQL 15
- Redis 7
- pip

### Steps

1. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Setup PostgreSQL:**
   ```bash
   # Create database
   psql -U postgres -c "CREATE DATABASE credit_system;"
   ```

4. **Copy and configure .env:**
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

5. **Run migrations:**
   ```bash
   python manage.py migrate
   ```

6. **Load initial data:**
   ```bash
   python manage.py load_data
   ```

7. **Create superuser:**
   ```bash
   python manage.py createsuperuser
   ```

8. **Start Redis (in another terminal):**
   ```bash
   redis-server
   ```

9. **Start Celery worker (in another terminal):**
   ```bash
   celery -A credit_system worker -l info
   ```

10. **Start Celery Beat (in another terminal):**
    ```bash
    celery -A credit_system beat -l info
    ```

11. **Start Django development server:**
    ```bash
    python manage.py runserver
    ```

12. **Access the application:**
    - API: http://localhost:8000/api/
    - Admin: http://localhost:8000/admin/

---

## Project Structure

```
credit_approval_system/
├── credit_system/                 # Django project config
│   ├── settings.py               # Settings
│   ├── urls.py                   # URL routing
│   ├── celery.py                 # Celery config
│   └── wsgi.py                   # WSGI app
├── core/                         # Main app
│   ├── models.py                 # Customer, Loan models
│   ├── views.py                  # API endpoints
│   ├── serializers.py            # Request/response serializers
│   ├── utils.py                  # Business logic
│   ├── tasks.py                  # Celery tasks
│   ├── urls.py                   # API routes
│   ├── tests.py                  # Unit tests
│   ├── admin.py                  # Admin interface
│   └── management/
│       └── commands/
│           └── load_data.py      # Load CSV data
├── data/                         # Sample data
│   ├── customer_data.csv
│   └── loan_data.csv
├── Dockerfile                    # Docker image
├── docker-compose.yml            # Docker Compose config
├── requirements.txt              # Python dependencies
├── manage.py                     # Django CLI
├── README.md                     # Full documentation
├── API_DOCUMENTATION.md          # API reference
├── QUICKSTART.md                 # This file
├── setup.sh                      # Linux/Mac setup script
├── setup.bat                     # Windows setup script
└── .env.example                  # Environment template
```

---

## Common Commands

### Docker Commands
```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f web

# Access Django shell
docker-compose exec web python manage.py shell

# Run migrations
docker-compose exec web python manage.py migrate

# Run tests
docker-compose exec web python manage.py test

# Restart a service
docker-compose restart web
```

### Django Commands
```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run tests
python manage.py test

# Access shell
python manage.py shell

# Load data
python manage.py load_data

# Collect static files
python manage.py collectstatic
```

---

## Testing the API

### Test with cURL

**Register a customer:**
```bash
curl -X POST http://localhost:8000/api/register \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "John",
    "last_name": "Doe",
    "age": 30,
    "monthly_income": 50000,
    "phone_number": "9876543210"
  }'
```

**Check eligibility:**
```bash
curl -X POST http://localhost:8000/api/check-eligibility \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": 1,
    "loan_amount": 100000,
    "interest_rate": 12,
    "tenure": 12
  }'
```

**Create a loan:**
```bash
curl -X POST http://localhost:8000/api/create-loan \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": 1,
    "loan_amount": 100000,
    "interest_rate": 12,
    "tenure": 12
  }'
```

**View loan:**
```bash
curl -X GET http://localhost:8000/api/view-loan/1001
```

**View customer loans:**
```bash
curl -X GET http://localhost:8000/api/view-loans/1
```

See [API_DOCUMENTATION.md](API_DOCUMENTATION.md) for complete API reference.

---

## Troubleshooting

### Port already in use
```bash
# Find process using port 8000
lsof -i :8000  # Linux/Mac
netstat -ano | findstr :8000  # Windows

# Kill the process
kill -9 <PID>  # Linux/Mac
taskkill /PID <PID> /F  # Windows
```

### Database connection error
```bash
# Check PostgreSQL is running
docker ps | grep postgres

# Check database
docker-compose exec db psql -U postgres -l
```

### Redis connection error
```bash
# Check Redis is running
docker ps | grep redis

# Test Redis
docker-compose exec redis redis-cli ping
```

### Celery tasks not running
```bash
# Check Celery worker
docker-compose logs celery

# Restart Celery
docker-compose restart celery
```

---

## Performance Tips

1. **Database Indexing**: Already implemented on frequently queried fields
2. **Async Processing**: Long-running tasks use Celery
3. **Caching**: Can be added to frequently accessed data
4. **Pagination**: Implemented on list endpoints
5. **Connection Pooling**: PostgreSQL connection pooling can be added

---

## Security Checklist

For production deployment:
- [ ] Change SECRET_KEY in settings
- [ ] Set DEBUG=False
- [ ] Configure ALLOWED_HOSTS
- [ ] Use strong database password
- [ ] Enable HTTPS
- [ ] Configure CORS properly
- [ ] Add rate limiting
- [ ] Add request logging
- [ ] Regular security updates

---

## Next Steps

1. Review [API_DOCUMENTATION.md](API_DOCUMENTATION.md) for complete API reference
2. Check [README.md](README.md) for detailed documentation
3. Run tests: `python manage.py test`
4. Explore Django admin: http://localhost:8000/admin/
5. Review database models in `core/models.py`
6. Add more business logic as needed

---

## Support

- Check logs: `docker-compose logs [service]`
- Access shell: `docker-compose exec web python manage.py shell`
- View database: `docker-compose exec db psql -U postgres -d credit_system`

For more help, see README.md or API_DOCUMENTATION.md
