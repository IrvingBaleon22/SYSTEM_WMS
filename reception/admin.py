# -*- coding: utf-8 -*-
from django.contrib import admin
from .models import (
    Supplier, PurchaseOrder, PurchaseOrderLine, 
    Reception, ReceptionLine, BarcodeScan, QualityCheck
)


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'contact_name', 'email', 'phone', 'is_active']
    list_filter = ['is_active']
    search_fields = ['code', 'name', 'email']


class PurchaseOrderLineInline(admin.TabularInline):
    model = PurchaseOrderLine
    extra = 0
    readonly_fields = ['product', 'quantity', 'unit_price', 'received_quantity']


@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'supplier', 'expected_date', 'status', 'total_amount', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['order_number', 'supplier__name']
    inlines = [PurchaseOrderLineInline]
    readonly_fields = ['created_at', 'updated_at']


class ReceptionLineInline(admin.TabularInline):
    model = ReceptionLine
    extra = 0
    readonly_fields = ['product', 'expected_quantity', 'received_quantity', 'accepted_quantity', 'status']


@admin.register(Reception)
class ReceptionAdmin(admin.ModelAdmin):
    list_display = ['reception_number', 'supplier', 'warehouse', 'expected_date', 'status', 'received_by']
    list_filter = ['status', 'warehouse', 'created_at']
    search_fields = ['reception_number', 'supplier__name']
    inlines = [ReceptionLineInline]
    readonly_fields = ['created_at', 'updated_at']


@admin.register(BarcodeScan)
class BarcodeScanAdmin(admin.ModelAdmin):
    list_display = ['scan_type', 'reference_id', 'barcode', 'product', 'is_valid', 'created_at']
    list_filter = ['scan_type', 'is_valid', 'created_at']
    search_fields = ['barcode']
    readonly_fields = ['created_at']


@admin.register(QualityCheck)
class QualityCheckAdmin(admin.ModelAdmin):
    list_display = ['reception_line', 'check_type', 'result', 'checked_by', 'checked_at']
    list_filter = ['check_type', 'result', 'checked_at']
    search_fields = ['reception_line__reception__reception_number']
    readonly_fields = ['checked_at']

