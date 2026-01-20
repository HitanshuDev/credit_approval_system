import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'credit_system.settings')
django.setup()

from django.core.management.base import BaseCommand
from core.models import Customer, Loan
from core.tasks import ingest_customer_data, ingest_loan_data
import csv
from decimal import Decimal
from datetime import datetime


class Command(BaseCommand):
    help = 'Load initial data from CSV files'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Loading initial data...'))
        
        # Load customers
        customer_file = '/app/data/customer_data.csv'
        if os.path.exists(customer_file):
            self.load_customers(customer_file)
            self.stdout.write(self.style.SUCCESS(f'Successfully loaded customers from {customer_file}'))
        
        # Load loans
        loan_file = '/app/data/loan_data.csv'
        if os.path.exists(loan_file):
            self.load_loans(loan_file)
            self.stdout.write(self.style.SUCCESS(f'Successfully loaded loans from {loan_file}'))
    
    def load_customers(self, file_path):
        """Load customers from CSV file"""
        with open(file_path, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                Customer.objects.get_or_create(
                    customer_id=int(row['customer_id']),
                    defaults={
                        'first_name': row['first_name'],
                        'last_name': row['last_name'],
                        'phone_number': row['phone_number'],
                        'monthly_salary': Decimal(row['monthly_salary']),
                        'approved_limit': Decimal(row['approved_limit']),
                        'current_debt': Decimal(row.get('current_debt', 0)),
                    }
                )
    
    def load_loans(self, file_path):
        """Load loans from CSV file"""
        with open(file_path, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    customer = Customer.objects.get(customer_id=int(row['customer_id']))
                    # Handle multiple date formats: M/D/YYYY or YYYY-MM-DD
                    start_date_str = row['start_date'].strip()
                    end_date_str = row.get('end_date', '').strip() if row.get('end_date') else None
                    
                    if '/' in start_date_str:
                        start_date = datetime.strptime(start_date_str, '%m/%d/%Y').date()
                    else:
                        start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
                    
                    end_date = None
                    if end_date_str:
                        if '/' in end_date_str:
                            end_date = datetime.strptime(end_date_str, '%m/%d/%Y').date()
                        else:
                            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
                    
                    # Handle both 'monthly_repayment' and 'monthly_payment' column names
                    monthly_repayment = row.get('monthly_repayment') or row.get('monthly_payment', 0)
                    
                    Loan.objects.get_or_create(
                        loan_id=int(row['loan_id']),
                        defaults={
                            'customer': customer,
                            'loan_amount': Decimal(row['loan_amount']),
                            'tenure': int(row['tenure']),
                            'interest_rate': Decimal(row['interest_rate']),
                            'monthly_repayment': Decimal(monthly_repayment),
                            'emis_paid_on_time': int(row.get('emis_paid_on_time', 0)),
                            'total_emis_paid': int(row.get('total_emis_paid', 0)),
                            'start_date': start_date,
                            'end_date': end_date,
                        }
                    )
                except Customer.DoesNotExist:
                    continue
