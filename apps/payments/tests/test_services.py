"""Tests for PaymentService."""

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

from apps.core.constants import UserRole, OrderType, PaymentStatus, OrderStatus
from apps.products.models import Category, Product
from apps.orders.services import OrderService
from apps.orders.models import Order
from apps.payments.models import Payment
from apps.payments.services import PaymentService

User = get_user_model()


class PaymentServiceTests(TestCase):
    """Test payment service operations."""
    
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
        
        # Create product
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
        
        # Create order
        self.order = OrderService.create_order(
            buyer=self.farmer,
            seller=self.business,
            items_data=[{'product': self.product, 'quantity': 5}],
            order_type=OrderType.INPUT,
        )
        
        # Confirm order
        OrderService.confirm_order(self.order, self.business)
    
    def test_create_payment(self):
        """Test payment creation for order."""
        payment = PaymentService.create_payment(self.order)
        
        self.assertEqual(payment.order, self.order)
        self.assertEqual(payment.payer, self.farmer)
        self.assertEqual(payment.payee, self.business)
        self.assertEqual(payment.amount, self.order.total_amount)
        self.assertEqual(payment.status, PaymentStatus.PENDING)
    
    def test_process_payment(self):
        """Test payment processing."""
        payment = PaymentService.create_payment(self.order)
        result = PaymentService.process_payment(payment)
        
        payment.refresh_from_db()
        
        self.assertIn(result['success'], [True, False])
        if result['success']:
            self.assertEqual(payment.status, PaymentStatus.COMPLETED)
        else:
            self.assertEqual(payment.status, PaymentStatus.FAILED)