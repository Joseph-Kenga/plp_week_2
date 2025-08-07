from django.shortcuts import render
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Sum, Q
from datetime import date, timedelta
from .models import LoanProduct, LoanApplication, Loan, LoanRepayment, LoanCollateral, LoanGuarantor
from .serializers import (
    LoanProductSerializer, LoanApplicationSerializer, LoanApplicationListSerializer,
    LoanSerializer, LoanListSerializer, LoanCreateSerializer, LoanRepaymentSerializer,
    LoanCollateralSerializer, LoanGuarantorSerializer
)

# Create your views here.

class LoanProductViewSet(viewsets.ModelViewSet):
    queryset = LoanProduct.objects.all()
    serializer_class = LoanProductSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']
    ordering = ['name']

class LoanApplicationViewSet(viewsets.ModelViewSet):
    queryset = LoanApplication.objects.select_related('customer', 'loan_product', 'reviewed_by', 'applied_by')
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'loan_product', 'customer']
    search_fields = ['application_number', 'customer__customer_id', 'customer__first_name', 'customer__last_name']
    ordering_fields = ['applied_at', 'requested_amount']
    ordering = ['-applied_at']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return LoanApplicationListSerializer
        return LoanApplicationSerializer
    
    def perform_create(self, serializer):
        serializer.save(applied_by=self.request.user)
    
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        application = self.get_object()
        if application.status != 'SUBMITTED':
            return Response({'error': 'Application must be in submitted status'}, status=status.HTTP_400_BAD_REQUEST)
        
        approved_amount = request.data.get('approved_amount', application.requested_amount)
        review_notes = request.data.get('review_notes', '')
        
        application.status = 'APPROVED'
        application.approved_amount = approved_amount
        application.reviewed_by = request.user
        application.reviewed_at = date.today()
        application.review_notes = review_notes
        application.save()
        
        serializer = self.get_serializer(application)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        application = self.get_object()
        if application.status not in ['SUBMITTED', 'UNDER_REVIEW']:
            return Response({'error': 'Application cannot be rejected in current status'}, status=status.HTTP_400_BAD_REQUEST)
        
        review_notes = request.data.get('review_notes', '')
        
        application.status = 'REJECTED'
        application.reviewed_by = request.user
        application.reviewed_at = date.today()
        application.review_notes = review_notes
        application.save()
        
        serializer = self.get_serializer(application)
        return Response(serializer.data)

class LoanViewSet(viewsets.ModelViewSet):
    queryset = Loan.objects.select_related('customer', 'loan_product', 'application', 'disbursed_by').prefetch_related('repayments', 'collaterals', 'guarantors')
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'loan_product', 'customer']
    search_fields = ['loan_number', 'customer__customer_id', 'customer__first_name', 'customer__last_name']
    ordering_fields = ['created_at', 'disbursement_date', 'principal_amount']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return LoanListSerializer
        elif self.action == 'create':
            return LoanCreateSerializer
        return LoanSerializer
    
    def perform_create(self, serializer):
        loan = serializer.save(disbursed_by=self.request.user)
        # Calculate EMI
        loan.calculate_emi()
        loan.save()
        
        # Generate repayment schedule
        self.generate_repayment_schedule(loan)
    
    def generate_repayment_schedule(self, loan):
        """Generate repayment schedule for the loan"""
        current_date = loan.first_emi_date
        principal_remaining = loan.principal_amount
        
        for i in range(1, loan.tenure_months + 1):
            if loan.loan_product.interest_type == 'FLAT':
                # Flat rate calculation
                principal_component = loan.principal_amount / loan.tenure_months
                interest_component = loan.monthly_emi - principal_component
            else:
                # Reducing balance calculation
                monthly_rate = loan.interest_rate / (12 * 100)
                interest_component = principal_remaining * monthly_rate
                principal_component = loan.monthly_emi - interest_component
            
            LoanRepayment.objects.create(
                loan=loan,
                installment_number=i,
                due_date=current_date,
                due_amount=loan.monthly_emi,
                principal_component=principal_component,
                interest_component=interest_component,
                outstanding_principal=principal_remaining - principal_component,
                outstanding_interest=0
            )
            
            principal_remaining -= principal_component
            current_date += timedelta(days=30)  # Approximate monthly
    
    @action(detail=True, methods=['get'])
    def repayment_schedule(self, request, pk=None):
        loan = self.get_object()
        repayments = loan.repayments.all()
        serializer = LoanRepaymentSerializer(repayments, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def make_payment(self, request, pk=None):
        loan = self.get_object()
        amount = request.data.get('amount', 0)
        payment_date = request.data.get('payment_date', date.today())
        
        # Find the next pending repayment
        next_repayment = loan.repayments.filter(status='PENDING').first()
        if not next_repayment:
            return Response({'error': 'No pending repayments found'}, status=status.HTTP_400_BAD_REQUEST)
        
        next_repayment.paid_amount += amount
        next_repayment.paid_date = payment_date
        
        if next_repayment.paid_amount >= next_repayment.due_amount:
            next_repayment.status = 'PAID'
        else:
            next_repayment.status = 'PARTIAL'
        
        next_repayment.save()
        
        # Update loan outstanding amounts
        loan.outstanding_principal -= next_repayment.principal_component
        loan.save()
        
        return Response({'message': 'Payment recorded successfully'})

class LoanRepaymentViewSet(viewsets.ModelViewSet):
    queryset = LoanRepayment.objects.select_related('loan', 'loan__customer')
    serializer_class = LoanRepaymentSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['loan', 'status']
    ordering_fields = ['due_date', 'installment_number']
    ordering = ['due_date']
    
    @action(detail=False, methods=['get'])
    def overdue(self, request):
        overdue_repayments = self.queryset.filter(
            due_date__lt=date.today(),
            status__in=['PENDING', 'PARTIAL']
        )
        serializer = self.get_serializer(overdue_repayments, many=True)
        return Response(serializer.data)

class LoanCollateralViewSet(viewsets.ModelViewSet):
    queryset = LoanCollateral.objects.select_related('loan')
    serializer_class = LoanCollateralSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['loan', 'collateral_type']

class LoanGuarantorViewSet(viewsets.ModelViewSet):
    queryset = LoanGuarantor.objects.select_related('loan', 'guarantor')
    serializer_class = LoanGuarantorSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['loan', 'guarantor']
