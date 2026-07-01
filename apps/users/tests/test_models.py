"""Tests for User models."""

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

from apps.core.constants import UserRole
from apps.users.models import FarmerProfile, BusinessProfile

User = get_user_model()


class UserModelTests(TestCase):
    """Test custom User model."""
    
    def setUp(self):
        self.user_data = {
            'email': 'testfarmer@example.com',
            'username': 'testfarmer',
            'first_name': 'John',
            'last_name': 'Doe',
            'password': 'TestPass123!',
            'role': UserRole.FARMER,
            'phone_number': '+255123456789',
            'location': 'Dar es Salaam',
        }
    
    def test_create_farmer_user(self):
        """Test creating a farmer user."""
        user = User.objects.create_user(**self.user_data)
        
        self.assertEqual(user.email, 'testfarmer@example.com')
        self.assertEqual(user.role, UserRole.FARMER)
        self.assertTrue(user.is_farmer)
        self.assertFalse(user.is_business_owner)
        self.assertTrue(hasattr(user, 'farmer_profile'))
        self.assertIsInstance(user.farmer_profile, FarmerProfile)
    
    def test_create_business_user(self):
        """Test creating a business owner user."""
        self.user_data['role'] = UserRole.BUSINESS_OWNER
        self.user_data['email'] = 'business@example.com'
        
        user = User.objects.create_user(**self.user_data)
        
        self.assertEqual(user.role, UserRole.BUSINESS_OWNER)
        self.assertTrue(user.is_business_owner)
        self.assertFalse(user.is_farmer)
        self.assertTrue(hasattr(user, 'business_profile'))
        self.assertIsInstance(user.business_profile, BusinessProfile)
    
    def test_email_normalization(self):
        """Test email is normalized to lowercase."""
        user = User.objects.create_user(
            email='TestUser@Example.COM',
            username='testuser',
            password='TestPass123!',
        )
        self.assertEqual(user.email, 'testuser@example.com')
    
    def test_email_uniqueness(self):
        """Test email uniqueness constraint."""
        User.objects.create_user(**self.user_data)
        
        with self.assertRaises(Exception):
            User.objects.create_user(
                email='testfarmer@example.com',
                username='anotherfarmer',
                password='TestPass123!',
            )