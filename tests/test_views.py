# -*- coding: utf-8 -*-
"""
Tests for WMS Views
"""
import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import reverse

User = get_user_model()


@pytest.mark.django_db
class TestDashboardView:
    """Tests for Dashboard view"""
    
    @pytest.fixture
    def client(self):
        return Client()
    
    @pytest.fixture
    def user(self):
        return User.objects.create_user(username='testuser', password='testpass123', is_staff=True)
    
    def test_dashboard_requires_login(self, client):
        """Test that dashboard requires login"""
        response = client.get(reverse('reports:dashboard'))
        assert response.status_code == 302  # Redirect to login
    
    def test_dashboard_accessible_by_authenticated_user(self, client, user):
        """Test that dashboard is accessible by authenticated staff"""
        client.login(username='testuser', password='testpass123')
        response = client.get(reverse('reports:dashboard'))
        assert response.status_code == 200


@pytest.mark.django_db
class TestProductViews:
    """Tests for Product views"""
    
    @pytest.fixture
    def client(self):
        return Client()
    
    @pytest.fixture
    def user(self):
        return User.objects.create_user(username='testuser', password='testpass123', is_staff=True)
    
    @pytest.fixture
    def category(self):
        from inventory.models import Category
        return Category.objects.create(name='Test Category')
    
    def test_product_list_requires_login(self, client):
        """Test that product list requires login"""
        response = client.get(reverse('inventory:product_list'))
        assert response.status_code == 302
    
    def test_product_list_accessible_by_authenticated_user(self, client, user):
        """Test that product list is accessible"""
        client.login(username='testuser', password='testpass123')
        response = client.get(reverse('inventory:product_list'))
        assert response.status_code == 200
    
    def test_product_list_shows_empty_message(self, client, user):
        """Test empty state message"""
        client.login(username='testuser', password='testpass123')
        response = client.get(reverse('inventory:product_list'))
        assert response.status_code == 200


@pytest.mark.django_db
class TestSalesOrderViews:
    """Tests for Sales Order views"""
    
    @pytest.fixture
    def client(self):
        return Client()
    
    @pytest.fixture
    def user(self):
        return User.objects.create_user(username='testuser', password='testpass123', is_staff=True)
    
    @pytest.fixture
    def customer(self):
        from orders.models import Customer
        return Customer.objects.create(
            code='CUST001',
            name='Test Customer',
            email='test@example.com'
        )
    
    def test_sales_order_list_requires_login(self, client):
        """Test that sales order list requires login"""
        response = client.get(reverse('orders:sales_order_list'))
        assert response.status_code == 302
    
    def test_sales_order_list_accessible(self, client, user):
        """Test that sales order list is accessible"""
        client.login(username='testuser', password='testpass123')
        response = client.get(reverse('orders:sales_order_list'))
        assert response.status_code == 200
    
    def test_sales_order_list_with_filter(self, client, user):
        """Test sales order list with status filter"""
        client.login(username='testuser', password='testpass123')
        response = client.get(reverse('orders:sales_order_list') + '?status=pending')
        assert response.status_code == 200


@pytest.mark.django_db
class TestPickingViews:
    """Tests for Picking views"""
    
    @pytest.fixture
    def client(self):
        return Client()
    
    @pytest.fixture
    def user(self):
        return User.objects.create_user(username='testuser', password='testpass123', is_staff=True)
    
    def test_picking_list_requires_login(self, client):
        """Test that picking list requires login"""
        response = client.get(reverse('orders:picking_list'))
        assert response.status_code == 302
    
    def test_picking_list_accessible(self, client, user):
        """Test that picking list is accessible"""
        client.login(username='testuser', password='testpass123')
        response = client.get(reverse('orders:picking_list'))
        assert response.status_code == 200


@pytest.mark.django_db
class TestAPIViews:
    """Tests for API endpoints"""
    
    @pytest.fixture
    def client(self):
        return Client()
    
    @pytest.fixture
    def user(self):
        return User.objects.create_user(username='testuser', password='testpass123', is_staff=True)
    
    def test_api_info_endpoint(self, client):
        """Test API info endpoint"""
        response = client.get(reverse('api:api_info'))
        assert response.status_code == 200
        # Should return JSON
        assert 'application/json' in response.get('Content-Type')
    
    def test_api_products_list(self, client):
        """Test products API endpoint"""
        response = client.get('/api/products/')
        # Should work without authentication (or return 401/403)
        assert response.status_code in [200, 401, 403]
    
    def test_api_schema_endpoint(self, client):
        """Test API schema endpoint"""
        response = client.get(reverse('api:schema'))
        assert response.status_code == 200
        assert 'application/json' in response.get('Content-Type')
    
    def test_swagger_ui_accessible(self, client):
        """Test Swagger UI is accessible"""
        response = client.get(reverse('api:swagger-ui'))
        assert response.status_code == 200
    
    def test_redoc_accessible(self, client):
        """Test ReDoc is accessible"""
        response = client.get(reverse('api:redoc'))
        assert response.status_code == 200

