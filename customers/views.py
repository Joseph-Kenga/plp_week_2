from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from .models import Customer, CustomerCategory, CustomerReference, CustomerNote
from .serializers import (
    CustomerSerializer, CustomerCreateSerializer, CustomerListSerializer,
    CustomerCategorySerializer, CustomerReferenceSerializer, CustomerNoteSerializer
)

class CustomerCategoryViewSet(viewsets.ModelViewSet):
    queryset = CustomerCategory.objects.all()
    serializer_class = CustomerCategorySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']
    ordering = ['name']

class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.select_related('category', 'created_by').prefetch_related('references', 'notes')
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['gender', 'marital_status', 'employment_status', 'category', 'is_active', 'city', 'state']
    search_fields = ['customer_id', 'first_name', 'last_name', 'primary_phone', 'email', 'id_proof_number']
    ordering_fields = ['created_at', 'first_name', 'last_name', 'customer_id']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return CustomerListSerializer
        elif self.action == 'create':
            return CustomerCreateSerializer
        return CustomerSerializer
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
    
    @action(detail=True, methods=['post'])
    def add_reference(self, request, pk=None):
        customer = self.get_object()
        serializer = CustomerReferenceSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(customer=customer)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def add_note(self, request, pk=None):
        customer = self.get_object()
        serializer = CustomerNoteSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(customer=customer, created_by=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'])
    def accounts(self, request, pk=None):
        from accounts.serializers import AccountListSerializer
        customer = self.get_object()
        accounts = customer.accounts.all()
        serializer = AccountListSerializer(accounts, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def loans(self, request, pk=None):
        from loans.serializers import LoanListSerializer
        customer = self.get_object()
        loans = customer.loans.all()
        serializer = LoanListSerializer(loans, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def transactions(self, request, pk=None):
        from transactions.serializers import TransactionListSerializer
        customer = self.get_object()
        transactions = customer.transactions.all()[:20]  # Latest 20 transactions
        serializer = TransactionListSerializer(transactions, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def search(self, request):
        query = request.query_params.get('q', '')
        if not query:
            return Response({'error': 'Query parameter "q" is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        customers = self.queryset.filter(
            Q(customer_id__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(primary_phone__icontains=query) |
            Q(email__icontains=query) |
            Q(id_proof_number__icontains=query)
        )[:10]  # Limit to 10 results for quick search
        
        serializer = CustomerListSerializer(customers, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        total_customers = self.queryset.count()
        active_customers = self.queryset.filter(is_active=True).count()
        
        # Gender distribution
        gender_stats = {}
        for choice in Customer.GENDER_CHOICES:
            count = self.queryset.filter(gender=choice[0]).count()
            gender_stats[choice[1]] = count
        
        # Employment status distribution
        employment_stats = {}
        for choice in Customer.EMPLOYMENT_STATUS_CHOICES:
            count = self.queryset.filter(employment_status=choice[0]).count()
            employment_stats[choice[1]] = count
        
        return Response({
            'total_customers': total_customers,
            'active_customers': active_customers,
            'inactive_customers': total_customers - active_customers,
            'gender_distribution': gender_stats,
            'employment_distribution': employment_stats
        })

class CustomerReferenceViewSet(viewsets.ModelViewSet):
    queryset = CustomerReference.objects.select_related('customer')
    serializer_class = CustomerReferenceSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['customer']
    search_fields = ['name', 'relationship', 'phone']

class CustomerNoteViewSet(viewsets.ModelViewSet):
    queryset = CustomerNote.objects.select_related('customer', 'created_by')
    serializer_class = CustomerNoteSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['customer']
    ordering_fields = ['created_at']
    ordering = ['-created_at']
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
