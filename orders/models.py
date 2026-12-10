# -*- coding: utf-8 -*-
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from decimal import Decimal


class Customer(models.Model):
    """Clientes"""
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=200)
    contact_name = models.CharField(max_length=100, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    city = models.ForeignKey('locations.City', on_delete=models.SET_NULL, null=True, blank=True)
    tax_id = models.CharField(max_length=50, blank=True, verbose_name='RUC/DNI')
    is_active = models.BooleanField(default=True)
    credit_limit = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Límite de crédito')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Cliente'
        verbose_name_plural = 'Clientes'
        ordering = ['name']

    def __str__(self):
        return f"{self.code} - {self.name}"


class SalesOrder(models.Model):
    """Ordenes de venta"""
    STATUS_CHOICES = [
        ('draft', 'Borrador'),
        ('confirmed', 'Confirmada'),
        ('processing', 'Procesando'),
        ('picking', 'En picking'),
        ('packing', 'En packing'),
        ('shipped', 'Enviada'),
        ('delivered', 'Entregada'),
        ('cancelled', 'Cancelada'),
    ]

    order_number = models.CharField(max_length=30, unique=True)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name='sales_orders')
    order_date = models.DateField()
    expected_ship_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    notes = models.TextField(blank=True)
    shipping_address = models.TextField(blank=True)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_sales_orders')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Orden de Venta'
        verbose_name_plural = 'Ordenes de Venta'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.order_number} - {self.customer.name}"


class SalesOrderLine(models.Model):
    """Líneas de orden de venta"""
    sales_order = models.ForeignKey(SalesOrder, on_delete=models.CASCADE, related_name='lines')
    product = models.ForeignKey('inventory.Product', on_delete=models.PROTECT, related_name='sales_order_lines')
    quantity = models.DecimalField(max_digits=12, decimal_places=3, validators=[MinValueValidator(0)])
    unit_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    picked_quantity = models.DecimalField(max_digits=12, decimal_places=3, default=0)
    packed_quantity = models.DecimalField(max_digits=12, decimal_places=3, default=0)
    shipped_quantity = models.DecimalField(max_digits=12, decimal_places=3, default=0)

    class Meta:
        verbose_name = 'Línea de Orden de Venta'
        verbose_name_plural = 'Líneas de Orden de Venta'
        unique_together = ['sales_order', 'product']

    def __str__(self):
        return f"{self.sales_order.order_number} - {self.product.name}"

    @property
    def line_total(self):
        return self.quantity * self.unit_price

    @property
    def pending_pick_quantity(self):
        return self.quantity - self.picked_quantity


class Picking(models.Model):
    """Proceso de picking"""
    STATUS_CHOICES = [
        ('pending', 'Pendiente'),
        ('in_progress', 'En proceso'),
        ('completed', 'Completado'),
        ('cancelled', 'Cancelado'),
    ]

    picking_number = models.CharField(max_length=30, unique=True)
    sales_order = models.ForeignKey(SalesOrder, on_delete=models.CASCADE, related_name='pickings')
    warehouse = models.ForeignKey('locations.Warehouse', on_delete=models.PROTECT, related_name='pickings')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='pickings_assigned')
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Picking'
        verbose_name_plural = 'Pickings'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.picking_number} - {self.sales_order.order_number}"


