from rest_framework import serializers
from .models import AccountType, Account, SavingsGoal, AccountStatement, AccountAlert

class AccountTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = AccountType
        fields = '__all__'

class SavingsGoalSerializer(serializers.ModelSerializer):
    progress_percentage = serializers.FloatField(read_only=True)
    
    class Meta:
        model = SavingsGoal
        fields = '__all__'

class AccountStatementSerializer(serializers.ModelSerializer):
    class Meta:
        model = AccountStatement
        fields = '__all__'

class AccountAlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = AccountAlert
        fields = '__all__'

class AccountSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.full_name', read_only=True)
    customer_id = serializers.CharField(source='customer.customer_id', read_only=True)
    account_type_name = serializers.CharField(source='account_type.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    savings_goals = SavingsGoalSerializer(many=True, read_only=True)
    alerts = AccountAlertSerializer(many=True, read_only=True)
    
    class Meta:
        model = Account
        fields = '__all__'
        extra_kwargs = {
            'account_number': {'read_only': True},
            'created_at': {'read_only': True},
            'updated_at': {'read_only': True},
        }

class AccountListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for listing accounts"""
    customer_name = serializers.CharField(source='customer.full_name', read_only=True)
    customer_id = serializers.CharField(source='customer.customer_id', read_only=True)
    account_type_name = serializers.CharField(source='account_type.name', read_only=True)
    
    class Meta:
        model = Account
        fields = ['id', 'account_number', 'customer_name', 'customer_id', 'account_type_name', 
                 'balance', 'available_balance', 'status', 'opened_date']

class AccountCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Account
        exclude = ['account_number', 'created_at', 'updated_at']