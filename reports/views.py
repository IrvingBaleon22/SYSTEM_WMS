# -*- coding: utf-8 -*-
import json
from django.shortcuts import render
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.contrib import messages
from django.db.models import Sum, Count, Avg
from django.utils import timezone
from datetime import datetime, timedelta
from django.http import HttpResponse
from django.core.cache import cache
from .models import ReportTemplate, GeneratedReport, KPI, KPIRecord, Dashboard, DashboardWidget, InventorySnapshot, DailySummary
from inventory.models import Product, StockMovement, Stock
from reception.models import Reception
from orders.models import SalesOrder, Shipping, Picking


# Dashboard View with Cache
class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'reports/dashboard.html'
    cache_timeout = 300  # 5 minutes

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Try to get cached data
        cache_key = f'dashboard_data_{self.request.user.id}'
        cached_data = cache.get(cache_key)
        
        if cached_data:
            context.update(cached_data)
            return context
        
        # KPIs Overview - Optimized queries
        context['total_products'] = Product.objects.filter(is_active=True).count()
        context['total_receptions_today'] = Reception.objects.filter(
            created_at__date=timezone.now().date()
        ).count()
        context['total_orders_today'] = SalesOrder.objects.filter(
            created_at__date=timezone.now().date()
        ).count()
        
        # Low stock products - Optimized with annotation
        from django.db.models import Sum as DbSum
        from django.db.models import DecimalField
        from django.db.models.functions import Coalesce
        low_stock = Product.objects.filter(is_active=True).annotate(
            total_stock=Coalesce(DbSum('stocks__quantity'), 0, output_field=DecimalField())
        ).filter(total_stock__lte=0).count()
        context['low_stock_count'] = low_stock
        
        # Recent activities - Optimized with select_related
        # Corregido: usar 'city' en lugar de 'zone'
        context['recent_movements'] = StockMovement.objects.select_related('product', 'product__category')[:10]
        context['recent_receptions'] = Reception.objects.select_related('supplier', 'warehouse')[:5]
        context['recent_orders'] = SalesOrder.objects.select_related('customer', 'customer__city')[:5]
        
        # NOTA: Cache deshabilitado temporalmente por problemas de serialización
        # Para habilitar, se necesita una estrategia diferente (cachear solo datos simples)
        
        # Chart Data: Movimientos de Inventario (last 7 days) - Single optimized query
        today = timezone.now().date()
        
        # Use aggregate with conditional sums for better performance
        movement_data = StockMovement.objects.filter(
            created_at__date__gte=today - timedelta(days=6)
        ).extra(
            select={'day': "DATE(created_at)", 'movement_type': "movement_type"}
        ).values('day', 'movement_type').annotate(
            total=Sum('quantity')
        ).order_by('day')
        
        # Process data into chart format
        movement_dict = {}
        for i in range(7):
            date = today - timedelta(days=6-i)
            day_name = date.strftime('%a')
            movement_dict[day_name] = {'in': 0, 'out': 0}
        
        for item in movement_data:
            day_name = item['day'].strftime('%a') if hasattr(item['day'], 'strftime') else str(item['day'])
            if day_name in movement_dict:
                if item['movement_type'] == 'in':
                    movement_dict[day_name]['in'] = int(item['total'] or 0)
                elif item['movement_type'] == 'out':
                    movement_dict[day_name]['out'] = int(item['total'] or 0)
        
        movement_labels = []
        movement_entries = []
        movement_exits = []
        
        for i in range(7):
            date = today - timedelta(days=6-i)
            day_name = date.strftime('%a')
            movement_labels.append(day_name)
            movement_entries.append(movement_dict[day_name]['in'])
            movement_exits.append(movement_dict[day_name]['out'])
        
        context['movement_labels'] = json.dumps(movement_labels)
        context['movement_entries'] = json.dumps(movement_entries)
        context['movement_exits'] = json.dumps(movement_exits)
        
        # Chart Data: Estado de Pedidos - Single optimized query with values
        order_statuses = [
            ('draft', 'Borrador'),
            ('confirmed', 'Confirmado'),
            ('processing', 'Procesando'),
            ('picking', 'En Picking'),
            ('packing', 'En Packing'),
            ('shipped', 'Enviado'),
            ('delivered', 'Entregado'),
            ('cancelled', 'Cancelado')
        ]
        
        # Get all counts in a single query
        status_counts = SalesOrder.objects.values('status').annotate(count=Count('id'))
        status_dict = {item['status']: item['count'] for item in status_counts}
        
        order_status_labels = []
        order_status_counts = []
        
        for status, label in order_statuses:
            count = status_dict.get(status, 0)
            order_status_labels.append(label)
            order_status_counts.append(count)
        
        context['order_status_labels'] = json.dumps(order_status_labels)
        context['order_status_counts'] = json.dumps(order_status_counts)
        
        # Cache deshabilitado temporalmente - solo datos simples pueden ser cacheados
        # cache.set(cache_key, context, self.cache_timeout)
        
        return context


