# -*- coding: utf-8 -*-
from django.contrib import admin
from .models import Country, State, City, Warehouse, Zone, Aisle, Rack, Bin, LocationInventory


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'code']


@admin.register(State)
class StateAdmin(admin.ModelAdmin):
    list_display = ['name', 'country', 'code', 'is_active']
    list_filter = ['country', 'is_active']
    search_fields = ['name', 'code']


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ['name', 'state', 'is_active']
    list_filter = ['state__country', 'is_active']
    search_fields = ['name']


@admin.register(Warehouse)
class WarehouseAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'city', 'is_active', 'is_default', 'capacity']
    list_filter = ['is_active', 'is_default', 'city']
    search_fields = ['code', 'name']


@admin.register(Zone)
class ZoneAdmin(admin.ModelAdmin):
    list_display = ['warehouse', 'name', 'zone_type', 'is_active']
    list_filter = ['warehouse', 'zone_type', 'is_active']
    search_fields = ['name']


@admin.register(Aisle)
class AisleAdmin(admin.ModelAdmin):
    list_display = ['zone', 'name', 'is_active']
    list_filter = ['zone__warehouse', 'is_active']
    search_fields = ['name']


@admin.register(Rack)
class RackAdmin(admin.ModelAdmin):
    list_display = ['aisle', 'name', 'levels', 'positions_per_level', 'is_active']
    list_filter = ['aisle__zone__warehouse', 'is_active']
    search_fields = ['name']


@admin.register(Bin)
class BinAdmin(admin.ModelAdmin):
    list_display = ['rack', 'name', 'level', 'position', 'max_weight', 'max_volume', 'is_active', 'is_picking_location']
    list_filter = ['rack__aisle__zone__warehouse', 'is_active', 'is_picking_location']
    search_fields = ['name']


@admin.register(LocationInventory)
class LocationInventoryAdmin(admin.ModelAdmin):
    list_display = ['bin', 'product', 'quantity', 'reserved_quantity', 'lot_number', 'expiration_date']
    list_filter = ['bin__rack__aisle__zone__warehouse', 'expiration_date']
    search_fields = ['product__name', 'product__sku', 'lot_number']

