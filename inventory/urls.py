# -*- coding: utf-8 -*-
from django.urls import path
from . import views

app_name = 'inventory'

urlpatterns = [
    # Products
    path('products/', views.ProductListView.as_view(), name='product_list'),
    path('products/last/', views.LastProductsView.as_view(), name='last_products'),

    path('products/create/', views.ProductCreateView.as_view(), name='product_create'),
    path('products/<int:pk>/', views.ProductDetailView.as_view(), name='product_detail'),
    path('products/<int:pk>/update/', views.ProductUpdateView.as_view(), name='product_update'),
    path('products/<int:pk>/delete/', views.ProductDeleteView.as_view(), name='product_delete'),
    
    # Categories
    path('categories/', views.CategoryListView.as_view(), name='category_list'),
    path('categories/create/', views.CategoryCreateView.as_view(), name='category_create'),
    path('categories/<int:pk>/update/', views.CategoryUpdateView.as_view(), name='category_update'),
    path('categories/<int:pk>/delete/', views.CategoryDeleteView.as_view(), name='category_delete'),
    
    # Brands
    path('brands/', views.BrandListView.as_view(), name='brand_list'),
    path('brands/create/', views.BrandCreateView.as_view(), name='brand_create'),
    path('brands/<int:pk>/update/', views.BrandUpdateView.as_view(), name='brand_update'),
    path('brands/<int:pk>/delete/', views.BrandDeleteView.as_view(), name='brand_delete'),
    
    # Stock
    path('stock/', views.StockListView.as_view(), name='stock_list'),
    path('stock/adjust/', views.StockAdjustView.as_view(), name='stock_adjust'),
    
    # Movements
    path('movements/', views.MovementListView.as_view(), name='movement_list'),
    path('movements/create/', views.MovementCreateView.as_view(), name='movement_create'),
    
    # Reports
    path('reports/inventory/', views.InventoryReportView.as_view(), name='inventory_report'),
    path('reports/low-stock/', views.LowStockReportView.as_view(), name='low_stock_report'),
]

