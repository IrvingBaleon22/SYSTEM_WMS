# -*- coding: utf-8 -*-
"""
Tests for WMS Models
"""
import pytest
from django.contrib.auth import get_user_model
from django.db import transaction
from django.core.exceptions import ValidationError

User = get_user_model()


@pytest.mark.django_db
class TestProductModel:
    """Tests for Product model"""
    
    @pytest.fixture
    def user(self):
        return User.objects.create_user(username='testuser', password='testpass123')
    
    @pytest.fixture
    def category(self):
        from inventory.models import Category
        return Category.objects.create(name='Test Category')
    
    @pytest.fixture
    def product(self, category, user):
        from inventory.models import Product
        return Product.objects.create(
            sku='TEST-001',
            name='Test Product',
            category=category,
            cost_price=10.00,
            sale_price=15.00,
            min_stock=5,
            max_stock=100,
            reorder_point=10
        )
    
    def test_product_creation(self, product):
        """Test that a product can be created"""
        assert product.pk is not None
        assert product.sku == 'TEST-001'
        assert product.name == 'Test Product'
        assert product.is_active is True
    
    def test_product_str(self, product):
        """Test product string representation"""
        assert str(product) == 'TEST-001 - Test Product'
    
    def test_product_with_brand(self, product):
        """Test product with brand"""
        from inventory.models import Brand
        brand = Brand.objects.create(name='Test Brand')
        product.brand = brand
        product.save()
        assert product.brand.name == 'Test Brand'


@pytest.mark.django_db
class TestStockModel:
    """Tests for Stock model"""
    
    @pytest.fixture
    def user(self):
        return User.objects.create_user(username='testuser', password='testpass123')
    
    @pytest.fixture
    def category(self):
        from inventory.models import Category
        return Category.objects.create(name='Test Category')
    
    @pytest.fixture
    def product(self, category):
        from inventory.models import Product
        return Product.objects.create(
            sku='TEST-001',
            name='Test Product',
            category=category,
            cost_price=10.00,
            sale_price=15.00
        )
    
    @pytest.fixture
    def warehouse(self):
        from locations.models import Warehouse
        return Warehouse.objects.create(
            code='WH01',
            name='Test Warehouse',
            is_active=True
        )
    
    @pytest.fixture
    def location(self, warehouse):
        from locations.models import Location
        return Location.objects.create(
            code='LOC01',
            name='Test Location',
            warehouse=warehouse,
            is_active=True
        )
    
    @pytest.fixture
    def stock(self, product, location):
        from inventory.models import Stock
        return Stock.objects.create(
            product=product,
            location=location,
            quantity=50
        )
    
    def test_stock_creation(self, stock):
        """Test that stock can be created"""
        assert stock.pk is not None
        assert stock.quantity == 50
    
    def test_stock_available_quantity(self, stock):
        """Test available quantity calculation"""
        assert stock.available_quantity == 50
    
    def test_stock_reserved_quantity(self, stock):
        """Test reserved quantity"""
        assert stock.reserved_quantity == 0


@pytest.mark.django_db
class TestSalesOrderModel:
    """Tests for SalesOrder model"""
    
    @pytest.fixture
    def user(self):
        return User.objects.create_user(username='testuser', password='testpass123')
    
    @pytest.fixture
    def customer(self, user):
        from orders.models import Customer
        return Customer.objects.create(
            code='CUST001',
            name='Test Customer',
            email='test@example.com'
        )
    
    @pytest.fixture
    def sales_order(self, customer, user):
        from orders.models import SalesOrder
        return SalesOrder.objects.create(
            order_number='SO-001',
            customer=customer,
            created_by=user,
            status='pending'
        )
    
    def test_sales_order_creation(self, sales_order):
        """Test that a sales order can be created"""
        assert sales_order.pk is not None
        assert sales_order.order_number == 'SO-001'
        assert sales_order.status == 'pending'
    
    def test_sales_order_str(self, sales_order):
        """Test sales order string representation"""
        assert 'SO-001' in str(sales_order)
    
    def test_sales_order_default_status(self, customer, user):
        """Test default status is pending"""
        from orders.models import SalesOrder
        order = SalesOrder.objects.create(
            order_number='SO-002',
            customer=customer,
            created_by=user
        )
        assert order.status == 'pending'


@pytest.mark.django_db
class TestPickingModel:
    """Tests for Picking model"""
    
    @pytest.fixture
    def user(self):
        return User.objects.create_user(username='testuser', password='testpass123')
    
    @pytest.fixture
    def customer(self):
        from orders.models import Customer
        return Customer.objects.create(
            code='CUST001',
            name='Test Customer',
            email='test@example.com'
        )
    
    @pytest.fixture
    def sales_order(self, customer, user):
        from orders.models import SalesOrder
        return SalesOrder.objects.create(
            order_number='SO-001',
            customer=customer,
            created_by=user,
            status='confirmed'
        )
    
    @pytest.fixture
    def warehouse(self):
        from locations.models import Warehouse
        return Warehouse.objects.create(
            code='WH01',
            name='Test Warehouse',
            is_active=True
        )
    
    @pytest.fixture
    def picking(self, sales_order, warehouse):
        from orders.models import Picking
        return Picking.objects.create(
            picking_number='PK-001',
            sales_order=sales_order,
            warehouse=warehouse,
            status='pending'
        )
    
    def test_picking_creation(self, picking):
        """Test that a picking can be created"""
        assert picking.pk is not None
        assert picking.picking_number == 'PK-001'
        assert picking.status == 'pending'
    
    def test_picking_str(self, picking):
        """Test picking string representation"""
        assert 'PK-001' in str(picking)


@pytest.mark.django_db
class TestNotificationModel:
    """Tests for Notification model"""
    
    @pytest.fixture
    def user(self):
        return User.objects.create_user(username='testuser', password='testpass123')
    
    @pytest.fixture
    def notification(self, user):
        from security.models import Notification
        return Notification.objects.create(
            user=user,
            title='Test Notification',
            message='This is a test notification',
            notification_type='stock_low'
        )
    
    def test_notification_creation(self, notification):
        """Test that a notification can be created"""
        assert notification.pk is not None
        assert notification.title == 'Test Notification'
        assert notification.is_read is False
    
    def test_notification_mark_as_read(self, notification):
        """Test marking notification as read"""
        notification.mark_as_read()
        assert notification.is_read is True


@pytest.mark.django_db
class TestAuditLogModel:
    """Tests for AuditLog model"""
    
    @pytest.fixture
    def user(self):
        return User.objects.create_user(username='testuser', password='testpass123')
    
    @pytest.fixture
    def audit_log(self, user):
        from security.models import AuditLog
        return AuditLog.objects.create(
            user=user,
            action='create',
            model_name='Product',
            object_id=1,
            changes={'name': 'Test Product'}
        )
    
    def test_audit_log_creation(self, audit_log):
        """Test that an audit log can be created"""
        assert audit_log.pk is not None
        assert audit_log.action == 'create'
        assert audit_log.model_name == 'Product'
    
    def test_audit_log_str(self, audit_log):
        """Test audit log string representation"""
        assert 'create' in str(audit_log).lower()

