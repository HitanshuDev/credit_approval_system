#!/bin/bash
set -e

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}==================================${NC}"
echo -e "${BLUE}Credit Approval System Setup${NC}"
echo -e "${BLUE}==================================${NC}\n"

echo -e "${GREEN}Step 1: Building Docker images...${NC}"
docker-compose build

echo -e "${GREEN}Step 2: Starting services...${NC}"
docker-compose up -d

echo -e "${GREEN}Step 3: Waiting for database to be ready...${NC}"
sleep 10

echo -e "${GREEN}Step 4: Running migrations...${NC}"
docker-compose exec -T web python manage.py migrate

echo -e "${GREEN}Step 5: Loading initial data...${NC}"
docker-compose exec -T web python manage.py load_data

echo -e "${GREEN}Step 6: Creating superuser...${NC}"
echo "Enter superuser credentials:"
docker-compose exec web python manage.py createsuperuser

echo -e "${GREEN}Step 7: Collecting static files...${NC}"
docker-compose exec -T web python manage.py collectstatic --noinput

echo -e "${BLUE}==================================${NC}"
echo -e "${GREEN}Setup Complete!${NC}"
echo -e "${BLUE}==================================${NC}\n"

echo -e "${GREEN}Services are running:${NC}"
echo -e "  - Django API: http://localhost:8000"
echo -e "  - Admin Panel: http://localhost:8000/admin"
echo -e "  - PostgreSQL: localhost:5432"
echo -e "  - Redis: localhost:6379\n"

echo -e "${GREEN}Useful Commands:${NC}"
echo -e "  - View logs: docker-compose logs -f web"
echo -e "  - Stop services: docker-compose down"
echo -e "  - Run tests: docker-compose exec web python manage.py test"
echo -e "  - Access shell: docker-compose exec web python manage.py shell\n"
