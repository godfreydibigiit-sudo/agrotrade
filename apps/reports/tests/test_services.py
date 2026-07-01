"""Tests for ReportService."""

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal

from apps.core.constants import UserRole, OrderType, OrderStatus
from apps.products.models import Category, Product, Harvest
from apps.orders.models import Order
from apps.orders.services import OrderService
from apps.reports.services import ReportService

User = get_user_model()


class ReportServiceTests(TestCase):
    """Test report generation services."""
    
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
        
        # Create products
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
        
        # Create and complete an order
        self.order = OrderService.create_order(
            buyer=self.farmer,
            seller=self.business,
            items_data=[{'product': self.product, 'quantity': 5}],
            order_type=OrderType.INPUT,
        )
        
        OrderService.confirm_order(self.order, self.business)
        OrderService.process_order(self.order, self.business)
        OrderService.deliver_order(self.order, self.business)
        OrderService.complete_order(self.order, self.farmer)
    
    def test_sales_report(self):
        """Test sales report generation for seller."""
        report = ReportService.get_sales_report(self.business, period='this_month')
        
        self.assertEqual(report['total_sales'], 1)
        self.assertEqual(report['total_revenue'], Decimal('250000.00'))
    
    def test_purchase_report(self):
        """Test purchase report generation for buyer."""
        report = ReportService.get_purchase_report(self.farmer, period='this_month')
        
        self.assertEqual(report['total_purchases'], 1)
        self.assertEqual(report['total_spent'], Decimal('250000.00'))
    
    def test_dashboard_summary(self):
        """Test dashboard summary generation."""
        summary = ReportService.get_dashboard_summary(self.business)
        
        self.assertIn('total_orders', summary)
        self.assertIn('total_earned', summary)
        self.assertEqual(summary['total_earned'], Decimal('250000.00'))