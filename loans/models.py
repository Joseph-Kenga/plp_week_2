from django.db import models
from django.contrib.auth.models import User
from customers.models import Customer
from accounts.models import Account
from decimal import Decimal
from datetime import date, timedelta

class LoanProduct(models.Model):
    INTEREST_TYPE_CHOICES = [
        ('FLAT', 'Flat Rate'),
        ('REDUCING', 'Reducing Balance'),
        ('COMPOUND', 'Compound Interest'),
    ]
    
    REPAYMENT_FREQUENCY_CHOICES = [
        ('DAILY', 'Daily'),
        ('WEEKLY', 'Weekly'),
        ('MONTHLY', 'Monthly'),
        ('QUARTERLY', 'Quarterly'),
    ]
    
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    minimum_amount = models.DecimalField(max_digits=12, decimal_places=2)
    maximum_amount = models.DecimalField(max_digits=12, decimal_places=2)
    interest_rate = models.DecimalField(max_digits=5, decimal_places=2)  # Annual rate
    interest_type = models.CharField(max_length=10, choices=INTEREST_TYPE_CHOICES, default='REDUCING')
    minimum_tenure_months = models.IntegerField()
    maximum_tenure_months = models.IntegerField()
    processing_fee_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    penalty_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    repayment_frequency = models.CharField(max_length=10, choices=REPAYMENT_FREQUENCY_CHOICES, default='MONTHLY')
    requires_collateral = models.BooleanField(default=False)
    requires_guarantor = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name

class LoanApplication(models.Model):
    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('SUBMITTED', 'Submitted'),
        ('UNDER_REVIEW', 'Under Review'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
        ('DISBURSED', 'Disbursed'),
        ('CANCELLED', 'Cancelled'),
    ]
    
    application_number = models.CharField(max_length=20, unique=True)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='loan_applications')
    loan_product = models.ForeignKey(LoanProduct, on_delete=models.CASCADE)
    requested_amount = models.DecimalField(max_digits=12, decimal_places=2)
    approved_amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    tenure_months = models.IntegerField()
    purpose = models.TextField()
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='DRAFT')
    
    # Review information
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_applications')
    reviewed_at = models.DateTimeField(null=True, blank=True)
    review_notes = models.TextField(blank=True)
    
    # Application metadata
    applied_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='loan_applications')
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.application_number} - {self.customer.full_name}"
    
    def save(self, *args, **kwargs):
        if not self.application_number:
            # Auto-generate application number
            last_application = LoanApplication.objects.order_by('id').last()
            if last_application:
                app_number = int(last_application.application_number.split('LA')[1]) + 1
            else:
                app_number = 1
            self.application_number = f"LA{app_number:08d}"
        
        super().save(*args, **kwargs)

