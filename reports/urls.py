# -*- coding: utf-8 -*-
from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    # Dashboard
    path('', views.DashboardView.as_view(), name='dashboard'),
    path('dashboard/', views.DashboardView.as_view(), name='dashboard'),
    
    # Reports
    path('inventory/', views.InventoryReportView.as_view(), name='inventory_report'),
    path('movements/', views.MovementReportView.as_view(), name='movement_report'),
    path('receptions/', views.ReceptionReportView.as_view(), name='reception_report'),
    path('shippings/', views.ShippingReportView.as_view(), name='shipping_report'),
    path('performance/', views.PerformanceReportView.as_view(), name='performance_report'),
    
    # Templates
    path('templates/', views.ReportTemplateListView.as_view(), name='template_list'),
    path('templates/create/', views.ReportTemplateCreateView.as_view(), name='template_create'),
    
    # KPIs
    path('kpis/', views.KPIListView.as_view(), name='kpi_list'),
    path('kpis/<int:pk>/', views.KPIDetailView.as_view(), name='kpi_detail'),
]

