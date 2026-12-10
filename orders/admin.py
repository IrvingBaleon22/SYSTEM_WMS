# -*- coding: utf-8 -*-
from django.contrib import admin
from .models import (
    Customer, SalesOrder, SalesOrderLine, 
    Picking, PickingLine, Packing, PackingLine,
    Shipping, Carrier, DeliveryNote
)


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'contact_name', 'email', 'phone', 'is_active', 'credit_limit']
    list_filter = ['is_active', 'city']
    search_fields = ['code', 'name', 'email', 'tax_id']


class SalesOrderLineInline(admin.TabularInline):
    model = SalesOrderLine
    extra = 0
    readonly_fields = ['product', 'quantity', 'unit_price', 'picked_quantity', 'packed_quantity', 'shipped_quantity']


@admin.register(SalesOrder)
class SalesOrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'customer', 'order_date', 'status', 'total_amount', 'created_at']
    list_filter = ['status', 'order_date']
    search_fields = ['order_number', 'customer__name']
    inlines = [SalesOrderLineInline]
    readonly_fields = ['created_at', 'updated_at']


class PickingLineInline(admin.TabularInline):
    model = PickingLine
    extra = 0
    readonly_fields = ['sales_order_line', 'product', 'quantity_to_pick', 'quantity_picked', 'status']


@admin.register(Picking)
class PickingAdmin(admin.ModelAdmin):
    list_display = ['picking_number', 'sales_order', 'warehouse', 'status', 'assigned_to', 'started_at']
    list_filter = ['status', 'warehouse', 'created_at']
    search_fields = ['picking_number', 'sales_order__order_number']
    inlines = [PickingLineInline]
    readonly_fields = ['created_at', 'updated_at']


class PackingLineInline(admin.TabularInline):
    model = PackingLine
    extra = 0
    readonly_fields = ['product', 'quantity', 'is_verified']


@admin.register(Packing)
class PackingAdmin(admin.ModelAdmin):
    list_display = ['packing_number', 'sales_order', 'warehouse', 'status', 'assigned_to', 'weight', 'dimensions']
    list_filter = ['status', 'warehouse', 'created_at']
    search_fields = ['packing_number', 'sales_order__order_number']
    inlines = [PackingLineInline]
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Shipping)
class ShippingAdmin(admin.ModelAdmin):
    list_display = ['shipping_number', 'sales_order', 'warehouse', 'carrier', 'tracking_number', 'status', 'ship_date']
    list_filter = ['status', 'warehouse', 'carrier', 'ship_date']
    search_fields = ['shipping_number', 'sales_order__order_number', 'tracking_number']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Carrier)
class CarrierAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'contact_name', 'phone', 'email', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'code']


@admin.register(DeliveryNote)
class DeliveryNoteAdmin(admin.ModelAdmin):
    list_display = ['delivery_number', 'shipping', 'recipient_name', 'delivered_by', 'delivered_at']
    search_fields = ['delivery_number', 'shipping__shipping_number']
    readonly_fields = ['delivered_at']

