# -*- coding: utf-8 -*-
from django.db import models
from django.core.validators import MinValueValidator


class Country(models.Model):
    """Países"""
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=3, unique=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'País'
        verbose_name_plural = 'Países'
        ordering = ['name']

    def __str__(self):
        return self.name


class State(models.Model):
    """Estados/Provincias"""
    name = models.CharField(max_length=100)
    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name='states')
    code = models.CharField(max_length=10, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Estado/Provincia'
        verbose_name_plural = 'Estados/Provincias'
        ordering = ['name']

    def __str__(self):
        return f"{self.name}, {self.country.name}"


class City(models.Model):
    """Ciudades"""
    name = models.CharField(max_length=100)
    state = models.ForeignKey(State, on_delete=models.CASCADE, related_name='cities')
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Ciudad'
        verbose_name_plural = 'Ciudades'
        ordering = ['name']

    def __str__(self):
        return f"{self.name}, {self.state.name}"


class Warehouse(models.Model):
    """Almacenes"""
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    address = models.CharField(max_length=255)
    city = models.ForeignKey(City, on_delete=models.PROTECT, related_name='warehouses')
    is_active = models.BooleanField(default=True)
    is_default = models.BooleanField(default=False, verbose_name='Almacén por defecto')
    capacity = models.PositiveIntegerField(default=0, verbose_name='Capacidad (m³)')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Almacén'
        verbose_name_plural = 'Almacenes'
        ordering = ['name']

    def __str__(self):
        return f"{self.code} - {self.name}"

    def save(self, *args, **kwargs):
        if self.is_default:
            Warehouse.objects.filter(is_default=True).exclude(pk=self.pk).update(is_default=False)
        super().save(*args, **kwargs)


class Zone(models.Model):
    """Zonas dentro de un almacén"""
    ZONE_TYPES = [
        ('receiving', 'Recepción'),
        ('storage', 'Almacenamiento'),
        ('shipping', 'Envío'),
        ('picking', 'Picking'),
        ('staging', 'Preparación'),
        ('quarantine', 'Cuarentena'),
        ('returns', 'Devoluciones'),
    ]

    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name='zones')
    name = models.CharField(max_length=50)
    zone_type = models.CharField(max_length=20, choices=ZONE_TYPES)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Zona'
        verbose_name_plural = 'Zonas'
        unique_together = ['warehouse', 'name']
        ordering = ['zone_type', 'name']

    def __str__(self):
        return f"{self.warehouse.code} - {self.name} ({self.get_zone_type_display()})"


class Aisle(models.Model):
    """Pasillos dentro de una zona"""
    zone = models.ForeignKey(Zone, on_delete=models.CASCADE, related_name='aisles')
    name = models.CharField(max_length=20)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Pasillo'
        verbose_name_plural = 'Pasillos'
        unique_together = ['zone', 'name']
        ordering = ['name']

    def __str__(self):
        return f"{self.zone.name} - Pasillo {self.name}"


class Rack(models.Model):
    """Racks dentro de un pasillo"""
    aisle = models.ForeignKey(Aisle, on_delete=models.CASCADE, related_name='racks')
    name = models.CharField(max_length=20)
    levels = models.PositiveIntegerField(default=3, verbose_name='Niveles')
    positions_per_level = models.PositiveIntegerField(default=4, verbose_name='Posiciones por nivel')
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Rack'
        verbose_name_plural = 'Racks'
        unique_together = ['aisle', 'name']
        ordering = ['name']

    def __str__(self):
        return f"{self.aisle.name} - Rack {self.name}"


class Bin(models.Model):
    """Ubicaciones específicas (bins) dentro de un rack"""
    rack = models.ForeignKey(Rack, on_delete=models.CASCADE, related_name='bins')
    level = models.PositiveIntegerField()
    position = models.PositiveIntegerField()
    name = models.CharField(max_length=30)
    max_weight = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Peso máximo (kg)')
    max_volume = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Volumen máximo (m³)')
    is_active = models.BooleanField(default=True)
    is_picking_location = models.BooleanField(default=False, verbose_name='Ubicación de picking')

    class Meta:
        verbose_name = 'Ubicación (Bin)'
        verbose_name_plural = 'Ubicaciones (Bins)'
        unique_together = ['rack', 'level', 'position']
        ordering = ['rack', 'level', 'position']

    def __str__(self):
        return f"{self.rack.name} - {self.name}"

    def save(self, *args, **kwargs):
        if not self.name:
            self.name = f"{self.rack.name}-L{self.level}P{self.position}"
        super().save(*args, **kwargs)


class LocationInventory(models.Model):
    """Inventario detallado por ubicación"""
    bin = models.ForeignKey(Bin, on_delete=models.CASCADE, related_name='inventories')
    product = models.ForeignKey('inventory.Product', on_delete=models.CASCADE, related_name='location_inventories')
    quantity = models.DecimalField(max_digits=12, decimal_places=3, default=0)
    reserved_quantity = models.DecimalField(max_digits=12, decimal_places=3, default=0)
    lot_number = models.CharField(max_length=50, blank=True)
    expiration_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Inventario por Ubicación'
        verbose_name_plural = 'Inventarios por Ubicación'
        unique_together = ['bin', 'product', 'lot_number']

    def __str__(self):
        return f"{self.bin.name} - {self.product.name}: {self.available_quantity}"

    @property
    def available_quantity(self):
        return self.quantity - self.reserved_quantity

