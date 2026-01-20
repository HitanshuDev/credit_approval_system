import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'credit_system.settings')
django.setup()

from django.test import TestCase
from decimal import Decimal
from core.models import Customer, Loan
from core.utils import calculate_monthly_emi, calculate_credit_score, get_approval_decision


class EMICalculationTest(TestCase):
    """Test EMI calculation"""
    
    def test_emi_calculation(self):
        """Test monthly EMI calculation"""
        principal = Decimal(100000)
        interest_rate = Decimal(12)
        tenure = 12
        
        emi = calculate_monthly_emi(principal, interest_rate, tenure)
        
        # EMI should be positive and less than principal/tenure
        self.assertGreater(emi, 0)
        self.assertLess(emi, principal / Decimal(tenure))
    
    def test_emi_zero_interest(self):
        """Test EMI with zero interest"""
        principal = Decimal(100000)
        interest_rate = Decimal(0)
        tenure = 12
        
        emi = calculate_monthly_emi(principal, interest_rate, tenure)
        expected = principal / Decimal(tenure)
        
        self.assertEqual(emi, expected)


class CustomerTestCase(TestCase):
    """Test Customer model"""
    
    def setUp(self):
        """Create test customer"""
        self.customer = Customer.objects.create(
            first_name='John',
            last_name='Doe',
            age=30,
            phone_number='9999999999',
            monthly_salary=Decimal(50000),
            approved_limit=Decimal(1800000),
        )
    
    def test_customer_creation(self):
        """Test customer creation"""
        self.assertEqual(self.customer.first_name, 'John')
        self.assertEqual(self.customer.last_name, 'Doe')
        self.assertEqual(self.customer.monthly_salary, Decimal(50000))


class LoanTestCase(TestCase):
    """Test Loan model"""
    
    def setUp(self):
        """Create test customer and loan"""
        self.customer = Customer.objects.create(
            first_name='John',
            last_name='Doe',
            age=30,
            phone_number='9999999999',
            monthly_salary=Decimal(50000),
            approved_limit=Decimal(1800000),
        )
        
        self.loan = Loan.objects.create(
            customer=self.customer,
            loan_amount=Decimal(100000),
            tenure=12,
            interest_rate=Decimal(12),
            monthly_repayment=Decimal(8884.90),
            status='ACTIVE',
        )
    
    def test_loan_creation(self):
        """Test loan creation"""
        self.assertEqual(self.loan.customer, self.customer)
        self.assertEqual(self.loan.loan_amount, Decimal(100000))
        self.assertEqual(self.loan.tenure, 12)
    
    def test_remaining_emis(self):
        """Test remaining EMI calculation"""
        self.assertEqual(self.loan.remaining_emis, 12)
        
        self.loan.total_emis_paid = 5
        self.assertEqual(self.loan.remaining_emis, 7)


class CreditScoreTestCase(TestCase):
    """Test credit score calculation"""
    
    def setUp(self):
        """Create test data"""
        self.customer = Customer.objects.create(
            first_name='John',
            last_name='Doe',
            age=30,
            phone_number='9999999999',
            monthly_salary=Decimal(50000),
            approved_limit=Decimal(1800000),
        )
    
    def test_new_customer_credit_score(self):
        """Test new customer credit score"""
        score = calculate_credit_score(self.customer)
        self.assertEqual(score, 30)  # Base score for new customer
    
    def test_credit_score_with_loans(self):
        """Test credit score with existing loans"""
        # Create some loans
        for i in range(3):
            Loan.objects.create(
                customer=self.customer,
                loan_amount=Decimal(100000),
                tenure=12,
                interest_rate=Decimal(12),
                monthly_repayment=Decimal(8884.90),
                emis_paid_on_time=12,
                status='CLOSED',
            )
        
        score = calculate_credit_score(self.customer)
        self.assertGreater(score, 30)


class ApprovalDecisionTestCase(TestCase):
    """Test approval decision logic"""
    
    def setUp(self):
        """Create test customer"""
        self.customer = Customer.objects.create(
            first_name='John',
            last_name='Doe',
            age=30,
            phone_number='9999999999',
            monthly_salary=Decimal(50000),
            approved_limit=Decimal(1800000),
        )
    
    def test_approval_decision_new_customer(self):
        """Test approval decision for new customer"""
        decision = get_approval_decision(
            self.customer,
            Decimal(100000),
            Decimal(12),
            12
        )
        
        self.assertIsNotNone(decision)
        self.assertIn('approval', decision)
        self.assertIn('monthly_emi', decision)
        self.assertIn('corrected_interest_rate', decision)
