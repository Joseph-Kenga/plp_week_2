from rest_framework import serializers
from .models import LoanProduct, LoanApplication, Loan, LoanRepayment, LoanCollateral, LoanGuarantor

class LoanProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = LoanProduct
        fields = '__all__'

class LoanCollateralSerializer(serializers.ModelSerializer):
    class Meta:
        model = LoanCollateral
        fields = '__all__'

class LoanGuarantorSerializer(serializers.ModelSerializer):
    guarantor_name = serializers.CharField(source='guarantor.full_name', read_only=True)
    guarantor_id = serializers.CharField(source='guarantor.customer_id', read_only=True)
    
    class Meta:
        model = LoanGuarantor
        fields = '__all__'

class LoanRepaymentSerializer(serializers.ModelSerializer):
    days_overdue = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = LoanRepayment
        fields = '__all__'

class LoanApplicationSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.full_name', read_only=True)
    customer_id = serializers.CharField(source='customer.customer_id', read_only=True)
    loan_product_name = serializers.CharField(source='loan_product.name', read_only=True)
    reviewed_by_name = serializers.CharField(source='reviewed_by.get_full_name', read_only=True)
    applied_by_name = serializers.CharField(source='applied_by.get_full_name', read_only=True)
    
    class Meta:
        model = LoanApplication
        fields = '__all__'
        extra_kwargs = {
            'application_number': {'read_only': True},
            'applied_at': {'read_only': True},
            'updated_at': {'read_only': True},
        }

class LoanApplicationListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for listing loan applications"""
    customer_name = serializers.CharField(source='customer.full_name', read_only=True)
    customer_id = serializers.CharField(source='customer.customer_id', read_only=True)
    loan_product_name = serializers.CharField(source='loan_product.name', read_only=True)
    
    class Meta:
        model = LoanApplication
        fields = ['id', 'application_number', 'customer_name', 'customer_id', 'loan_product_name',
                 'requested_amount', 'approved_amount', 'tenure_months', 'status', 'applied_at']

class LoanSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.full_name', read_only=True)
    customer_id = serializers.CharField(source='customer.customer_id', read_only=True)
    loan_product_name = serializers.CharField(source='loan_product.name', read_only=True)
    application_number = serializers.CharField(source='application.application_number', read_only=True)
    disbursed_by_name = serializers.CharField(source='disbursed_by.get_full_name', read_only=True)
    repayments = LoanRepaymentSerializer(many=True, read_only=True)
    collaterals = LoanCollateralSerializer(many=True, read_only=True)
    guarantors = LoanGuarantorSerializer(many=True, read_only=True)
    
    class Meta:
        model = Loan
        fields = '__all__'
        extra_kwargs = {
            'loan_number': {'read_only': True},
            'created_at': {'read_only': True},
            'updated_at': {'read_only': True},
        }

class LoanListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for listing loans"""
    customer_name = serializers.CharField(source='customer.full_name', read_only=True)
    customer_id = serializers.CharField(source='customer.customer_id', read_only=True)
    loan_product_name = serializers.CharField(source='loan_product.name', read_only=True)
    
    class Meta:
        model = Loan
        fields = ['id', 'loan_number', 'customer_name', 'customer_id', 'loan_product_name',
                 'principal_amount', 'outstanding_principal', 'monthly_emi', 'status', 
                 'disbursement_date', 'maturity_date']

class LoanCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Loan
        exclude = ['loan_number', 'created_at', 'updated_at']