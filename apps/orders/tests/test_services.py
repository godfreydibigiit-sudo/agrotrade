"""Tests for OrderService business logic."""

from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model

from apps.core.constants import UserRole, OrderType, OrderStatus
from apps.products.models import Category, Product
from apps.orders.models import Order
from apps.orders.services import OrderService

User = get_user_model()


class OrderServiceTests(TestCase):
    """Test order service operations."""
    
    def setUp(self):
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
        
        self.order = OrderService.create_order(
            buyer=self.farmer,
            seller=self.business,
            items_data=[{'product': self.product, 'quantity': 10}],
            order_type=OrderType.INPUT,
        )
    
    def test_confirm_order(self):
        """Test order confirmation."""
        OrderService.confirm_order(self.order, self.business)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, OrderStatus.CONFIRMED)
        self.assertIsNotNone(self.order.confirmed_at)
    
    def test_cancel_order_restores_stock(self):
        """Test that cancelling restores inventory."""
        initial_stock = self.product.stock_quantity  # Already reduced by 10
        
        OrderService.cancel_order(self.order, self.business)
        self.order.refresh_from_db()
        self.product.refresh_from_db()
        
        self.assertEqual(self.order.status, OrderStatus.CANCELLED)
        self.assertEqual(self.product.stock_quantity, initial_stock + 10)
    
    def test_cannot_confirm_own_order(self):
        """Test that buyer cannot confirm their own order."""
        with self.assertRaises(ValidationError):
            OrderService.confirm_order(self.order, self.farmer)
    
    def test_cannot_order_own_product(self):
        """Test that business owner cannot order their own product."""
        with self.assertRaises(ValidationError):
            OrderService.create_order(
                buyer=self.business,
                seller=self.business,
                items_data=[{'product': self.product, 'quantity': 5}],
                order_type=OrderType.INPUT,
            )