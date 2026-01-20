from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from decimal import Decimal
from django.shortcuts import get_object_or_404

from core.models import Customer, Loan
from core.serializers import (
    RegisterRequestSerializer, RegisterResponseSerializer,
    CheckEligibilityRequestSerializer, CheckEligibilityResponseSerializer,
    CreateLoanRequestSerializer, CreateLoanResponseSerializer,
    CustomerDetailSerializer, ViewLoanResponseSerializer, ViewLoansItemSerializer
)
from core.utils import (
    calculate_monthly_emi, get_approval_decision, get_remaining_emis_for_loan
)


class RegisterView(APIView):
    """
    Register a new customer with approved limit = 36 * monthly_salary
    """
    
    def post(self, request):
        try:
            serializer = RegisterRequestSerializer(data=request.data)
            if not serializer.is_valid():
                return Response(
                    {'errors': serializer.errors},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Calculate approved limit (36 * monthly_salary rounded to nearest lakh)
            monthly_income = serializer.validated_data['monthly_income']
            approved_limit = monthly_income * Decimal(36)
            
            # Round to nearest lakh
            lakh = Decimal(100000)
            approved_limit = (approved_limit / lakh).quantize(Decimal('1')) * lakh
            
            # Create customer
            customer = Customer.objects.create(
                first_name=serializer.validated_data['first_name'],
                last_name=serializer.validated_data['last_name'],
                age=serializer.validated_data['age'],
                phone_number=serializer.validated_data['phone_number'],
                monthly_salary=monthly_income,
                approved_limit=approved_limit,
            )
            
            # Prepare response
            response_data = {
                'customer_id': customer.customer_id,
                'name': f"{customer.first_name} {customer.last_name}",
                'age': customer.age,
                'monthly_income': customer.monthly_salary,
                'approved_limit': customer.approved_limit,
                'phone_number': customer.phone_number,
            }
            
            response_serializer = RegisterResponseSerializer(response_data)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)
        
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class CheckEligibilityView(APIView):
    """
    Check loan eligibility based on credit score
    """
    
    def post(self, request):
        try:
            serializer = CheckEligibilityRequestSerializer(data=request.data)
            if not serializer.is_valid():
                return Response(
                    {'errors': serializer.errors},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            customer_id = serializer.validated_data['customer_id']
            loan_amount = serializer.validated_data['loan_amount']
            interest_rate = serializer.validated_data['interest_rate']
            tenure = serializer.validated_data['tenure']
            
            # Get customer
            try:
                customer = Customer.objects.get(customer_id=customer_id)
            except Customer.DoesNotExist:
                return Response(
                    {'error': 'Customer not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Get approval decision
            decision = get_approval_decision(customer, loan_amount, interest_rate, tenure)
            
            response_data = {
                'customer_id': customer_id,
                'approval': decision['approval'],
                'interest_rate': interest_rate,
                'corrected_interest_rate': decision['corrected_interest_rate'],
                'tenure': tenure,
                'monthly_installment': decision['monthly_emi'],
            }
            
            response_serializer = CheckEligibilityResponseSerializer(response_data)
            return Response(response_serializer.data, status=status.HTTP_200_OK)
        
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class CreateLoanView(APIView):
    """
    Process a new loan based on eligibility
    """
    
    def post(self, request):
        try:
            serializer = CreateLoanRequestSerializer(data=request.data)
            if not serializer.is_valid():
                return Response(
                    {'errors': serializer.errors},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            customer_id = serializer.validated_data['customer_id']
            loan_amount = serializer.validated_data['loan_amount']
            interest_rate = serializer.validated_data['interest_rate']
            tenure = serializer.validated_data['tenure']
            
            # Get customer
            try:
                customer = Customer.objects.get(customer_id=customer_id)
            except Customer.DoesNotExist:
                return Response(
                    {'error': 'Customer not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Get approval decision
            decision = get_approval_decision(customer, loan_amount, interest_rate, tenure)
            
            response_data = {
                'customer_id': customer_id,
                'loan_approved': decision['approval'],
                'message': decision['message'],
                'monthly_installment': decision['monthly_emi'],
                'loan_id': None,
            }
            
            # If approved, create the loan
            if decision['approval']:
                loan = Loan.objects.create(
                    customer=customer,
                    loan_amount=loan_amount,
                    tenure=tenure,
                    interest_rate=decision['corrected_interest_rate'],
                    monthly_repayment=decision['monthly_emi'],
                    status='ACTIVE',
                )
                response_data['loan_id'] = loan.loan_id
                response_data['message'] = 'Loan approved and created successfully'
            
            response_serializer = CreateLoanResponseSerializer(response_data)
            return Response(
                response_serializer.data,
                status=status.HTTP_201_CREATED if decision['approval'] else status.HTTP_400_BAD_REQUEST
            )
        
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class ViewLoanView(APIView):
    """
    View loan details and customer details
    """
    
    def get(self, request, loan_id):
        try:
            loan = get_object_or_404(Loan, loan_id=loan_id)
            
            customer_data = {
                'customer_id': loan.customer.customer_id,
                'first_name': loan.customer.first_name,
                'last_name': loan.customer.last_name,
                'phone_number': loan.customer.phone_number,
                'age': loan.customer.age,
            }
            
            response_data = {
                'loan_id': loan.loan_id,
                'customer': customer_data,
                'loan_amount': loan.loan_amount,
                'interest_rate': loan.interest_rate,
                'monthly_installment': loan.monthly_repayment,
                'tenure': loan.tenure,
            }
            
            response_serializer = ViewLoanResponseSerializer(response_data)
            return Response(response_serializer.data, status=status.HTTP_200_OK)
        
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class ViewLoansView(APIView):
    """
    View all current loans by customer id
    """
    
    def get(self, request, customer_id):
        try:
            # Get customer
            try:
                customer = Customer.objects.get(customer_id=customer_id)
            except Customer.DoesNotExist:
                return Response(
                    {'error': 'Customer not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Get all active loans for customer
            loans = customer.loans.filter(status='ACTIVE')
            
            response_data = []
            for loan in loans:
                loan_item = {
                    'loan_id': loan.loan_id,
                    'loan_amount': loan.loan_amount,
                    'interest_rate': loan.interest_rate,
                    'monthly_installment': loan.monthly_repayment,
                    'repayments_left': get_remaining_emis_for_loan(loan),
                }
                response_data.append(loan_item)
            
            serializer = ViewLoansItemSerializer(response_data, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)
        
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
