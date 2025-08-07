from django.db import models
from django.contrib.auth.models import User
from customers.models import Customer
from decimal import Decimal

class AccountType(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    minimum_balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    interest_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)  # Annual interest rate
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name

class Account(models.Model):
    ACCOUNT_STATUS_CHOICES = [
        ('ACTIVE', 'Active'),
        ('INACTIVE', 'Inactive'),
        ('CLOSED', 'Closed'),
        ('FROZEN', 'Frozen'),
    ]
    
    account_number = models.CharField(max_length=20, unique=True)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='accounts')
    account_type = models.ForeignKey(AccountType, on_delete=models.CASCADE)
    balance = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    available_balance = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    status = models.CharField(max_length=10, choices=ACCOUNT_STATUS_CHOICES, default='ACTIVE')
    
    # Interest calculation
    last_interest_calculated = models.DateField(null=True, blank=True)
    total_interest_earned = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    
    # Metadata
    opened_date = models.DateField(auto_now_add=True)
    closed_date = models.DateField(null=True, blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.account_number} - {self.customer.full_name}"
    
    def save(self, *args, **kwargs):
        if not self.account_number:
            # Auto-generate account number
            last_account = Account.objects.order_by('id').last()
            if last_account:
                account_number = int(last_account.account_number.split('ACC')[1]) + 1
            else:
                account_number = 1
            self.account_number = f"ACC{account_number:010d}"
        
        super().save(*args, **kwargs)
    
    def calculate_interest(self):
        """Calculate interest for the account"""
        if self.account_type.interest_rate > 0 and self.balance > 0:
            from datetime import date
            today = date.today()
            
            if self.last_interest_calculated:
                days = (today - self.last_interest_calculated).days
            else:
                days = (today - self.opened_date).days
            
            if days > 0:
                daily_rate = self.account_type.interest_rate / 365 / 100
                interest = self.balance * Decimal(str(daily_rate)) * days
                return interest
        return Decimal('0.00')

class SavingsGoal(models.Model):
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='savings_goals')
    goal_name = models.CharField(max_length=200)
    target_amount = models.DecimalField(max_digits=15, decimal_places=2)
    current_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    target_date = models.DateField()
    is_achieved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.goal_name} - {self.account.customer.full_name}"
    
    @property
    def progress_percentage(self):
        if self.target_amount > 0:
            return (self.current_amount / self.target_amount) * 100
        return 0

class AccountStatement(models.Model):
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='statements')
    statement_date = models.DateField()
    opening_balance = models.DecimalField(max_digits=15, decimal_places=2)
    closing_balance = models.DecimalField(max_digits=15, decimal_places=2)
    total_credits = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    total_debits = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    interest_credited = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    generated_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Statement for {self.account.account_number} - {self.statement_date}"
    
    class Meta:
        unique_together = ['account', 'statement_date']
        ordering = ['-statement_date']

class AccountAlert(models.Model):
    ALERT_TYPES = [
        ('LOW_BALANCE', 'Low Balance'),
        ('HIGH_TRANSACTION', 'High Transaction'),
        ('DORMANT_ACCOUNT', 'Dormant Account'),
        ('INTEREST_CREDITED', 'Interest Credited'),
        ('GOAL_ACHIEVED', 'Savings Goal Achieved'),
    ]
    
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='alerts')
    alert_type = models.CharField(max_length=20, choices=ALERT_TYPES)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.alert_type} - {self.account.account_number}"
    
    class Meta:
        ordering = ['-created_at']
