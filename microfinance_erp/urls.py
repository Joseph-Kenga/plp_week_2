"""
URL configuration for microfinance_erp project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter
from rest_framework.documentation import include_docs_urls

# Import all viewsets
from customers.views import CustomerViewSet, CustomerCategoryViewSet, CustomerReferenceViewSet, CustomerNoteViewSet
from accounts.views import AccountViewSet, AccountTypeViewSet, SavingsGoalViewSet, AccountStatementViewSet, AccountAlertViewSet
from loans.views import (
    LoanProductViewSet, LoanApplicationViewSet, LoanViewSet, 
    LoanRepaymentViewSet, LoanCollateralViewSet, LoanGuarantorViewSet
)
from transactions.views import (
    TransactionTypeViewSet, TransactionViewSet, CashTransactionViewSet,
    TransactionReceiptViewSet, DailyClosingViewSet, TransactionAlertViewSet
)
from reports.views import (
    ReportTemplateViewSet, GeneratedReportViewSet, DashboardWidgetViewSet,
    PerformanceMetricsViewSet, CollectionReportViewSet, AuditLogViewSet, SystemAlertViewSet
)

# Create router and register viewsets
router = DefaultRouter()

# Customer management
router.register(r'customers', CustomerViewSet)
router.register(r'customer-categories', CustomerCategoryViewSet)
router.register(r'customer-references', CustomerReferenceViewSet)
router.register(r'customer-notes', CustomerNoteViewSet)

# Account management
router.register(r'accounts', AccountViewSet)
router.register(r'account-types', AccountTypeViewSet)
router.register(r'savings-goals', SavingsGoalViewSet)
router.register(r'account-statements', AccountStatementViewSet)
router.register(r'account-alerts', AccountAlertViewSet)

# Loan management
router.register(r'loan-products', LoanProductViewSet)
router.register(r'loan-applications', LoanApplicationViewSet)
router.register(r'loans', LoanViewSet)
router.register(r'loan-repayments', LoanRepaymentViewSet)
router.register(r'loan-collaterals', LoanCollateralViewSet)
router.register(r'loan-guarantors', LoanGuarantorViewSet)

# Transaction management
router.register(r'transaction-types', TransactionTypeViewSet)
router.register(r'transactions', TransactionViewSet)
router.register(r'cash-transactions', CashTransactionViewSet)
router.register(r'transaction-receipts', TransactionReceiptViewSet)
router.register(r'daily-closings', DailyClosingViewSet)
router.register(r'transaction-alerts', TransactionAlertViewSet)

# Reports and analytics
router.register(r'report-templates', ReportTemplateViewSet)
router.register(r'generated-reports', GeneratedReportViewSet)
router.register(r'dashboard-widgets', DashboardWidgetViewSet)
router.register(r'performance-metrics', PerformanceMetricsViewSet)
router.register(r'collection-reports', CollectionReportViewSet)
router.register(r'audit-logs', AuditLogViewSet)
router.register(r'system-alerts', SystemAlertViewSet)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('api-auth/', include('rest_framework.urls')),
    path('docs/', include_docs_urls(title='Microfinance ERP API')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
