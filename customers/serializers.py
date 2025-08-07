from rest_framework import serializers
from .models import Customer, CustomerCategory, CustomerReference, CustomerNote

class CustomerCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomerCategory
        fields = '__all__'

class CustomerReferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomerReference
        fields = '__all__'

class CustomerNoteSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    
    class Meta:
        model = CustomerNote
        fields = '__all__'

class CustomerSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)
    age = serializers.IntegerField(read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    references = CustomerReferenceSerializer(many=True, read_only=True)
    notes = CustomerNoteSerializer(many=True, read_only=True)
    
    class Meta:
        model = Customer
        fields = '__all__'
        extra_kwargs = {
            'customer_id': {'read_only': True},
            'created_at': {'read_only': True},
            'updated_at': {'read_only': True},
        }

class CustomerCreateSerializer(serializers.ModelSerializer):
    references = CustomerReferenceSerializer(many=True, required=False)
    
    class Meta:
        model = Customer
        exclude = ['customer_id', 'created_at', 'updated_at']
    
    def create(self, validated_data):
        references_data = validated_data.pop('references', [])
        customer = Customer.objects.create(**validated_data)
        
        for reference_data in references_data:
            CustomerReference.objects.create(customer=customer, **reference_data)
        
        return customer

class CustomerListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for listing customers"""
    full_name = serializers.CharField(read_only=True)
    age = serializers.IntegerField(read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    
    class Meta:
        model = Customer
        fields = ['id', 'customer_id', 'full_name', 'age', 'primary_phone', 'email', 
                 'city', 'category_name', 'is_active', 'created_at']