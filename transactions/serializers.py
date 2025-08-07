from rest_framework import serializers
from .models import TransactionType, Transaction, CashTransaction, TransactionReceipt, DailyClosing, TransactionAlert

class TransactionTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = TransactionType
        fields = '__all__'

class CashTransactionSerializer(serializers.ModelSerializer):
    total_cash = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = CashTransaction
        fields = '__all__'

class TransactionReceiptSerializer(serializers.ModelSerializer):
    class Meta:
        model = TransactionReceipt
        fields = '__all__'
        extra_kwargs = {
            'receipt_number': {'read_only': True},
        }

class TransactionAlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = TransactionAlert
        fields = '__all__'

class TransactionSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.full_name', read_only=True)
    customer_id = serializers.CharField(source='customer.customer_id', read_only=True)
    transaction_type_name = serializers.CharField(source='transaction_type.name', read_only=True)
    processed_by_name = serializers.CharField(source='processed_by.get_full_name', read_only=True)
    cash_details = CashTransactionSerializer(source='cashtransaction', read_only=True)
    receipt = TransactionReceiptSerializer(source='transactionreceipt', read_only=True)
    alerts = TransactionAlertSerializer(many=True, read_only=True)
    
    class Meta:
        model = Transaction
        fields = '__all__'
        extra_kwargs = {
            'transaction_id': {'read_only': True},
            'net_amount': {'read_only': True},
            'created_at': {'read_only': True},
            'updated_at': {'read_only': True},
        }

class TransactionListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for listing transactions"""
    customer_name = serializers.CharField(source='customer.full_name', read_only=True)
    customer_id = serializers.CharField(source='customer.customer_id', read_only=True)
    transaction_type_name = serializers.CharField(source='transaction_type.name', read_only=True)
    
    class Meta:
        model = Transaction
        fields = ['id', 'transaction_id', 'customer_name', 'customer_id', 'transaction_type_name',
                 'amount', 'payment_mode', 'status', 'transaction_date']

class DailyClosingSerializer(serializers.ModelSerializer):
    closed_by_name = serializers.CharField(source='closed_by.get_full_name', read_only=True)
    
    class Meta:
        model = DailyClosing
        fields = '__all__'