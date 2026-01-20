# Credit Approval System

A Django-based REST API for a credit approval system with loan eligibility checking, loan management, and background task processing using Celery.

## Features

- **Customer Registration**: Register new customers with auto-calculated approved credit limits
- **Loan Eligibility Check**: Assess loan eligibility based on credit scores
- **Loan Management**: Create, view, and track loans
- **Credit Score Calculation**: Dynamic credit scoring based on loan history
- **Compound Interest EMI**: Monthly EMI calculation using compound interest formula
- **Background Task Processing**: Data ingestion and processing using Celery
- **Docker Support**: Complete Docker and Docker Compose setup
- **PostgreSQL Database**: Persistent data storage
- **REST API**: Comprehensive REST API with proper error handling

## Project Structure

```
credit_approval_system/
├── credit_system/          # Django project settings
│   ├── settings.py        # Project settings
│   ├── urls.py            # URL routing
│   ├── celery.py          # Celery configuration
│   └── wsgi.py
├── core/                  # Main application
│   ├── models.py          # Data models (Customer, Loan)
│   ├── views.py           # API views
│   ├── serializers.py     # DRF serializers
│   ├── utils.py           # Utility functions (EMI, credit score)
│   ├── tasks.py           # Celery tasks
│   ├── urls.py            # API URLs
│   ├── tests.py           # Unit tests
│   └── admin.py           # Django admin
├── data/                  # Sample data files
│   ├── customer_data.csv
│   └── loan_data.csv
├── Dockerfile            # Docker image
├── docker-compose.yml    # Docker Compose configuration
├── requirements.txt      # Python dependencies
└── manage.py            # Django management
```

## Requirements

- Python 3.11+
- Django 4.2+
- PostgreSQL 15
- Redis 7
- Docker & Docker Compose

## Installation & Setup

### Option 1: Using Docker Compose (Recommended)

```bash
# Clone the repository
git clone <repository-url>
cd credit_approval_system

# Run the entire stack
docker-compose up -d

# Run migrations
docker-compose exec web python manage.py migrate

# Load initial data (optional)
docker-compose exec web python manage.py shell
```

### Option 2: Local Development

```bash
# Clone the repository
git clone <repository-url>
cd credit_approval_system

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup PostgreSQL database
# Create database: credit_system
# Create user: postgres (password: postgres)

# Setup Redis
# Redis should be running on localhost:6379

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run development server
python manage.py runserver

# In another terminal, run Celery worker
celery -A credit_system worker -l info

# In another terminal, run Celery Beat (for scheduled tasks)
celery -A credit_system beat -l info
```

## Environment Variables

Create a `.env` file in the root directory:

```env
DEBUG=True
SECRET_KEY=your-secret-key
DB_NAME=credit_system
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

## API Endpoints

### 1. Register Customer
**POST** `/api/register`

Request:
```json
{
  "first_name": "John",
  "last_name": "Doe",
  "age": 30,
  "monthly_income": 50000,
  "phone_number": "9876543210"
}
```

Response:
```json
{
  "customer_id": 1,
  "name": "John Doe",
  "age": 30,
  "monthly_income": 50000,
  "approved_limit": 1800000,
  "phone_number": "9876543210"
}
```

### 2. Check Loan Eligibility
**POST** `/api/check-eligibility`

Request:
```json
{
  "customer_id": 1,
  "loan_amount": 100000,
  "interest_rate": 12,
  "tenure": 12
}
```

Response:
```json
{
  "customer_id": 1,
  "approval": true,
  "interest_rate": 12,
  "corrected_interest_rate": 12,
  "tenure": 12,
  "monthly_installment": 8884.90
}
```

### 3. Create Loan
**POST** `/api/create-loan`

Request:
```json
{
  "customer_id": 1,
  "loan_amount": 100000,
  "interest_rate": 12,
  "tenure": 12
}
```

Response:
```json
{
  "loan_id": 1001,
  "customer_id": 1,
  "loan_approved": true,
  "message": "Loan approved and created successfully",
  "monthly_installment": 8884.90
}
```

### 4. View Loan Details
**GET** `/api/view-loan/{loan_id}`

Response:
```json
{
  "loan_id": 1001,
  "customer": {
    "customer_id": 1,
    "first_name": "John",
    "last_name": "Doe",
    "phone_number": "9876543210",
    "age": 30
  },
  "loan_amount": 100000,
  "interest_rate": 12,
  "monthly_installment": 8884.90,
  "tenure": 12
}
```

### 5. View Customer Loans
**GET** `/api/view-loans/{customer_id}`

Response:
```json
[
  {
    "loan_id": 1001,
    "loan_amount": 100000,
    "interest_rate": 12,
    "monthly_installment": 8884.90,
    "repayments_left": 10
  }
]
```

## Credit Score Calculation

The credit score (0-100) is calculated based on:

1. **Past Loans Paid On Time** (0-20 points): Percentage of EMIs paid on time
2. **Number of Loans Taken** (0-15 points): More loans = higher score
3. **Loan Activity in Current Year** (0-10 points): Recent loan activity
4. **Loan Approved Volume** (0-5 points): Total loan amount relative to approved limit
5. **Current Debt Threshold**: If sum of current loans > approved limit, score = 0

## Loan Approval Rules

Based on credit score:

- **Score > 50**: Approve any loan
- **Score 30-50**: Approve loans with interest rate > 12%
- **Score 10-30**: Approve loans with interest rate > 16%
- **Score < 10**: Reject all loans
- **EMI Ratio > 50%**: Reject (sum of all EMIs > 50% of monthly salary)

## EMI Calculation

Using compound interest formula:
```
EMI = P * [r(1+r)^n] / [(1+r)^n - 1]
```

Where:
- P = Loan amount (principal)
- r = Monthly interest rate (annual rate / 1200)
- n = Number of months (tenure)

## Running Tests

```bash
# Run all tests
python manage.py test

