# -*- coding: utf-8 -*-
"""
Vistas API para el WMS usando Django REST Framework.
"""
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from inventory.models import Product, Category, Brand, Stock, StockMovement
from orders.models import Customer, SalesOrder, Picking, Packing, Shipping, Carrier
from security.models import AuditLog, Notification

from .serializers import (
    ProductSerializer, CategorySerializer, BrandSerializer, StockSerializer,
    StockMovementSerializer, CustomerSerializer, SalesOrderSerializer,
    PickingSerializer, PackingSerializer, ShippingSerializer, CarrierSerializer,
    AuditLogSerializer, NotificationSerializer
)


class IsAdminOrReadOnly(permissions.BasePermission):
    """Permiso personalizado: solo admin puede escribir, todos pueden leer"""
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user and request.user.is_staff


class ProductViewSet(viewsets.ModelViewSet):
    """ViewSet para productos"""
    queryset = Product.objects.select_related('category', 'brand').filter(is_active=True)
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminOrReadOnly]
    search_fields = ['sku', 'name', 'barcode']
    filterset_fields = ['category', 'brand', 'unit']

    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filtros adicionales
        stock_status = self.request.query_params.get('stock_status')
        if stock_status:
            queryset = queryset.annotate(
                total_stock=models.Sum('stocks__quantity')
            ).filter(stock_status=stock_status)
        
        return queryset

    @action(detail=True, methods=['get'])
    def stock(self, request, pk=None):
        """Obtiene el stock de un producto"""
        product = self.get_object()
        stocks = product.stocks.select_related('location')
        serializer = StockSerializer(stocks, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def movements(self, request, pk=None):
        """Obtiene los movimientos de un producto"""
        product = self.get_object()
        movements = product.movements.all()[:50]
        serializer = StockMovementSerializer(movements, many=True)
        return Response(serializer.data)


class CategoryViewSet(viewsets.ModelViewSet):
    """ViewSet para categorías"""
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminOrReadOnly]


class BrandViewSet(viewsets.ModelViewSet):
    """ViewSet para marcas"""
    queryset = Brand.objects.all()
    serializer_class = BrandSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminOrReadOnly]


class StockViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet para stock (solo lectura)"""
    queryset = Stock.objects.select_related('product', 'location')
    serializer_class = StockSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['product', 'location']


class StockMovementViewSet(viewsets.ModelViewSet):
    """ViewSet para movimientos de stock"""
    queryset = StockMovement.objects.select_related('product', 'from_location', 'to_location', 'user')
    serializer_class = StockMovementSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminOrReadOnly]
    filterset_fields = ['movement_type', 'product']

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class CustomerViewSet(viewsets.ModelViewSet):
    """ViewSet para clientes"""
    queryset = Customer.objects.filter(is_active=True)
    serializer_class = CustomerSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminOrReadOnly]
    search_fields = ['code', 'name', 'email']


class SalesOrderViewSet(viewsets.ModelViewSet):
    """ViewSet para órdenes de venta"""
    queryset = SalesOrder.objects.select_related('customer', 'created_by').prefetch_related('lines')
    serializer_class = SalesOrderSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminOrReadOnly]
    search_fields = ['order_number', 'customer__name']
    filterset_fields = ['status', 'customer']

    @action(detail=True, methods=['post'])
    def confirm(self, request, pk=None):
        """Confirma una orden de venta"""
        order = self.get_object()
        order.status = 'confirmed'
        order.save()
        return Response({'status': 'Orden confirmada'})

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancela una orden de venta"""
        order = self.get_object()
        order.status = 'cancelled'
        order.save()
        return Response({'status': 'Orden cancelada'})


class PickingViewSet(viewsets.ModelViewSet):
    """ViewSet para pickings"""
    queryset = Picking.objects.select_related('sales_order', 'warehouse', 'assigned_to')
    serializer_class = PickingSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminOrReadOnly]
    filterset_fields = ['status', 'sales_order']

    @action(detail=True, methods=['post'])
    def start(self, request, pk=None):
        """Inicia un picking"""
        picking = self.get_object()
        picking.status = 'in_progress'
        picking.started_at = timezone.now()
        picking.save()
        return Response({'status': 'Picking iniciado'})

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Completa un picking"""
        picking = self.get_object()
        picking.status = 'completed'
        picking.completed_at = timezone.now()
        picking.save()
        return Response({'status': 'Picking completado'})


class PackingViewSet(viewsets.ModelViewSet):
    """ViewSet para packing"""
    queryset = Packing.objects.select_related('sales_order', 'warehouse')
    serializer_class = PackingSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminOrReadOnly]
    filterset_fields = ['status', 'sales_order']

    @action(detail=True, methods=['post'])
    def start(self, request, pk=None):
        """Inicia un packing"""
        packing = self.get_object()
        packing.status = 'in_progress'
        packing.started_at = timezone.now()
        packing.save()
        return Response({'status': 'Packing iniciado'})

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Completa un packing"""
        packing = self.get_object()
        packing.status = 'completed'
        packing.completed_at = timezone.now()
        packing.save()
        return Response({'status': 'Packing completado'})


class ShippingViewSet(viewsets.ModelViewSet):
    """ViewSet para envíos"""
    queryset = Shipping.objects.select_related('sales_order', 'carrier')
    serializer_class = ShippingSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminOrReadOnly]
    filterset_fields = ['status', 'sales_order', 'carrier']

    @action(detail=True, methods=['post'])
    def deliver(self, request, pk=None):
        """Marca como entregado"""
        shipping = self.get_object()
        shipping.status = 'delivered'
        shipping.delivery_date = timezone.now().date()
        shipping.save()
        return Response({'status': 'Envío entregado'})


class CarrierViewSet(viewsets.ModelViewSet):
    """ViewSet para transportistas"""
    queryset = Carrier.objects.filter(is_active=True)
    serializer_class = CarrierSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminOrReadOnly]


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet para logs de auditoría (solo lectura)"""
    queryset = AuditLog.objects.select_related('user')
    serializer_class = AuditLogSerializer
    permission_classes = [permissions.IsAuthenticated, permissions.IsAdminUser]
    filterset_fields = ['action', 'entity']


class NotificationViewSet(viewsets.ModelViewSet):
    """ViewSet para notificaciones"""
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)

    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        """Marca una notificación como leída"""
        notification = self.get_object()
        notification.mark_as_read()
        return Response({'status': 'Notificación marcada como leída'})

    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        """Marca todas las notificaciones como leídas"""
        Notification.objects.filter(
            user=request.user,
            is_read=False
        ).update(is_read=True, read_at=timezone.now())
        return Response({'status': 'Todas las notificaciones marcadas como leídas'})


# Import necesario
from django.db import models
from django.utils import timezone