# Report Views
class InventoryReportView(LoginRequiredMixin, ListView):
    model = Product
    template_name = 'reports/inventory_report.html'
    context_object_name = 'products'
    paginate_by = 50

    def get_queryset(self):
        queryset = Product.objects.select_related('category', 'brand').filter(is_active=True)
        
        search = self.request.GET.get('search')
        category = self.request.GET.get('category')
        
        if search:
            queryset = queryset.filter(
                sku__icontains=search
            ) | queryset.filter(name__icontains=search)
        if category:
            queryset = queryset.filter(category_id=category)
            
        return queryset


class MovementReportView(LoginRequiredMixin, ListView):
    model = StockMovement
    template_name = 'reports/movement_report.html'
    context_object_name = 'movements'
    paginate_by = 50

    def get_queryset(self):
        queryset = StockMovement.objects.select_related('product', 'user')
        
        # Date filters
        start_date = self.request.GET.get('start_date')
        end_date = self.request.GET.get('end_date')
        movement_type = self.request.GET.get('movement_type')
        
        if start_date:
            queryset = queryset.filter(created_at__date__gte=start_date)
        if end_date:
            queryset = queryset.filter(created_at__date__lte=end_date)
        if movement_type:
            queryset = queryset.filter(movement_type=movement_type)
            
        return queryset


class ReceptionReportView(LoginRequiredMixin, ListView):
    model = Reception
    template_name = 'reports/reception_report.html'
    context_object_name = 'receptions'
    paginate_by = 50

    def get_queryset(self):
        queryset = Reception.objects.select_related('supplier', 'warehouse')
        
        start_date = self.request.GET.get('start_date')
        end_date = self.request.GET.get('end_date')
        status = self.request.GET.get('status')
        
        if start_date:
            queryset = queryset.filter(created_at__date__gte=start_date)
        if end_date:
            queryset = queryset.filter(created_at__date__lte=end_date)
        if status:
            queryset = queryset.filter(status=status)
            
        return queryset


class ShippingReportView(LoginRequiredMixin, ListView):
    model = Shipping
    template_name = 'reports/shipping_report.html'
    context_object_name = 'shippings'
    paginate_by = 50

    def get_queryset(self):
        queryset = Shipping.objects.select_related('sales_order', 'carrier')
        
        start_date = self.request.GET.get('start_date')
        end_date = self.request.GET.get('end_date')
        status = self.request.GET.get('status')
        
        if start_date:
            queryset = queryset.filter(created_at__date__gte=start_date)
        if end_date:
            queryset = queryset.filter(created_at__date__lte=end_date)
        if status:
            queryset = queryset.filter(status=status)
            
        return queryset


class PerformanceReportView(LoginRequiredMixin, TemplateView):
    template_name = 'reports/performance_report.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Date range
        days = int(self.request.GET.get('days', 30))
        start_date = timezone.now() - timedelta(days=days)
        
        # Picking performance
        pickings_completed = Picking.objects.filter(
            completed_at__gte=start_date,
            status='completed'
        ).count()
        pickings_total = Picking.objects.filter(
            created_at__gte=start_date
        ).count()
        
        context['picking_accuracy'] = (pickings_completed / pickings_total * 100) if pickings_total > 0 else 0
        
        # Orders performance
        orders_delivered = SalesOrder.objects.filter(
            created_at__gte=start_date,
            status='delivered'
        ).count()
        orders_total = SalesOrder.objects.filter(
            created_at__gte=start_date
        ).count()
        
        context['order_completion_rate'] = (orders_delivered / orders_total * 100) if orders_total > 0 else 0
        
        # Reception performance
        receptions_completed = Reception.objects.filter(
            created_at__gte=start_date,
            status='completed'
        ).count()
        receptions_total = Reception.objects.filter(
            created_at__gte=start_date
        ).count()
        
        context['reception_completion_rate'] = (receptions_completed / receptions_total * 100) if receptions_total > 0 else 0
        
        context['days'] = days
        context['start_date'] = start_date
        
        return context


# Template Views
class ReportTemplateListView(LoginRequiredMixin, ListView):
    model = ReportTemplate
    template_name = 'reports/template_list.html'
    context_object_name = 'templates'

    def get_queryset(self):
        return ReportTemplate.objects.filter(is_active=True)


class ReportTemplateCreateView(LoginRequiredMixin, CreateView):
    model = ReportTemplate
    template_name = 'reports/template_form.html'
    fields = ['name', 'report_type', 'description', 'query_config', 'is_active']
    success_url = reverse_lazy('reports:template_list')

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, 'Plantilla de reporte creada.')
        return super().form_valid(form)


# KPI Views
class KPIListView(LoginRequiredMixin, ListView):
    model = KPI
    template_name = 'reports/kpi_list.html'
    context_object_name = 'kpis'

    def get_queryset(self):
        return KPI.objects.filter(is_active=True)


class KPIDetailView(LoginRequiredMixin, DetailView):
    model = KPI
    template_name = 'reports/kpi_detail.html'
    context_object_name = 'kpi'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['records'] = KPIRecord.objects.filter(
            kpi=self.object
        ).order_by('-record_date')[:30]
        return context

