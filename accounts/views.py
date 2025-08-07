from django.shortcuts import render
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Sum
from decimal import Decimal
from .models import AccountType, Account, SavingsGoal, AccountStatement, AccountAlert
from .serializers import (
    AccountTypeSerializer, AccountSerializer, AccountListSerializer, AccountCreateSerializer,
    SavingsGoalSerializer, AccountStatementSerializer, AccountAlertSerializer
)

# Create your views here.

class AccountTypeViewSet(viewsets.ModelViewSet):
    queryset = AccountType.objects.all()
    serializer_class = AccountTypeSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']
    ordering = ['name']

class AccountViewSet(viewsets.ModelViewSet):
    queryset = Account.objects.select_related('customer', 'account_type', 'created_by').prefetch_related('savings_goals', 'alerts')
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['account_type', 'status', 'customer']
    search_fields = ['account_number', 'customer__customer_id', 'customer__first_name', 'customer__last_name']
    ordering_fields = ['created_at', 'balance', 'opened_date']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return AccountListSerializer
        elif self.action == 'create':
            return AccountCreateSerializer
        return AccountSerializer
    
    def perform_create(self, serializer):
        account = serializer.save(created_by=self.request.user)
        # Set available balance equal to balance initially
        account.available_balance = account.balance
        account.save()
    
    @action(detail=True, methods=['post'])
    def deposit(self, request, pk=None):
        account = self.get_object()
        amount = Decimal(str(request.data.get('amount', 0)))
        
        if amount <= 0:
            return Response({'error': 'Amount must be greater than 0'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Update balance
        account.balance += amount
        account.available_balance += amount
        account.save()
        
        # Create transaction record (this would be handled by transaction service)
        return Response({
            'message': 'Deposit successful',
            'new_balance': account.balance,
            'available_balance': account.available_balance
        })
    
    @action(detail=True, methods=['post'])
    def withdraw(self, request, pk=None):
        account = self.get_object()
        amount = Decimal(str(request.data.get('amount', 0)))
        
        if amount <= 0:
            return Response({'error': 'Amount must be greater than 0'}, status=status.HTTP_400_BAD_REQUEST)
        
        if amount > account.available_balance:
            return Response({'error': 'Insufficient balance'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check minimum balance requirement
        if (account.balance - amount) < account.account_type.minimum_balance:
            return Response({'error': 'Cannot withdraw below minimum balance'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Update balance
        account.balance -= amount
        account.available_balance -= amount
        account.save()
        
        return Response({
            'message': 'Withdrawal successful',
            'new_balance': account.balance,
            'available_balance': account.available_balance
        })
    
    @action(detail=True, methods=['post'])
    def calculate_interest(self, request, pk=None):
        account = self.get_object()
        interest = account.calculate_interest()
        
        if interest > 0:
            # Credit interest to account
            account.balance += interest
            account.available_balance += interest
            account.total_interest_earned += interest
            account.last_interest_calculated = request.data.get('calculation_date')
            account.save()
            
            return Response({
                'message': 'Interest calculated and credited',
                'interest_amount': interest,
                'new_balance': account.balance
            })
        
        return Response({'message': 'No interest to calculate'})
    
    @action(detail=True, methods=['get'])
    def statement(self, request, pk=None):
        account = self.get_object()
        statements = account.statements.all()[:12]  # Last 12 statements
        serializer = AccountStatementSerializer(statements, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def transactions(self, request, pk=None):
        from transactions.serializers import TransactionListSerializer
        account = self.get_object()
        transactions = account.transaction_set.all()[:50]  # Latest 50 transactions
        serializer = TransactionListSerializer(transactions, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        total_accounts = self.queryset.count()
        active_accounts = self.queryset.filter(status='ACTIVE').count()
        total_balance = self.queryset.aggregate(Sum('balance'))['balance__sum'] or 0
        
        # Account type distribution
        account_type_stats = {}
        for account_type in AccountType.objects.all():
            count = self.queryset.filter(account_type=account_type).count()
            balance = self.queryset.filter(account_type=account_type).aggregate(Sum('balance'))['balance__sum'] or 0
            account_type_stats[account_type.name] = {
                'count': count,
                'total_balance': balance
            }
        
        return Response({
            'total_accounts': total_accounts,
            'active_accounts': active_accounts,
            'total_balance': total_balance,
            'account_type_distribution': account_type_stats
        })

class SavingsGoalViewSet(viewsets.ModelViewSet):
    queryset = SavingsGoal.objects.select_related('account', 'account__customer')
    serializer_class = SavingsGoalSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['account', 'is_achieved']
    ordering_fields = ['target_date', 'created_at']
    ordering = ['target_date']
    
    @action(detail=True, methods=['post'])
    def update_progress(self, request, pk=None):
        goal = self.get_object()
        amount = Decimal(str(request.data.get('amount', 0)))
        
        if amount < 0:
            return Response({'error': 'Amount cannot be negative'}, status=status.HTTP_400_BAD_REQUEST)
        
        goal.current_amount = amount
        if goal.current_amount >= goal.target_amount:
            goal.is_achieved = True
        goal.save()
        
        serializer = self.get_serializer(goal)
        return Response(serializer.data)

class AccountStatementViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AccountStatement.objects.select_related('account', 'account__customer')
    serializer_class = AccountStatementSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['account']
    ordering_fields = ['statement_date']
    ordering = ['-statement_date']

class AccountAlertViewSet(viewsets.ModelViewSet):
    queryset = AccountAlert.objects.select_related('account', 'account__customer')
    serializer_class = AccountAlertSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['account', 'alert_type', 'is_read']
    ordering_fields = ['created_at']
    ordering = ['-created_at']
    
    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        alert = self.get_object()
        alert.is_read = True
        alert.save()
        serializer = self.get_serializer(alert)
        return Response(serializer.data)
