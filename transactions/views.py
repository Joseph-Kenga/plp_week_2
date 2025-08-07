from django.shortcuts import render
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Sum
from datetime import date
from .models import TransactionType, Transaction, CashTransaction, TransactionReceipt, DailyClosing, TransactionAlert
from .serializers import (
    TransactionTypeSerializer, TransactionSerializer, TransactionListSerializer,
    CashTransactionSerializer, TransactionReceiptSerializer, DailyClosingSerializer, TransactionAlertSerializer
)

# Create your views here.

class TransactionTypeViewSet(viewsets.ModelViewSet):
    queryset = TransactionType.objects.all()
    serializer_class = TransactionTypeSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'code', 'description']
    ordering_fields = ['name', 'created_at']
    ordering = ['name']

class TransactionViewSet(viewsets.ModelViewSet):
    queryset = Transaction.objects.select_related('customer', 'transaction_type', 'processed_by', 'account', 'loan')
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['transaction_type', 'status', 'payment_mode', 'customer', 'account', 'loan']
    search_fields = ['transaction_id', 'customer__customer_id', 'customer__first_name', 'customer__last_name', 'reference_number']
    ordering_fields = ['transaction_date', 'amount']
    ordering = ['-transaction_date']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return TransactionListSerializer
        return TransactionSerializer
    
    def perform_create(self, serializer):
        serializer.save(processed_by=self.request.user)
    
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        transaction = self.get_object()
        if transaction.status != 'PENDING':
            return Response({'error': 'Transaction must be pending to complete'}, status=status.HTTP_400_BAD_REQUEST)
        
        transaction.status = 'COMPLETED'
        transaction.save()
        
        # Update account balance if applicable
        if transaction.account:
            if transaction.transaction_type.is_debit:
                transaction.account.balance -= transaction.net_amount
                transaction.account.available_balance -= transaction.net_amount
            else:
                transaction.account.balance += transaction.net_amount
                transaction.account.available_balance += transaction.net_amount
            transaction.account.save()
        
        serializer = self.get_serializer(transaction)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def reverse(self, request, pk=None):
        transaction = self.get_object()
        if transaction.status != 'COMPLETED':
            return Response({'error': 'Only completed transactions can be reversed'}, status=status.HTTP_400_BAD_REQUEST)
        
        transaction.status = 'REVERSED'
        transaction.save()
        
        # Reverse account balance changes if applicable
        if transaction.account:
            if transaction.transaction_type.is_debit:
                transaction.account.balance += transaction.net_amount
                transaction.account.available_balance += transaction.net_amount
            else:
                transaction.account.balance -= transaction.net_amount
                transaction.account.available_balance -= transaction.net_amount
            transaction.account.save()
        
        serializer = self.get_serializer(transaction)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def daily_summary(self, request):
        today = date.today()
        transactions_today = self.queryset.filter(transaction_date__date=today)
        
        total_amount = transactions_today.aggregate(Sum('amount'))['amount__sum'] or 0
        completed_count = transactions_today.filter(status='COMPLETED').count()
        pending_count = transactions_today.filter(status='PENDING').count()
        failed_count = transactions_today.filter(status='FAILED').count()
        
        return Response({
            'date': today,
            'total_transactions': transactions_today.count(),
            'total_amount': total_amount,
            'completed_count': completed_count,
            'pending_count': pending_count,
            'failed_count': failed_count
        })

class CashTransactionViewSet(viewsets.ModelViewSet):
    queryset = CashTransaction.objects.select_related('transaction')
    serializer_class = CashTransactionSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['transaction']

class TransactionReceiptViewSet(viewsets.ModelViewSet):
    queryset = TransactionReceipt.objects.select_related('transaction')
    serializer_class = TransactionReceiptSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['transaction', 'is_printed']
    ordering_fields = ['generated_at']
    ordering = ['-generated_at']
    
    @action(detail=True, methods=['post'])
    def mark_printed(self, request, pk=None):
        receipt = self.get_object()
        receipt.is_printed = True
        receipt.printed_at = date.today()
        receipt.save()
        serializer = self.get_serializer(receipt)
        return Response(serializer.data)

class DailyClosingViewSet(viewsets.ModelViewSet):
    queryset = DailyClosing.objects.all()
    serializer_class = DailyClosingSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['closing_date']
    ordering = ['-closing_date']
    
    @action(detail=True, methods=['post'])
    def close_day(self, request, pk=None):
        closing = self.get_object()
        if closing.is_closed:
            return Response({'error': 'Day is already closed'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Calculate actual balance from request
        actual_balance = request.data.get('actual_balance', 0)
        closing.actual_balance = actual_balance
        closing.calculate_variance()
        closing.is_closed = True
        closing.closed_by = request.user
        closing.closed_at = date.today()
        closing.save()
        
        serializer = self.get_serializer(closing)
        return Response(serializer.data)

class TransactionAlertViewSet(viewsets.ModelViewSet):
    queryset = TransactionAlert.objects.select_related('transaction')
    serializer_class = TransactionAlertSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['transaction', 'alert_type', 'severity', 'is_resolved']
    ordering_fields = ['created_at']
    ordering = ['-created_at']
    
    @action(detail=True, methods=['post'])
    def resolve(self, request, pk=None):
        alert = self.get_object()
        alert.is_resolved = True
        alert.resolved_by = request.user
        alert.resolved_at = date.today()
        alert.resolution_notes = request.data.get('resolution_notes', '')
        alert.save()
        serializer = self.get_serializer(alert)
        return Response(serializer.data)
