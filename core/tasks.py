from core.celery_app import app
from celery import shared_task
from core.models import Customer, Loan
from openpyxl import load_workbook
from decimal import Decimal
from datetime import datetime
import os


@shared_task
def ingest_customer_data(file_path):
    """
    Background task to ingest customer data from Excel file
    """
    try:
        if not os.path.exists(file_path):
            return {'status': 'error', 'message': f'File not found: {file_path}'}
        
        wb = load_workbook(file_path)
        ws = wb.active
        
        count = 0
        for row in ws.iter_rows(min_row=2, values_only=True):
            if not row[0]:  # Skip empty rows
                continue
            
            customer_id, first_name, last_name, phone_number, monthly_salary, approved_limit, current_debt = row
            
            Customer.objects.update_or_create(
                customer_id=int(customer_id),
                defaults={
                    'first_name': first_name,
                    'last_name': last_name,
                    'phone_number': str(phone_number),
                    'monthly_salary': Decimal(str(monthly_salary)),
                    'approved_limit': Decimal(str(approved_limit)),
                    'current_debt': Decimal(str(current_debt)) if current_debt else Decimal(0),
                }
            )
            count += 1
        
        return {'status': 'success', 'message': f'Ingested {count} customers'}
    
    except Exception as e:
        return {'status': 'error', 'message': str(e)}


@shared_task
def ingest_loan_data(file_path):
    """
    Background task to ingest loan data from Excel file
    """
    try:
        if not os.path.exists(file_path):
            return {'status': 'error', 'message': f'File not found: {file_path}'}
        
        wb = load_workbook(file_path)
        ws = wb.active
        
        count = 0
        for row in ws.iter_rows(min_row=2, values_only=True):
            if not row[0]:  # Skip empty rows
                continue
            
            customer_id, loan_id, loan_amount, tenure, interest_rate, monthly_repayment, emis_paid_on_time, start_date, end_date = row
            
            try:
                customer = Customer.objects.get(customer_id=int(customer_id))
                
                # Parse dates
                if isinstance(start_date, str):
                    start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
                if end_date and isinstance(end_date, str):
                    end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
                
                Loan.objects.update_or_create(
                    loan_id=int(loan_id),
                    defaults={
                        'customer': customer,
                        'loan_amount': Decimal(str(loan_amount)),
                        'tenure': int(tenure),
                        'interest_rate': Decimal(str(interest_rate)),
                        'monthly_repayment': Decimal(str(monthly_repayment)),
                        'emis_paid_on_time': int(emis_paid_on_time),
                        'start_date': start_date,
                        'end_date': end_date,
                    }
                )
                count += 1
            except Customer.DoesNotExist:
                continue
        
        return {'status': 'success', 'message': f'Ingested {count} loans'}
    
    except Exception as e:
        return {'status': 'error', 'message': str(e)}
