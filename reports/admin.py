# -*- coding: utf-8 -*-
from django.contrib import admin
from .models import (
    ReportTemplate, GeneratedReport, KPI, KPIRecord, 
    Dashboard, DashboardWidget, InventorySnapshot, DailySummary
)


@admin.register(ReportTemplate)
class ReportTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'report_type', 'is_active', 'created_by', 'created_at']
    list_filter = ['report_type', 'is_active']
    search_fields = ['name', 'description']


@admin.register(GeneratedReport)
class GeneratedReportAdmin(admin.ModelAdmin):
    list_display = ['name', 'template', 'status', 'start_date', 'end_date', 'generated_by', 'created_at']
    list_filter = ['status', 'template', 'created_at']
    search_fields = ['name']
    readonly_fields = ['created_at', 'completed_at']


@admin.register(KPI)
class KPIAdmin(admin.ModelAdmin):
    list_display = ['name', 'kpi_type', 'target_value', 'is_active', 'created_at']
    list_filter = ['kpi_type', 'is_active']
    search_fields = ['name']


@admin.register(KPIRecord)
class KPIRecordAdmin(admin.ModelAdmin):
    list_display = ['kpi', 'value', 'warehouse', 'record_date', 'created_at']
    list_filter = ['kpi', 'warehouse', 'record_date']
    search_fields = ['kpi__name']


@admin.register(Dashboard)
class DashboardAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_default', 'is_active', 'created_by', 'created_at']
    list_filter = ['is_default', 'is_active']
    search_fields = ['name', 'description']


@admin.register(DashboardWidget)
class DashboardWidgetAdmin(admin.ModelAdmin):
    list_display = ['dashboard', 'title', 'widget_type', 'chart_type', 'position', 'is_active']
    list_filter = ['dashboard', 'widget_type', 'is_active']
    search_fields = ['title']


@admin.register(InventorySnapshot)
class InventorySnapshotAdmin(admin.ModelAdmin):
    list_display = ['warehouse', 'product', 'quantity', 'location_count', 'snapshot_date']
    list_filter = ['warehouse', 'snapshot_date']
    search_fields = ['product__name', 'product__sku']


@admin.register(DailySummary)
class DailySummaryAdmin(admin.ModelAdmin):
    list_display = ['date', 'warehouse', 'total_receptions', 'total_orders', 'total_pickings', 'picking_accuracy']
    list_filter = ['warehouse', 'date']
    search_fields = ['warehouse__name']

