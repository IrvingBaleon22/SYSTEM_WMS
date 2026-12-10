# -*- coding: utf-8 -*-
"""
Serializers para la API REST del WMS.
"""
from rest_framework import serializers
from inventory.models import Product, Category, Brand, Stock, StockMovement
from orders.models import Customer, SalesOrder, SalesOrderLine, Picking, Packing, Shipping, Carrier
from security.models import AuditLog, Notification


class CategorySerializer(serializers.ModelSerializer):
    """Serializer para categorías"""
    class Meta:
        model = Category
        fields = ['id', 'name', 'description', 'parent', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class BrandSerializer(serializers.ModelSerializer):
    """Serializer para marcas"""
    class Meta:
        model = Brand
        fields = ['id', 'name', 'description', 'created_at']
        read_only_fields = ['created_at']


class ProductSerializer(serializers.ModelSerializer):
    """Serializer para productos"""
    category_name = serializers.CharField(source='category.name', read_only=True)
    brand_name = serializers.CharField(source='brand.name', read_only=True)
    current_stock = serializers.IntegerField(read_only=True)
    stock_status = serializers.CharField(read_only=True)
    
    class Meta:
        model = Product
        fields = [
            'id', 'sku', 'name', 'description', 'category', 'category_name',
            'brand', 'brand_name', 'unit', 'barcode', 'qr_code',
            'cost_price', 'sale_price', 'min_stock', 'max_stock', 'reorder_point',
            'is_active', 'current_stock', 'stock_status', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class StockSerializer(serializers.ModelSerializer):
    """Serializer para stock"""
    product_name = serializers.CharField(source='product.name', read_only=True)
    location_name = serializers.CharField(source='location.name', read_only=True)
    available_quantity = serializers.DecimalField(max_digits=12, decimal_places=3, read_only=True)
    
    class Meta:
        model = Stock
        fields = ['id', 'product', 'product_name', 'location', 'location_name', 
                  'quantity', 'reserved_quantity', 'available_quantity', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class StockMovementSerializer(serializers.ModelSerializer):
    """Serializer para movimientos de stock"""
    product_name = serializers.CharField(source='product.name', read_only=True)
    movement_type_display = serializers.CharField(source='get_movement_type_display', read_only=True)
    from_location_name = serializers.CharField(source='from_location.name', read_only=True)
    to_location_name = serializers.CharField(source='to_location.name', read_only=True)
    user_name = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = StockMovement
        fields = [
            'id', 'product', 'product_name', 'movement_type', 'movement_type_display',
            'quantity', 'from_location', 'from_location_name', 'to_location', 'to_location_name',
            'reference', 'notes', 'user', 'user_name', 'created_at'
        ]
        read_only_fields = ['user', 'created_at']


class CustomerSerializer(serializers.ModelSerializer):
    """Serializer para clientes"""
    city_name = serializers.CharField(source='city.name', read_only=True)
    
    class Meta:
        model = Customer
        fields = [
            'id', 'code', 'name', 'contact_name', 'email', 'phone',
            'address', 'city', 'city_name', 'tax_id', 'is_active',
            'credit_limit', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class SalesOrderLineSerializer(serializers.ModelSerializer):
    """Serializer para líneas de orden de venta"""
    product_name = serializers.CharField(source='product.name', read_only=True)
    line_total = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    pending_pick_quantity = serializers.DecimalField(max_digits=12, decimal_places=3, read_only=True)
    
    class Meta:
        model = SalesOrderLine
        fields = [
            'id', 'product', 'product_name', 'quantity', 'unit_price',
            'tax_rate', 'picked_quantity', 'packed_quantity', 'shipped_quantity',
            'line_total', 'pending_pick_quantity'
        ]


class SalesOrderSerializer(serializers.ModelSerializer):
    """Serializer para órdenes de venta"""
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    lines = SalesOrderLineSerializer(many=True, read_only=True)
    
    class Meta:
        model = SalesOrder
        fields = [
            'id', 'order_number', 'customer', 'customer_name', 'order_date',
            'expected_ship_date', 'status', 'status_display', 'notes', 'shipping_address',
            'subtotal', 'tax_amount', 'total_amount', 'created_by', 'created_by_name',
            'created_at', 'updated_at', 'lines'
        ]
        read_only_fields = ['created_at', 'updated_at']


class PickingSerializer(serializers.ModelSerializer):
    """Serializer para pickings"""
    sales_order_number = serializers.CharField(source='sales_order.order_number', read_only=True)
    warehouse_name = serializers.CharField(source='warehouse.name', read_only=True)
    assigned_to_name = serializers.CharField(source='assigned_to.username', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Picking
        fields = [
            'id', 'picking_number', 'sales_order', 'sales_order_number',
            'warehouse', 'warehouse_name', 'status', 'status_display',
            'assigned_to', 'assigned_to_name', 'started_at', 'completed_at',
            'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class PackingSerializer(serializers.ModelSerializer):
    """Serializer para packing"""
    sales_order_number = serializers.CharField(source='sales_order.order_number', read_only=True)
    warehouse_name = serializers.CharField(source='warehouse.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Packing
        fields = [
            'id', 'packing_number', 'sales_order', 'sales_order_number',
            'picking', 'warehouse', 'warehouse_name', 'status', 'status_display',
            'assigned_to', 'weight', 'dimensions', 'started_at', 'completed_at',
            'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class ShippingSerializer(serializers.ModelSerializer):
    """Serializer para envíos"""
    sales_order_number = serializers.CharField(source='sales_order.order_number', read_only=True)
    carrier_name = serializers.CharField(source='carrier.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Shipping
        fields = [
            'id', 'shipping_number', 'sales_order', 'sales_order_number',
            'packing', 'warehouse', 'carrier', 'carrier_name', 'tracking_number',
            'status', 'status_display', 'ship_date', 'delivery_date',
            'shipping_address', 'recipient_name', 'recipient_phone',
            'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class CarrierSerializer(serializers.ModelSerializer):
    """Serializer para transportistas"""
    class Meta:
        model = Carrier
        fields = ['id', 'name', 'code', 'contact_name', 'phone', 'email', 'is_active', 'created_at']
        read_only_fields = ['created_at']


class AuditLogSerializer(serializers.ModelSerializer):
    """Serializer para logs de auditoría"""
    user_name = serializers.CharField(source='user.username', read_only=True)
    action_display = serializers.CharField(source='get_action_display', read_only=True)
    
    class Meta:
        model = AuditLog
        fields = [
            'id', 'user', 'user_name', 'action', 'action_display',
            'entity', 'entity_id', 'changes', 'ip_address', 'description', 'created_at'
        ]


class NotificationSerializer(serializers.ModelSerializer):
    """Serializer para notificaciones"""
    notification_type_display = serializers.CharField(source='get_notification_type_display', read_only=True)
    priority_display = serializers.CharField(source='get_priority_display', read_only=True)
    
    class Meta:
        model = Notification
        fields = [
            'id', 'user', 'notification_type', 'notification_type_display',
            'priority', 'priority_display', 'title', 'message', 'link',
            'is_read', 'read_at', 'created_at'
        ]