# Run specific test class
python manage.py test core.tests.EMICalculationTest

# Run with coverage
pip install coverage
coverage run --source='.' manage.py test
coverage report
```

## Database Models

### Customer Model
- `customer_id` (Primary Key)
- `first_name`
- `last_name`
- `age`
- `phone_number`
- `monthly_salary`
- `approved_limit`
- `current_debt`
- `created_at`
- `updated_at`

### Loan Model
- `loan_id` (Primary Key)
- `customer_id` (Foreign Key)
- `loan_amount`
- `tenure`
- `interest_rate`
- `monthly_repayment`
- `status` (ACTIVE, CLOSED, REJECTED, PENDING)
- `start_date`
- `end_date`
- `emis_paid_on_time`
- `total_emis_paid`
- `created_at`
- `updated_at`

## Background Tasks (Celery)

### Data Ingestion Tasks

```python
from core.tasks import ingest_customer_data, ingest_loan_data

# Ingest customer data
ingest_customer_data.delay('/path/to/customer_data.csv')

# Ingest loan data
ingest_loan_data.delay('/path/to/loan_data.csv')
```

## Admin Panel

Access Django admin at `http://localhost:8000/admin`

Default credentials (create with `python manage.py createsuperuser`):
- Username: admin
- Password: (as set during creation)

## Troubleshooting

### Database connection error
```bash
# Check PostgreSQL is running
docker ps | grep postgres

# Check database exists
docker-compose exec db psql -U postgres -l
```

### Redis connection error
```bash
# Check Redis is running
docker ps | grep redis

# Test Redis connection
docker-compose exec redis redis-cli ping
```

### Celery not processing tasks
```bash
# Check Celery worker logs
docker-compose logs celery

# Restart Celery worker
docker-compose restart celery
```

## Development

### Code Organization

- **views.py**: API endpoints using Django REST Framework
- **models.py**: Database models (Customer, Loan)
- **serializers.py**: DRF serializers for request/response validation
- **utils.py**: Business logic (EMI calculation, credit score, approval)
- **tasks.py**: Celery background tasks
- **tests.py**: Unit tests

### Adding New Features

1. Create models in `core/models.py`
2. Create serializers in `core/serializers.py`
3. Create views/endpoints in `core/views.py`
4. Add URLs in `core/urls.py`
5. Write tests in `core/tests.py`
6. Update documentation

## Performance Considerations

- Database indexes on frequently queried fields
- Async task processing with Celery for long-running operations
- Redis caching for frequently accessed data
- Pagination for list endpoints

## Security

- CSRF protection enabled
- CORS configuration for allowed origins
- Environment variables for sensitive data
- Input validation on all endpoints
- SQL injection prevention (using ORM)

## Deployment

### Production Setup

1. Use a production WSGI server (gunicorn already configured)
2. Use a production database (PostgreSQL setup included)
3. Use a reverse proxy (nginx)
4. Enable HTTPS
5. Set `DEBUG=False` in environment
6. Use strong `SECRET_KEY`
7. Configure ALLOWED_HOSTS properly
8. Use environment variables for sensitive data

### Example nginx configuration
```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /static/ {
        alias /app/staticfiles/;
    }
}
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Write tests
5. Submit a pull request

## License

MIT License - see LICENSE file for details

## Contact

For issues and questions, please open an issue on GitHub.
