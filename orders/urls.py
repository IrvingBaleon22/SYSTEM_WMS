# -*- coding: utf-8 -*-
from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    # Customers
    path('customers/', views.CustomerListView.as_view(), name='customer_list'),
    path('customers/create/', views.CustomerCreateView.as_view(), name='customer_create'),
    path('customers/<int:pk>/', views.CustomerDetailView.as_view(), name='customer_detail'),
    path('customers/<int:pk>/update/', views.CustomerUpdateView.as_view(), name='customer_update'),
    path('customers/<int:pk>/delete/', views.CustomerDeleteView.as_view(), name='customer_delete'),
    
    # Sales Orders
    path('orders/', views.SalesOrderListView.as_view(), name='sales_order_list'),
    path('orders/create/', views.SalesOrderCreateView.as_view(), name='sales_order_create'),
    path('orders/<int:pk>/', views.SalesOrderDetailView.as_view(), name='sales_order_detail'),
    path('orders/<int:pk>/update/', views.SalesOrderUpdateView.as_view(), name='sales_order_update'),
    path('orders/<int:pk>/delete/', views.SalesOrderDeleteView.as_view(), name='sales_order_delete'),
    path('orders/<int:pk>/confirm/', views.SalesOrderConfirmView.as_view(), name='sales_order_confirm'),
    
    # Picking
    path('pickings/', views.PickingListView.as_view(), name='picking_list'),
    path('pickings/create/', views.PickingCreateView.as_view(), name='picking_create'),
    path('pickings/<int:pk>/', views.PickingDetailView.as_view(), name='picking_detail'),
    path('pickings/<int:pk>/start/', views.PickingStartView.as_view(), name='picking_start'),
    path('pickings/<int:pk>/complete/', views.PickingCompleteView.as_view(), name='picking_complete'),
    
    # Packing
    path('packings/', views.PackingListView.as_view(), name='packing_list'),
    path('packings/create/', views.PackingCreateView.as_view(), name='packing_create'),
    path('packings/<int:pk>/', views.PackingDetailView.as_view(), name='packing_detail'),
    path('packings/<int:pk>/start/', views.PackingStartView.as_view(), name='packing_start'),
    path('packings/<int:pk>/complete/', views.PackingCompleteView.as_view(), name='packing_complete'),
    
    # Shipping
    path('shippings/', views.ShippingListView.as_view(), name='shipping_list'),
    path('shippings/create/', views.ShippingCreateView.as_view(), name='shipping_create'),
    path('shippings/<int:pk>/', views.ShippingDetailView.as_view(), name='shipping_detail'),
    path('shippings/<int:pk>/update/', views.ShippingUpdateView.as_view(), name='shipping_update'),
    path('shippings/<int:pk>/deliver/', views.ShippingDeliverView.as_view(), name='shipping_deliver'),
    
    # Carriers
    path('carriers/', views.CarrierListView.as_view(), name='carrier_list'),
    path('carriers/create/', views.CarrierCreateView.as_view(), name='carrier_create'),
    path('carriers/<int:pk>/update/', views.CarrierUpdateView.as_view(), name='carrier_update'),
]