class Loan(models.Model):
    STATUS_CHOICES = [
        ('ACTIVE', 'Active'),
        ('CLOSED', 'Closed'),
        ('DEFAULTED', 'Defaulted'),
        ('WRITTEN_OFF', 'Written Off'),
    ]
    
    loan_number = models.CharField(max_length=20, unique=True)
    application = models.OneToOneField(LoanApplication, on_delete=models.CASCADE)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='loans')
    loan_product = models.ForeignKey(LoanProduct, on_delete=models.CASCADE)
    account = models.ForeignKey(Account, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Loan details
    principal_amount = models.DecimalField(max_digits=12, decimal_places=2)
    interest_rate = models.DecimalField(max_digits=5, decimal_places=2)
    tenure_months = models.IntegerField()
    processing_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Calculated amounts
    total_amount = models.DecimalField(max_digits=15, decimal_places=2)
    monthly_emi = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Status tracking
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='ACTIVE')
    outstanding_principal = models.DecimalField(max_digits=12, decimal_places=2)
    outstanding_interest = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    penalty_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Dates
    disbursement_date = models.DateField()
    first_emi_date = models.DateField()
    maturity_date = models.DateField()
    
    # Metadata
    disbursed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.loan_number} - {self.customer.full_name}"
    
    def save(self, *args, **kwargs):
        if not self.loan_number:
            # Auto-generate loan number
            last_loan = Loan.objects.order_by('id').last()
            if last_loan:
                loan_number = int(last_loan.loan_number.split('LN')[1]) + 1
            else:
                loan_number = 1
            self.loan_number = f"LN{loan_number:010d}"
        
        # Calculate maturity date if not set
        if not self.maturity_date and self.disbursement_date:
            self.maturity_date = self.disbursement_date + timedelta(days=self.tenure_months * 30)
        
        super().save(*args, **kwargs)
    
    def calculate_emi(self):
        """Calculate EMI using reducing balance method"""
        if self.loan_product.interest_type == 'FLAT':
            # Flat rate calculation
            total_interest = (self.principal_amount * self.interest_rate * self.tenure_months) / (100 * 12)
            self.total_amount = self.principal_amount + total_interest
            self.monthly_emi = self.total_amount / self.tenure_months
        else:
            # Reducing balance calculation
            monthly_rate = self.interest_rate / (12 * 100)
            if monthly_rate > 0:
                emi = self.principal_amount * monthly_rate * (1 + monthly_rate) ** self.tenure_months / ((1 + monthly_rate) ** self.tenure_months - 1)
                self.monthly_emi = emi
                self.total_amount = emi * self.tenure_months
            else:
                self.monthly_emi = self.principal_amount / self.tenure_months
                self.total_amount = self.principal_amount
        
        return self.monthly_emi

class LoanRepayment(models.Model):
    PAYMENT_STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('PAID', 'Paid'),
        ('PARTIAL', 'Partial'),
        ('OVERDUE', 'Overdue'),
        ('MISSED', 'Missed'),
    ]
    
    loan = models.ForeignKey(Loan, on_delete=models.CASCADE, related_name='repayments')
    installment_number = models.IntegerField()
    due_date = models.DateField()
    due_amount = models.DecimalField(max_digits=10, decimal_places=2)
    principal_component = models.DecimalField(max_digits=10, decimal_places=2)
    interest_component = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Payment details
    paid_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    paid_date = models.DateField(null=True, blank=True)
    penalty_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=10, choices=PAYMENT_STATUS_CHOICES, default='PENDING')
    
    # Outstanding amounts
    outstanding_principal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    outstanding_interest = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.loan.loan_number} - Installment {self.installment_number}"
    
    @property
    def days_overdue(self):
        if self.status in ['OVERDUE', 'MISSED'] and self.due_date:
            return (date.today() - self.due_date).days
        return 0
    
    class Meta:
        unique_together = ['loan', 'installment_number']
        ordering = ['installment_number']

class LoanCollateral(models.Model):
    COLLATERAL_TYPES = [
        ('PROPERTY', 'Property'),
        ('VEHICLE', 'Vehicle'),
        ('JEWELRY', 'Jewelry'),
        ('FIXED_DEPOSIT', 'Fixed Deposit'),
        ('SHARES', 'Shares'),
        ('OTHER', 'Other'),
    ]
    
    loan = models.ForeignKey(Loan, on_delete=models.CASCADE, related_name='collaterals')
    collateral_type = models.CharField(max_length=15, choices=COLLATERAL_TYPES)
    description = models.TextField()
    estimated_value = models.DecimalField(max_digits=12, decimal_places=2)
    document = models.FileField(upload_to='loan_collaterals/', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.collateral_type} - {self.loan.loan_number}"

class LoanGuarantor(models.Model):
    loan = models.ForeignKey(Loan, on_delete=models.CASCADE, related_name='guarantors')
    guarantor = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='guaranteed_loans')
    guarantee_amount = models.DecimalField(max_digits=12, decimal_places=2)
    relationship_with_borrower = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.guarantor.full_name} - Guarantor for {self.loan.loan_number}"
