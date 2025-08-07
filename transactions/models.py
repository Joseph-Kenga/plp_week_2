from django.db import models
from django.contrib.auth.models import User
from customers.models import Customer
from accounts.models import Account
from loans.models import Loan, LoanRepayment
from decimal import Decimal

class TransactionType(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True)
    is_debit = models.BooleanField(default=True)  # True for debit, False for credit
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name} ({self.code})"

class Transaction(models.Model):
    TRANSACTION_STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
        ('CANCELLED', 'Cancelled'),
        ('REVERSED', 'Reversed'),
    ]
    
    TRANSACTION_MODES = [
        ('CASH', 'Cash'),
        ('CHEQUE', 'Cheque'),
        ('BANK_TRANSFER', 'Bank Transfer'),
        ('ONLINE', 'Online'),
        ('CARD', 'Card'),
        ('UPI', 'UPI'),
        ('WALLET', 'Wallet'),
    ]
    
    transaction_id = models.CharField(max_length=30, unique=True)
    transaction_type = models.ForeignKey(TransactionType, on_delete=models.CASCADE)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='transactions')
    account = models.ForeignKey(Account, on_delete=models.SET_NULL, null=True, blank=True)
    loan = models.ForeignKey(Loan, on_delete=models.SET_NULL, null=True, blank=True)
    loan_repayment = models.ForeignKey(LoanRepayment, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Transaction details
    amount = models.DecimalField(max_digits=15, decimal_places=2)
    transaction_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    net_amount = models.DecimalField(max_digits=15, decimal_places=2)
    
    # Payment details
    payment_mode = models.CharField(max_length=15, choices=TRANSACTION_MODES, default='CASH')
    reference_number = models.CharField(max_length=100, blank=True)
    cheque_number = models.CharField(max_length=50, blank=True)
    cheque_date = models.DateField(null=True, blank=True)
    bank_name = models.CharField(max_length=200, blank=True)
    
    # Status and metadata
    status = models.CharField(max_length=10, choices=TRANSACTION_STATUS_CHOICES, default='PENDING')
    description = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    
    # Balance tracking
    opening_balance = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    closing_balance = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    
    # Metadata
    processed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    transaction_date = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.transaction_id} - {self.customer.full_name} - {self.amount}"
    
    def save(self, *args, **kwargs):
        if not self.transaction_id:
            # Auto-generate transaction ID
            from datetime import datetime
            today = datetime.now().strftime('%Y%m%d')
            last_transaction = Transaction.objects.filter(transaction_id__startswith=f'TXN{today}').order_by('id').last()
            if last_transaction:
                sequence = int(last_transaction.transaction_id[-4:]) + 1
            else:
                sequence = 1
            self.transaction_id = f"TXN{today}{sequence:04d}"
        
        # Calculate net amount
        if self.transaction_type.is_debit:
            self.net_amount = self.amount + self.transaction_fee
        else:
            self.net_amount = self.amount - self.transaction_fee
        
        super().save(*args, **kwargs)
    
    class Meta:
        ordering = ['-transaction_date']

class CashTransaction(models.Model):
    """For tracking cash deposits and withdrawals"""
    transaction = models.OneToOneField(Transaction, on_delete=models.CASCADE)
    denomination_2000 = models.IntegerField(default=0)
    denomination_500 = models.IntegerField(default=0)
    denomination_200 = models.IntegerField(default=0)
    denomination_100 = models.IntegerField(default=0)
    denomination_50 = models.IntegerField(default=0)
    denomination_20 = models.IntegerField(default=0)
    denomination_10 = models.IntegerField(default=0)
    denomination_5 = models.IntegerField(default=0)
    denomination_2 = models.IntegerField(default=0)
    denomination_1 = models.IntegerField(default=0)
    
    @property
    def total_cash(self):
        return (
            self.denomination_2000 * 2000 +
            self.denomination_500 * 500 +
            self.denomination_200 * 200 +
            self.denomination_100 * 100 +
            self.denomination_50 * 50 +
            self.denomination_20 * 20 +
            self.denomination_10 * 10 +
            self.denomination_5 * 5 +
            self.denomination_2 * 2 +
            self.denomination_1 * 1
        )

class TransactionReceipt(models.Model):
    transaction = models.OneToOneField(Transaction, on_delete=models.CASCADE)
    receipt_number = models.CharField(max_length=50, unique=True)
    generated_at = models.DateTimeField(auto_now_add=True)
    is_printed = models.BooleanField(default=False)
    printed_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"Receipt {self.receipt_number} - {self.transaction.transaction_id}"
    
    def save(self, *args, **kwargs):
        if not self.receipt_number:
            # Auto-generate receipt number
            from datetime import datetime
            today = datetime.now().strftime('%Y%m%d')
            last_receipt = TransactionReceipt.objects.filter(receipt_number__startswith=f'RCP{today}').order_by('id').last()
            if last_receipt:
                sequence = int(last_receipt.receipt_number[-4:]) + 1
            else:
                sequence = 1
            self.receipt_number = f"RCP{today}{sequence:04d}"
        
        super().save(*args, **kwargs)

class DailyClosing(models.Model):
    closing_date = models.DateField(unique=True)
    opening_cash_balance = models.DecimalField(max_digits=15, decimal_places=2)
    closing_cash_balance = models.DecimalField(max_digits=15, decimal_places=2)
    total_cash_received = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    total_cash_paid = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    total_loan_disbursed = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    total_loan_collected = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    total_savings_deposited = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    total_savings_withdrawn = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    transaction_count = models.IntegerField(default=0)
    
    # Variance tracking
    expected_balance = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    actual_balance = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    variance = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Status
    is_closed = models.BooleanField(default=False)
    closed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Daily Closing - {self.closing_date}"
    
    def calculate_variance(self):
        self.variance = self.actual_balance - self.expected_balance
        return self.variance
    
    class Meta:
        ordering = ['-closing_date']

class TransactionAlert(models.Model):
    ALERT_TYPES = [
        ('HIGH_CASH_TRANSACTION', 'High Cash Transaction'),
        ('SUSPICIOUS_ACTIVITY', 'Suspicious Activity'),
        ('DAILY_LIMIT_EXCEEDED', 'Daily Limit Exceeded'),
        ('FAILED_TRANSACTION', 'Failed Transaction'),
        ('CASH_SHORTAGE', 'Cash Shortage'),
    ]
    
    transaction = models.ForeignKey(Transaction, on_delete=models.CASCADE, related_name='alerts')
    alert_type = models.CharField(max_length=25, choices=ALERT_TYPES)
    message = models.TextField()
    severity = models.CharField(max_length=10, choices=[('LOW', 'Low'), ('MEDIUM', 'Medium'), ('HIGH', 'High')], default='MEDIUM')
    is_resolved = models.BooleanField(default=False)
    resolved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.alert_type} - {self.transaction.transaction_id}"
    
    class Meta:
        ordering = ['-created_at']
