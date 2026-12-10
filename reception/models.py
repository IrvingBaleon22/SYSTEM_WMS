# -*- coding: utf-8 -*-
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from decimal import Decimal


class Supplier(models.Model):
    """Proveedores"""
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=200)
    contact_name = models.CharField(max_length=100, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Proveedor'
        verbose_name_plural = 'Proveedores'
        ordering = ['name']

    def __str__(self):
        return f"{self.code} - {self.name}"


class PurchaseOrder(models.Model):
    """Ordenes de compra"""
    STATUS_CHOICES = [
        ('draft', 'Borrador'),
        ('sent', 'Enviada'),
        ('confirmed', 'Confirmada'),
        ('partial', 'Parcialmente recibida'),
        ('received', 'Completamente recibida'),
        ('cancelled', 'Cancelada'),
    ]

    order_number = models.CharField(max_length=30, unique=True)
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, related_name='purchase_orders')
    expected_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    notes = models.TextField(blank=True)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_purchase_orders')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Orden de Compra'
        verbose_name_plural = 'Ordenes de Compra'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.order_number} - {self.supplier.name}"


class PurchaseOrderLine(models.Model):
    """Líneas de orden de compra"""
    purchase_order = models.ForeignKey(PurchaseOrder, on_delete=models.CASCADE, related_name='lines')
    product = models.ForeignKey('inventory.Product', on_delete=models.PROTECT, related_name='purchase_order_lines')
    quantity = models.DecimalField(max_digits=12, decimal_places=3, validators=[MinValueValidator(0)])
    unit_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    received_quantity = models.DecimalField(max_digits=12, decimal_places=3, default=0)
    is_complete = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'Línea de Orden de Compra'
        verbose_name_plural = 'Líneas de Orden de Compra'
        unique_together = ['purchase_order', 'product']

    def __str__(self):
        return f"{self.purchase_order.order_number} - {self.product.name}"

    @property
    def pending_quantity(self):
        return self.quantity - self.received_quantity


class Reception(models.Model):
    """Recepciones de mercancía"""
    STATUS_CHOICES = [
        ('pending', 'Pendiente'),
        ('in_progress', 'En proceso'),
        ('completed', 'Completada'),
        ('cancelled', 'Cancelada'),
    ]

    reception_number = models.CharField(max_length=30, unique=True)
    purchase_order = models.ForeignKey(PurchaseOrder, on_delete=models.CASCADE, related_name='receptions', null=True, blank=True)
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, related_name='receptions')
    warehouse = models.ForeignKey('locations.Warehouse', on_delete=models.PROTECT, related_name='receptions')
    expected_date = models.DateField()
    actual_date = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    notes = models.TextField(blank=True)
    received_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='receptions_received')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Recepción'
        verbose_name_plural = 'Recepciones'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.reception_number} - {self.supplier.name}"


class ReceptionLine(models.Model):
    """Líneas de recepción"""
    LINE_STATUS_CHOICES = [
        ('pending', 'Pendiente'),
        ('partial', 'Parcial'),
        ('complete', 'Completo'),
        ('damaged', 'Dañado'),
        ('rejected', 'Rechazado'),
    ]

    reception = models.ForeignKey(Reception, on_delete=models.CASCADE, related_name='lines')
    product = models.ForeignKey('inventory.Product', on_delete=models.PROTECT, related_name='reception_lines')
    expected_quantity = models.DecimalField(max_digits=12, decimal_places=3)
    received_quantity = models.DecimalField(max_digits=12, decimal_places=3, default=0)
    accepted_quantity = models.DecimalField(max_digits=12, decimal_places=3, default=0)
    damaged_quantity = models.DecimalField(max_digits=12, decimal_places=3, default=0)
    rejected_quantity = models.DecimalField(max_digits=12, decimal_places=3, default=0)
    status = models.CharField(max_length=20, choices=LINE_STATUS_CHOICES, default='pending')
    lot_number = models.CharField(max_length=50, blank=True)
    expiration_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    scanned_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Línea de Recepción'
        verbose_name_plural = 'Líneas de Recepción'

    def __str__(self):
        return f"{self.reception.reception_number} - {self.product.name}"

    @property
    def pending_quantity(self):
        return self.expected_quantity - self.received_quantity


class BarcodeScan(models.Model):
    """Escaneos de códigos de barras/QR"""
    SCAN_TYPES = [
        ('reception', 'Recepción'),
        ('inventory', 'Inventario'),
        ('shipping', 'Envío'),
        ('transfer', 'Transferencia'),
    ]

    scan_type = models.CharField(max_length=20, choices=SCAN_TYPES)
    reference_id = models.PositiveIntegerField()
    barcode = models.CharField(max_length=100)
    product = models.ForeignKey('inventory.Product', on_delete=models.CASCADE, related_name='scans', null=True, blank=True)
    scanned_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    scan_data = models.JSONField(default=dict, blank=True)
    is_valid = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Escaneo de Código'
        verbose_name_plural = 'Escaneos de Códigos'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.barcode} - {self.get_scan_type_display()}"


class QualityCheck(models.Model):
    """Controles de calidad"""
    CHECK_TYPES = [
        ('visual', 'Visual'),
        ('quantity', 'Cantidad'),
        ('condition', 'Condición'),
        ('documentation', 'Documentación'),
    ]

    RESULT_CHOICES = [
        ('passed', 'Aprobado'),
        ('failed', 'Fallido'),
        ('conditional', 'Condicional'),
    ]

    reception_line = models.ForeignKey(ReceptionLine, on_delete=models.CASCADE, related_name='quality_checks')
    check_type = models.CharField(max_length=20, choices=CHECK_TYPES)
    result = models.CharField(max_length=20, choices=RESULT_CHOICES)
    quantity_checked = models.DecimalField(max_digits=12, decimal_places=3, default=0)
    notes = models.TextField(blank=True)
    checked_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    checked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Control de Calidad'
        verbose_name_plural = 'Controles de Calidad'
        ordering = ['-checked_at']

    def __str__(self):
        return f"{self.get_check_type_display()} - {self.get_result_display()}"

