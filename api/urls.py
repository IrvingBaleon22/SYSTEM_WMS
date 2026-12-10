# -*- coding: utf-8 -*-
"""
URL Configuration for WMS API
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView
from . import views

app_name = 'api'

router = DefaultRouter()
router.register(r'products', views.ProductViewSet)
router.register(r'categories', views.CategoryViewSet)
router.register(r'brands', views.BrandViewSet)
router.register(r'stock', views.StockViewSet)
router.register(r'movements', views.StockMovementViewSet)
router.register(r'customers', views.CustomerViewSet)
router.register(r'orders', views.SalesOrderViewSet)
router.register(r'pickings', views.PickingViewSet)
router.register(r'packings', views.PackingViewSet)
router.register(r'shippings', views.ShippingViewSet)
router.register(r'carriers', views.CarrierViewSet)
router.register(r'audit-logs', views.AuditLogViewSet)
router.register(r'notifications', views.NotificationViewSet)

urlpatterns = [
    path('', include(router.urls)),
    
    # API Info
    path('info/', lambda request: __import__('django.http', fromlist=['JsonResponse']).JsonResponse({
        'name': 'WMS API',
        'version': '1.0.0',
        'description': 'Warehouse Management System REST API',
    }), name='api_info'),
]

