from django.shortcuts import render
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from datetime import date
from .models import (
    ReportTemplate, GeneratedReport, DashboardWidget, PerformanceMetrics,
    CollectionReport, AuditLog, SystemAlert
)
from .serializers import (
    ReportTemplateSerializer, GeneratedReportSerializer, DashboardWidgetSerializer,
    PerformanceMetricsSerializer, CollectionReportSerializer, AuditLogSerializer, SystemAlertSerializer
)

# Create your views here.

class ReportTemplateViewSet(viewsets.ModelViewSet):
    queryset = ReportTemplate.objects.all()
    serializer_class = ReportTemplateSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['report_type', 'is_active']
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']
    ordering = ['name']
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class GeneratedReportViewSet(viewsets.ModelViewSet):
    queryset = GeneratedReport.objects.select_related('report_template', 'generated_by')
    serializer_class = GeneratedReportSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['report_template', 'status', 'format', 'generated_by']
    ordering_fields = ['generated_at']
    ordering = ['-generated_at']
    
    def perform_create(self, serializer):
        serializer.save(generated_by=self.request.user)
    
    @action(detail=True, methods=['post'])
    def download(self, request, pk=None):
        report = self.get_object()
        report.download_count += 1
        report.last_downloaded = date.today()
        report.save()
        
        # In a real implementation, this would return the file
        return Response({'message': 'Report downloaded', 'download_count': report.download_count})

class DashboardWidgetViewSet(viewsets.ModelViewSet):
    queryset = DashboardWidget.objects.all()
    serializer_class = DashboardWidgetSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['widget_type', 'is_active']
    ordering_fields = ['position_y', 'position_x']
    ordering = ['position_y', 'position_x']
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
    
    @action(detail=True, methods=['get'])
    def data(self, request, pk=None):
        widget = self.get_object()
        # In a real implementation, this would execute the widget query and return data
        return Response({'widget_id': widget.id, 'data': 'Widget data would be here'})

class PerformanceMetricsViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = PerformanceMetrics.objects.all()
    serializer_class = PerformanceMetricsSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['metric_date']
    ordering = ['-metric_date']
    
    @action(detail=False, methods=['get'])
    def latest(self, request):
        latest_metrics = self.queryset.first()
        if latest_metrics:
            serializer = self.get_serializer(latest_metrics)
            return Response(serializer.data)
        return Response({'message': 'No metrics available'})

class CollectionReportViewSet(viewsets.ModelViewSet):
    queryset = CollectionReport.objects.select_related('collector')
    serializer_class = CollectionReportSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['collector', 'branch']
    ordering_fields = ['report_date']
    ordering = ['-report_date']

class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.select_related('user')
    serializer_class = AuditLogSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['user', 'action', 'model_name']
    search_fields = ['object_repr', 'model_name']
    ordering_fields = ['timestamp']
    ordering = ['-timestamp']

class SystemAlertViewSet(viewsets.ModelViewSet):
    queryset = SystemAlert.objects.select_related('resolved_by')
    serializer_class = SystemAlertSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['alert_type', 'priority', 'is_resolved']
    ordering_fields = ['created_at', 'priority']
    ordering = ['-created_at']
    
    @action(detail=True, methods=['post'])
    def resolve(self, request, pk=None):
        alert = self.get_object()
        alert.is_resolved = True
        alert.resolved_by = request.user
        alert.resolved_at = date.today()
        alert.resolution_notes = request.data.get('resolution_notes', '')
        alert.save()
        serializer = self.get_serializer(alert)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def unresolved(self, request):
        unresolved_alerts = self.queryset.filter(is_resolved=False)
        serializer = self.get_serializer(unresolved_alerts, many=True)
        return Response(serializer.data)
