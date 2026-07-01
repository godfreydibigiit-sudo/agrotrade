"""Tests for Order models."""

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

from apps.core.constants import UserRole, OrderType, OrderStatus
from apps.products.models import Category, Product, Harvest
from apps.orders.models import Order, OrderItem
from apps.orders.services import OrderService

User = get_user_model()


class OrderModelTests(TestCase):
    """Test Order model creation and basic functionality."""
    
    def setUp(self):
        # Create users
        self.farmer = User.objects.create_user(
            email='farmer@test.com',
            username='farmer',
            password='testpass123',
            role=UserRole.FARMER,
        )
        
        self.business = User.objects.create_user(
            email='business@test.com',
            username='business',
            password='testpass123',
            role=UserRole.BUSINESS_OWNER,
        )
        
        # Create category and product
        self.category = Category.objects.create(
            name='Fertilizers',
            slug='fertilizers',
            category_type='INPUT',
        )
        
        self.product = Product.objects.create(
            category=self.category,
            business_owner=self.business,
            name='Test Fertilizer',
            price_per_unit=50000,
            stock_quantity=100,
        )
    
    def test_create_input_order(self):
        """Test creating an input order."""
        order = OrderService.create_order(
            buyer=self.farmer,
            seller=self.business,
            items_data=[{'product': self.product, 'quantity': 5}],
            order_type=OrderType.INPUT,
        )
        
        self.assertEqual(order.order_type, OrderType.INPUT)
        self.assertEqual(order.buyer, self.farmer)
        self.assertEqual(order.seller, self.business)
        self.assertEqual(order.status, OrderStatus.PENDING)
        self.assertEqual(order.items.count(), 1)
        self.assertEqual(order.total_amount, 250000)  # 5 × 50000
    
    def test_create_order_reduces_stock(self):
        """Test that creating an order reduces stock."""
        initial_stock = self.product.stock_quantity
        
        OrderService.create_order(
            buyer=self.farmer,
            seller=self.business,
            items_data=[{'product': self.product, 'quantity': 10}],
            order_type=OrderType.INPUT,
        )
        
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock_quantity, initial_stock - 10)