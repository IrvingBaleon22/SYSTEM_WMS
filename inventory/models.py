# -*- coding: utf-8 -*-
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from decimal import Decimal


class Category(models.Model):
    """Categorías de productos"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Categoría'
        verbose_name_plural = 'Categorías'
        ordering = ['name']

    def __str__(self):
        return self.name


class Brand(models.Model):
    """Marcas de productos"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Marca'
        verbose_name_plural = 'Marcas'
        ordering = ['name']

    def __str__(self):
        return self.name


class Product(models.Model):
    """Productos del inventario"""
    UNIT_CHOICES = [
        ('unit', 'Unidad'),
        ('kg', 'Kilogramo'),
        ('g', 'Gramo'),
        ('l', 'Litro'),
        ('ml', 'Mililitro'),
        ('box', 'Caja'),
        ('pack', 'Paquete'),
    ]

    sku = models.CharField(max_length=50, unique=True, verbose_name='SKU')
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='products')
    brand = models.ForeignKey(Brand, on_delete=models.SET_NULL, null=True, blank=True, related_name='products')
    unit = models.CharField(max_length=20, choices=UNIT_CHOICES, default='unit')
    barcode = models.CharField(max_length=50, blank=True, verbose_name='Código de barras')
    qr_code = models.CharField(max_length=100, blank=True, verbose_name='Código QR')
    
    # Precios
    cost_price = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Precio de costo')
    sale_price = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Precio de venta')
    
    # Control de stock
    min_stock = models.PositiveIntegerField(default=0, verbose_name='Stock mínimo')
    max_stock = models.PositiveIntegerField(default=0, verbose_name='Stock máximo')
    reorder_point = models.PositiveIntegerField(default=0, verbose_name='Punto de reorden')
    
    # Estado
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Producto'
        verbose_name_plural = 'Productos'
        ordering = ['sku']

    def __str__(self):
        return f"{self.sku} - {self.name}"

    @property
    def current_stock(self):
        """Retorna el stock actual del producto (DISPONIBLE).

        En la UI se muestra 'Cantidad', 'Reservado' y 'Disponible'.
        Para mantener consistencia, el stock actual usado por reportes/estado
        debe ser el disponible: total(quantity) - total(reserved_quantity).
        """
        from django.db.models import Sum

        totals = Stock.objects.filter(product=self).aggregate(
            total_quantity=Sum('quantity'),
            total_reserved=Sum('reserved_quantity'),
        )
        total_quantity = totals.get('total_quantity') or 0
        total_reserved = totals.get('total_reserved') or 0
        return total_quantity - total_reserved


    @property
    def stock_status(self):
        """Retorna el estado del stock"""
        current = self.current_stock
        if current <= 0:
            return 'out_of_stock'
        elif current <= self.min_stock:
            return 'low_stock'
        elif current >= self.max_stock:
            return 'overstock'
        return 'normal'


class Stock(models.Model):
    """Stock por ubicación"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='stocks')
    location = models.ForeignKey('locations.Warehouse', on_delete=models.CASCADE, related_name='stocks')
    quantity = models.DecimalField(max_digits=12, decimal_places=3, default=0, validators=[MinValueValidator(0)])
    reserved_quantity = models.DecimalField(max_digits=12, decimal_places=3, default=0, verbose_name='Cantidad reservada')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Stock'
        verbose_name_plural = 'Stocks'
        unique_together = ['product', 'location']

    def __str__(self):
        return f"{self.product.name} - {self.location.name}: {self.available_quantity}"

    @property
    def available_quantity(self):
        """Cantidad disponible (total - reservada)"""
        return self.quantity - self.reserved_quantity


class StockMovement(models.Model):
    """Movimientos de inventario"""
    MOVEMENT_TYPES = [
        ('in', 'Entrada'),
        ('out', 'Salida'),
        ('transfer', 'Transferencia'),
        ('adjustment', 'Ajuste'),
        ('return', 'Devolución'),
    ]

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='movements')
    movement_type = models.CharField(max_length=20, choices=MOVEMENT_TYPES)
    quantity = models.DecimalField(max_digits=12, decimal_places=3)
    reference = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    
    # Origen y destino para transferencias
    from_location = models.ForeignKey('locations.Warehouse', on_delete=models.SET_NULL, null=True, blank=True, related_name='movements_out')
    to_location = models.ForeignKey('locations.Warehouse', on_delete=models.SET_NULL, null=True, blank=True, related_name='movements_in')
    
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Movimiento de Stock'
        verbose_name_plural = 'Movimientos de Stock'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.movement_type} - {self.product.name} - {self.quantity}"


class ProductImage(models.Model):
    """Imágenes de productos"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='products/')
    is_primary = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Imagen de Producto'
        verbose_name_plural = 'Imágenes de Productos'

    def __str__(self):
        return f"{self.product.name} - {self.is_primary}"

