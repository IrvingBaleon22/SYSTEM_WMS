# -*- coding: utf-8 -*-
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from decimal import Decimal


class ReportTemplate(models.Model):
    """Plantillas de reportes"""
    REPORT_TYPES = [
        ('inventory', 'Inventario'),
        ('movement', 'Movimientos'),
        ('reception', 'Recepciones'),
        ('shipping', 'Envíos'),
        ('performance', 'Rendimiento'),
        ('financial', 'Financiero'),
    ]

    name = models.CharField(max_length=100, unique=True)
    report_type = models.CharField(max_length=20, choices=REPORT_TYPES)
    description = models.TextField(blank=True)
    query_config = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Plantilla de Reporte'
        verbose_name_plural = 'Plantillas de Reportes'
        ordering = ['name']

    def __str__(self):
        return self.name


class GeneratedReport(models.Model):
    """Reportes generados"""
    STATUS_CHOICES = [
        ('pending', 'Pendiente'),
        ('processing', 'Procesando'),
        ('completed', 'Completado'),
        ('failed', 'Fallido'),
    ]

    template = models.ForeignKey(ReportTemplate, on_delete=models.CASCADE, related_name='generated_reports')
    name = models.CharField(max_length=200)
    parameters = models.JSONField(default=dict, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    file = models.FileField(upload_to='reports/', null=True, blank=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    generated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Reporte Generado'
        verbose_name_plural = 'Reportes Generados'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.get_status_display()}"


class KPI(models.Model):
    """Indicadores clave de rendimiento (KPIs)"""
    KPI_TYPES = [
        ('inventory', 'Inventario'),
        ('receiving', 'Recepción'),
        ('shipping', 'Envío'),
        ('picking', 'Picking'),
        ('financial', 'Financiero'),
    ]

    name = models.CharField(max_length=100, unique=True)
    kpi_type = models.CharField(max_length=20, choices=KPI_TYPES)
    description = models.TextField(blank=True)
    formula = models.TextField(blank=True)
    target_value = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Valor objetivo')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'KPI'
        verbose_name_plural = 'KPIs'
        ordering = ['name']

    def __str__(self):
        return self.name


class KPIRecord(models.Model):
    """Registros de KPIs"""
    kpi = models.ForeignKey(KPI, on_delete=models.CASCADE, related_name='records')
    value = models.DecimalField(max_digits=12, decimal_places=2)
    warehouse = models.ForeignKey('locations.Warehouse', on_delete=models.CASCADE, null=True, blank=True, related_name='kpi_records')
    record_date = models.DateField()
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Registro de KPI'
        verbose_name_plural = 'Registros de KPIs'
        ordering = ['-record_date']

    def __str__(self):
        return f"{self.kpi.name} - {self.record_date}: {self.value}"


class Dashboard(models.Model):
    """Dashboards"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    widget_config = models.JSONField(default=list)
    is_default = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Dashboard'
        verbose_name_plural = 'Dashboards'
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if self.is_default:
            Dashboard.objects.filter(is_default=True).exclude(pk=self.pk).update(is_default=False)
        super().save(*args, **kwargs)


class DashboardWidget(models.Model):
    """Widgets de dashboard"""
    WIDGET_TYPES = [
        ('chart', 'Gráfico'),
        ('table', 'Tabla'),
        ('counter', 'Contador'),
        ('progress', 'Indicador de progreso'),
        ('list', 'Lista'),
    ]

    CHART_TYPES = [
        ('bar', 'Barras'),
        ('line', 'Líneas'),
        ('pie', 'Circular'),
        ('doughnut', 'Dona'),
        ('area', 'Área'),
    ]

    dashboard = models.ForeignKey(Dashboard, on_delete=models.CASCADE, related_name='widgets')
    title = models.CharField(max_length=100)
    widget_type = models.CharField(max_length=20, choices=WIDGET_TYPES)
    chart_type = models.CharField(max_length=20, choices=CHART_TYPES, null=True, blank=True)
    data_source = models.CharField(max_length=100, verbose_name='Fuente de datos')
    config = models.JSONField(default=dict, blank=True)
    position = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Widget de Dashboard'
        verbose_name_plural = 'Widgets de Dashboard'
        ordering = ['position']

    def __str__(self):
        return f"{self.dashboard.name} - {self.title}"


class InventorySnapshot(models.Model):
    """Snapshot de inventario (histórico)"""
    warehouse = models.ForeignKey('locations.Warehouse', on_delete=models.CASCADE, related_name='inventory_snapshots')
    product = models.ForeignKey('inventory.Product', on_delete=models.CASCADE, related_name='inventory_snapshots')
    quantity = models.DecimalField(max_digits=12, decimal_places=3)
    location_count = models.PositiveIntegerField(default=0)
    snapshot_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Snapshot de Inventario'
        verbose_name_plural = 'Snapshots de Inventario'
        unique_together = ['warehouse', 'product', 'snapshot_date']
        ordering = ['-snapshot_date']

    def __str__(self):
        return f"{self.warehouse.name} - {self.product.name} - {self.snapshot_date}"


class DailySummary(models.Model):
    """Resumen diario de operaciones"""
    date = models.DateField(unique=True)
    warehouse = models.ForeignKey('locations.Warehouse', on_delete=models.CASCADE, related_name='daily_summaries')
    
    # Recepciones
    total_receptions = models.PositiveIntegerField(default=0)
    total_items_received = models.DecimalField(max_digits=12, decimal_places=3, default=0)
    
    # Pedidos
    total_orders = models.PositiveIntegerField(default=0)
    total_items_shipped = models.DecimalField(max_digits=12, decimal_places=3, default=0)
    
    # Picking
    total_pickings = models.PositiveIntegerField(default=0)
    picking_accuracy = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='Precisión de picking (%)')
    
    # Inventario
    total_products = models.PositiveIntegerField(default=0)
    low_stock_products = models.PositiveIntegerField(default=0, verbose_name='Productos en stock bajo')
    out_of_stock_products = models.PositiveIntegerField(default=0, verbose_name='Productos sin stock')
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Resumen Diario'
        verbose_name_plural = 'Resúmenes Diarios'
        unique_together = ['date', 'warehouse']
        ordering = ['-date']

    def __str__(self):
        return f"{self.date} - {self.warehouse.name}"