class PickingLine(models.Model):
    """Líneas de picking"""
    STATUS_CHOICES = [
        ('pending', 'Pendiente'),
        ('in_progress', 'En proceso'),
        ('picked', 'Pickeado'),
        ('short_pick', 'Pick incompleto'),
        ('cancelled', 'Cancelado'),
    ]

    picking = models.ForeignKey(Picking, on_delete=models.CASCADE, related_name='lines')
    sales_order_line = models.ForeignKey(SalesOrderLine, on_delete=models.CASCADE, related_name='picking_lines')
    product = models.ForeignKey('inventory.Product', on_delete=models.CASCADE, related_name='picking_lines')
    quantity_to_pick = models.DecimalField(max_digits=12, decimal_places=3)
    quantity_picked = models.DecimalField(max_digits=12, decimal_places=3, default=0)
    location = models.ForeignKey('locations.Bin', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Ubicación')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    picked_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='picks_completed')
    picked_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Línea de Picking'
        verbose_name_plural = 'Líneas de Picking'

    def __str__(self):
        return f"{self.picking.picking_number} - {self.product.name}"


class Packing(models.Model):
    """Proceso de packing"""
    STATUS_CHOICES = [
        ('pending', 'Pendiente'),
        ('in_progress', 'En proceso'),
        ('completed', 'Completado'),
        ('cancelled', 'Cancelado'),
    ]

    packing_number = models.CharField(max_length=30, unique=True)
    sales_order = models.ForeignKey(SalesOrder, on_delete=models.CASCADE, related_name='packings')
    picking = models.ForeignKey(Picking, on_delete=models.CASCADE, related_name='packings', null=True, blank=True)
    warehouse = models.ForeignKey('locations.Warehouse', on_delete=models.PROTECT, related_name='packings')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='packings_assigned')
    weight = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Peso (kg)')
    dimensions = models.CharField(max_length=50, blank=True, verbose_name='Dimensiones (L x A x H)')
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Packing'
        verbose_name_plural = 'Packings'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.packing_number} - {self.sales_order.order_number}"


class PackingLine(models.Model):
    """Líneas de packing"""
    packing = models.ForeignKey(Packing, on_delete=models.CASCADE, related_name='lines')
    product = models.ForeignKey('inventory.Product', on_delete=models.CASCADE, related_name='packing_lines')
    quantity = models.DecimalField(max_digits=12, decimal_places=3)
    is_verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    verified_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Línea de Packing'
        verbose_name_plural = 'Líneas de Packing'

    def __str__(self):
        return f"{self.packing.packing_number} - {self.product.name}"


class Shipping(models.Model):
    """Envíos"""
    STATUS_CHOICES = [
        ('pending', 'Pendiente'),
        ('in_transit', 'En tránsito'),
        ('delivered', 'Entregado'),
        ('returned', 'Devuelto'),
        ('cancelled', 'Cancelado'),
    ]

    shipping_number = models.CharField(max_length=30, unique=True)
    sales_order = models.ForeignKey(SalesOrder, on_delete=models.CASCADE, related_name='shippings')
    packing = models.ForeignKey(Packing, on_delete=models.CASCADE, related_name='shippings', null=True, blank=True)
    warehouse = models.ForeignKey('locations.Warehouse', on_delete=models.PROTECT, related_name='shippings')
    carrier = models.ForeignKey('Carrier', on_delete=models.SET_NULL, null=True, blank=True, related_name='shippings')
    tracking_number = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    ship_date = models.DateField(null=True, blank=True)
    delivery_date = models.DateField(null=True, blank=True)
    shipping_address = models.TextField()
    recipient_name = models.CharField(max_length=200)
    recipient_phone = models.CharField(max_length=20, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Envío'
        verbose_name_plural = 'Envíos'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.shipping_number} - {self.sales_order.order_number}"


class Carrier(models.Model):
    """Transportistas"""
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)
    contact_name = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Transportista'
        verbose_name_plural = 'Transportistas'
        ordering = ['name']

    def __str__(self):
        return self.name


class DeliveryNote(models.Model):
    """Notas de entrega"""
    shipping = models.ForeignKey(Shipping, on_delete=models.CASCADE, related_name='delivery_notes')
    delivery_number = models.CharField(max_length=30, unique=True)
    recipient_name = models.CharField(max_length=200)
    recipient_signature = models.ImageField(upload_to='signatures/', blank=True)
    recipient_dni = models.CharField(max_length=20, blank=True, verbose_name='DNI del receptor')
    observations = models.TextField(blank=True)
    delivered_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    delivered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Nota de Entrega'
        verbose_name_plural = 'Notas de Entrega'

    def __str__(self):
        return f"{self.delivery_number} - {self.shipping.shipping_number}"

