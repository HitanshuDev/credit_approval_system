from decimal import Decimal
import calendar
from datetime import datetime, timedelta
from core.models import Loan, Customer


def calculate_monthly_emi(principal: Decimal, annual_interest_rate: Decimal, tenure_months: int) -> Decimal:
    """
    Calculate Monthly EMI using compound interest scheme.
    Formula: EMI = P * [r(1+r)^n] / [(1+r)^n - 1]
    where r = monthly interest rate and n = number of months
    """
    if tenure_months <= 0:
        return Decimal(0)

    principal = Decimal(str(principal))
    annual_interest_rate = Decimal(str(annual_interest_rate))
    
    # Convert annual rate to monthly rate
    monthly_rate = annual_interest_rate / Decimal(1200)
    
    if monthly_rate == 0:
        return principal / Decimal(tenure_months)
    
    # EMI = P * [r(1+r)^n] / [(1+r)^n - 1]
    one_plus_r = Decimal(1) + monthly_rate
    numerator = principal * monthly_rate * (one_plus_r ** tenure_months)
    denominator = (one_plus_r ** tenure_months) - Decimal(1)
    
    emi = numerator / denominator
    return emi.quantize(Decimal('0.01'))


def calculate_credit_score(customer: Customer) -> int:
    """
    Calculate credit score out of 100 based on:
    1. Past loans paid on time
    2. Number of loans taken in past
    3. Loan activity in current year
    4. Loan approved volume
    5. If sum of current loans > approved limit, return 0
    """
    
    # Check if sum of current loans > approved limit
    active_loans = customer.loans.filter(status='ACTIVE')
    total_current_debt = sum(loan.loan_amount for loan in active_loans)
    
    if total_current_debt > customer.approved_limit:
        return 0
    
    score = 50  # Base score
    
    # Get all loans for customer
    all_loans = customer.loans.all()
    total_loans = all_loans.count()
    
    if total_loans == 0:
        return 30  # New customer with no history
    
    # 1. Past loans paid on time (0-20 points)
    emis_paid_on_time = sum(loan.emis_paid_on_time for loan in all_loans)
    total_emis = sum(loan.tenure for loan in all_loans)
    
    if total_emis > 0:
        on_time_percentage = (emis_paid_on_time / total_emis) * 100
        score += min(20, (on_time_percentage / 100) * 20)
    
    # 2. Number of loans taken (0-15 points)
    if total_loans >= 5:
        score += 15
    elif total_loans >= 3:
        score += 10
    elif total_loans >= 1:
        score += 5
    
    # 3. Loan activity in current year (0-10 points)
    current_year = datetime.now().year
    current_year_loans = all_loans.filter(start_date__year=current_year).count()
    
    if current_year_loans >= 2:
        score += 10
    elif current_year_loans == 1:
        score += 5
    
    # 4. Loan approved volume (0-5 points)
    total_approved_volume = sum(loan.loan_amount for loan in all_loans)
    if total_approved_volume >= customer.approved_limit:
        score += 5
    elif total_approved_volume >= (customer.approved_limit * Decimal('0.75')):
        score += 3
    
    return min(100, score)


def get_approval_decision(
    customer: Customer,
    loan_amount: Decimal,
    interest_rate: Decimal,
    tenure: int
) -> dict:
    """
    Determine loan approval based on credit score and EMI ratio.
    Returns dict with approval status, corrected interest rate, and monthly EMI.
    """
    
    credit_score = calculate_credit_score(customer)
    
    # Calculate monthly EMI
    monthly_emi = calculate_monthly_emi(loan_amount, interest_rate, tenure)
    
    # Check if sum of all current EMIs > 50% of monthly salary
    active_loans = customer.loans.filter(status='ACTIVE')
    current_emi_sum = sum(loan.monthly_repayment for loan in active_loans)
    current_emi_sum += monthly_emi
    
    emi_to_salary_ratio = (current_emi_sum / customer.monthly_salary) * 100
    
    approval = False
    corrected_interest_rate = interest_rate
    approval_message = "Loan approved"
    
    # If sum of EMIs > 50% of salary, don't approve
    if emi_to_salary_ratio > 50:
        approval = False
        approval_message = "Sum of all EMIs exceeds 50% of monthly salary"
        return {
            'approval': approval,
            'interest_rate': interest_rate,
            'corrected_interest_rate': corrected_interest_rate,
            'monthly_emi': monthly_emi,
            'message': approval_message,
            'credit_score': credit_score
        }
    
    # Check credit score and apply rules
    if credit_score > 50:
        approval = True
    elif 30 < credit_score <= 50:
        if interest_rate > 12:
            approval = True
        else:
            corrected_interest_rate = Decimal('12')
            monthly_emi = calculate_monthly_emi(loan_amount, corrected_interest_rate, tenure)
            approval = True
            approval_message = "Loan approved with corrected interest rate"
    elif 10 < credit_score <= 30:
        if interest_rate > 16:
            approval = True
        else:
            corrected_interest_rate = Decimal('16')
            monthly_emi = calculate_monthly_emi(loan_amount, corrected_interest_rate, tenure)
            approval = True
            approval_message = "Loan approved with corrected interest rate"
    else:  # credit_score <= 10
        approval = False
        approval_message = "Credit score too low to approve loan"
    
    return {
        'approval': approval,
        'interest_rate': interest_rate,
        'corrected_interest_rate': corrected_interest_rate,
        'monthly_emi': monthly_emi,
        'message': approval_message,
        'credit_score': credit_score
    }


def get_remaining_emis_for_loan(loan: Loan) -> int:
    """Calculate remaining EMIs for a loan"""
    return max(0, loan.tenure - loan.total_emis_paid)
