"""Tests for Product and Harvest models."""

from django.test import TestCase
from django.contrib.auth import get_user_model
from apps.products.models import Category, Product, Harvest
from apps.core.constants import UserRole

User = get_user_model()


class ProductModelTests(TestCase):
    """Test Product model."""
    
    def setUp(self):
        # Create business user
        self.business_user = User.objects.create_user(
            email='business@test.com',
            username='business',
            password='testpass123',
            role=UserRole.BUSINESS_OWNER,
        )
        
        # Create category
        self.category = Category.objects.create(
            name='Fertilizers',
            slug='fertilizers',
            category_type='INPUT',
        )
        
        # Create product
        self.product = Product.objects.create(
            category=self.category,
            business_owner=self.business_user,
            name='NPK Fertilizer',
            price_per_unit=50000,
            stock_quantity=100,
        )
    
    def test_product_creation(self):
        """Test product is created correctly."""
        self.assertEqual(self.product.name, 'NPK Fertilizer')
        self.assertEqual(self.product.price_per_unit, 50000)
        self.assertEqual(self.product.stock_quantity, 100)
        self.assertTrue(self.product.is_available)
    
    def test_product_slug_generation(self):
        """Test slug is auto-generated."""
        self.assertIsNotNone(self.product.slug)
        self.assertIn('npk-fertilizer', self.product.slug)
    
    def test_product_availability(self):
        """Test product availability based on stock."""
        self.product.stock_quantity = 0
        self.product.save()
        self.assertFalse(self.product.is_available)
    
    def test_total_value(self):
        """Test total inventory value calculation."""
        expected_value = 50000 * 100
        self.assertEqual(self.product.total_value, expected_value)