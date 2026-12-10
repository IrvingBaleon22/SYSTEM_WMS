# -*- coding: utf-8 -*-
from django.urls import path
from . import views

app_name = 'reception'

urlpatterns = [
    # Suppliers
    path('suppliers/', views.SupplierListView.as_view(), name='supplier_list'),
    path('suppliers/create/', views.SupplierCreateView.as_view(), name='supplier_create'),
    path('suppliers/<int:pk>/', views.SupplierDetailView.as_view(), name='supplier_detail'),
    path('suppliers/<int:pk>/update/', views.SupplierUpdateView.as_view(), name='supplier_update'),
    path('suppliers/<int:pk>/delete/', views.SupplierDeleteView.as_view(), name='supplier_delete'),
    
    # Purchase Orders
    path('purchase-orders/', views.PurchaseOrderListView.as_view(), name='purchase_order_list'),
    path('purchase-orders/create/', views.PurchaseOrderCreateView.as_view(), name='purchase_order_create'),
    path('purchase-orders/<int:pk>/', views.PurchaseOrderDetailView.as_view(), name='purchase_order_detail'),
    path('purchase-orders/<int:pk>/update/', views.PurchaseOrderUpdateView.as_view(), name='purchase_order_update'),
    path('purchase-orders/<int:pk>/delete/', views.PurchaseOrderDeleteView.as_view(), name='purchase_order_delete'),
    path('purchase-orders/<int:pk>/confirm/', views.PurchaseOrderConfirmView.as_view(), name='purchase_order_confirm'),
    
    # Receptions
    path('receptions/', views.ReceptionListView.as_view(), name='reception_list'),
    path('receptions/create/', views.ReceptionCreateView.as_view(), name='reception_create'),
    path('receptions/<int:pk>/', views.ReceptionDetailView.as_view(), name='reception_detail'),
    path('receptions/<int:pk>/update/', views.ReceptionUpdateView.as_view(), name='reception_update'),
    path('receptions/<int:pk>/start/', views.ReceptionStartView.as_view(), name='reception_start'),
    path('receptions/<int:pk>/complete/', views.ReceptionCompleteView.as_view(), name='reception_complete'),
    path('receptions/<int:pk>/scan/', views.ReceptionScanView.as_view(), name='reception_scan'),
    
    # Quality Checks
    path('quality-checks/', views.QualityCheckListView.as_view(), name='quality_check_list'),
    path('quality-checks/create/', views.QualityCheckCreateView.as_view(), name='quality_check_create'),
]

