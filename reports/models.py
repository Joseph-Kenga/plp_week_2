from django.db import models
from django.contrib.auth.models import User
from customers.models import Customer
from accounts.models import Account
from loans.models import Loan
from transactions.models import Transaction

class ReportTemplate(models.Model):
    REPORT_TYPES = [
        ('CUSTOMER', 'Customer Report'),
        ('LOAN', 'Loan Report'),
        ('TRANSACTION', 'Transaction Report'),
        ('ACCOUNT', 'Account Report'),
        ('FINANCIAL', 'Financial Report'),
        ('COLLECTION', 'Collection Report'),
        ('PORTFOLIO', 'Portfolio Report'),
    ]
    
    name = models.CharField(max_length=200)
    report_type = models.CharField(max_length=15, choices=REPORT_TYPES)
    description = models.TextField(blank=True)
    query_template = models.TextField()  # SQL query template
    parameters = models.JSONField(default=dict)  # Report parameters
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.name

class GeneratedReport(models.Model):
    STATUS_CHOICES = [
        ('GENERATING', 'Generating'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
    ]
    
    FORMAT_CHOICES = [
        ('PDF', 'PDF'),
        ('EXCEL', 'Excel'),
        ('CSV', 'CSV'),
        ('HTML', 'HTML'),
    ]
    
    report_template = models.ForeignKey(ReportTemplate, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    parameters_used = models.JSONField(default=dict)
    format = models.CharField(max_length=10, choices=FORMAT_CHOICES, default='PDF')
    file_path = models.CharField(max_length=500, blank=True)
    file_size = models.BigIntegerField(default=0)
    
    # Generation details
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='GENERATING')
    error_message = models.TextField(blank=True)
    generation_time = models.DurationField(null=True, blank=True)
    
    # Metadata
    generated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    generated_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    download_count = models.IntegerField(default=0)
    last_downloaded = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.name} - {self.generated_at.strftime('%Y-%m-%d')}"
    
    class Meta:
        ordering = ['-generated_at']

class DashboardWidget(models.Model):
    WIDGET_TYPES = [
        ('CARD', 'Card'),
        ('CHART', 'Chart'),
        ('TABLE', 'Table'),
        ('GAUGE', 'Gauge'),
        ('LIST', 'List'),
    ]
    
    CHART_TYPES = [
        ('LINE', 'Line Chart'),
        ('BAR', 'Bar Chart'),
        ('PIE', 'Pie Chart'),
        ('DOUGHNUT', 'Doughnut Chart'),
        ('AREA', 'Area Chart'),
    ]
    
    name = models.CharField(max_length=200)
    title = models.CharField(max_length=200)
    widget_type = models.CharField(max_length=10, choices=WIDGET_TYPES)
    chart_type = models.CharField(max_length=10, choices=CHART_TYPES, blank=True)
    query = models.TextField()
    configuration = models.JSONField(default=dict)
    position_x = models.IntegerField(default=0)
    position_y = models.IntegerField(default=0)
    width = models.IntegerField(default=4)
    height = models.IntegerField(default=3)
    is_active = models.BooleanField(default=True)
    refresh_interval = models.IntegerField(default=300)  # seconds
    
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.title
    
    class Meta:
        ordering = ['position_y', 'position_x']

class PerformanceMetrics(models.Model):
    metric_date = models.DateField()
    
    # Customer metrics
    total_customers = models.IntegerField(default=0)
    new_customers = models.IntegerField(default=0)
    active_customers = models.IntegerField(default=0)
    
    # Loan metrics
    total_loans = models.IntegerField(default=0)
    active_loans = models.IntegerField(default=0)
    new_loans = models.IntegerField(default=0)
    closed_loans = models.IntegerField(default=0)
    defaulted_loans = models.IntegerField(default=0)
    
    # Financial metrics
    total_loan_portfolio = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    total_savings = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    loan_disbursements = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    loan_collections = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    interest_income = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    fee_income = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    
    # Portfolio quality
    portfolio_at_risk_30 = models.DecimalField(max_digits=5, decimal_places=2, default=0)  # Percentage
    portfolio_at_risk_90 = models.DecimalField(max_digits=5, decimal_places=2, default=0)  # Percentage
    
    # Operational metrics
    cost_per_borrower = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    operational_self_sufficiency = models.DecimalField(max_digits=5, decimal_places=2, default=0)  # Percentage
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Metrics for {self.metric_date}"
    
    class Meta:
        unique_together = ['metric_date']
        ordering = ['-metric_date']

class CollectionReport(models.Model):
    report_date = models.DateField()
    branch = models.CharField(max_length=100, blank=True)
    collector = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Collection summary
    total_due = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    total_collected = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    collection_efficiency = models.DecimalField(max_digits=5, decimal_places=2, default=0)  # Percentage
    
    # Breakdown
    on_time_collections = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    overdue_collections = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    advance_collections = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    
    # Customer counts
    customers_visited = models.IntegerField(default=0)
    customers_paid = models.IntegerField(default=0)
    customers_defaulted = models.IntegerField(default=0)
    
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Collection Report - {self.report_date}"
    
    class Meta:
        unique_together = ['report_date', 'collector']
        ordering = ['-report_date']

class AuditLog(models.Model):
    ACTION_TYPES = [
        ('CREATE', 'Create'),
        ('UPDATE', 'Update'),
        ('DELETE', 'Delete'),
        ('LOGIN', 'Login'),
        ('LOGOUT', 'Logout'),
        ('APPROVE', 'Approve'),
        ('REJECT', 'Reject'),
        ('DISBURSE', 'Disburse'),
        ('PAYMENT', 'Payment'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=10, choices=ACTION_TYPES)
    model_name = models.CharField(max_length=100)
    object_id = models.CharField(max_length=100)
    object_repr = models.CharField(max_length=200)
    changes = models.JSONField(default=dict)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user} - {self.action} - {self.model_name} - {self.timestamp}"
    
    class Meta:
        ordering = ['-timestamp']

class SystemAlert(models.Model):
    ALERT_TYPES = [
        ('LOAN_OVERDUE', 'Loan Overdue'),
        ('HIGH_RISK_CUSTOMER', 'High Risk Customer'),
        ('SYSTEM_ERROR', 'System Error'),
        ('BACKUP_FAILURE', 'Backup Failure'),
        ('UNUSUAL_ACTIVITY', 'Unusual Activity'),
        ('COMPLIANCE_ISSUE', 'Compliance Issue'),
    ]
    
    PRIORITY_LEVELS = [
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
        ('CRITICAL', 'Critical'),
    ]
    
    alert_type = models.CharField(max_length=20, choices=ALERT_TYPES)
    priority = models.CharField(max_length=10, choices=PRIORITY_LEVELS, default='MEDIUM')
    title = models.CharField(max_length=200)
    message = models.TextField()
    related_object_type = models.CharField(max_length=100, blank=True)
    related_object_id = models.CharField(max_length=100, blank=True)
    
    is_resolved = models.BooleanField(default=False)
    resolved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='resolved_alerts')
    resolved_at = models.DateTimeField(null=True, blank=True)
    resolution_notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.alert_type} - {self.title}"
    
    class Meta:
        ordering = ['-created_at']
