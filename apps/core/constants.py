"""
Constants and enumerations used throughout the AgroTrade application.

All choices and constants should be defined here to maintain consistency
and make it easy to modify them in one place.
"""

from django.db import models


class UserRole(models.TextChoices):
    """User role definitions for the entire application."""
    
    FARMER = 'FARMER', 'Farmer'
    BUSINESS_OWNER = 'BUSINESS_OWNER', 'Business Owner'
    ADMIN = 'ADMIN', 'Administrator'


class OrderStatus(models.TextChoices):
    """Order status workflow states."""
    
    PENDING = 'PENDING', 'Pending'
    CONFIRMED = 'CONFIRMED', 'Confirmed'
    PROCESSING = 'PROCESSING', 'Processing'
    DELIVERED = 'DELIVERED', 'Delivered'
    COMPLETED = 'COMPLETED', 'Completed'
    CANCELLED = 'CANCELLED', 'Cancelled'
    
    @classmethod
    def active_statuses(cls):
        """Statuses that are considered active (not final)."""
        return [cls.PENDING, cls.CONFIRMED, cls.PROCESSING, cls.DELIVERED]
    
    @classmethod
    def final_statuses(cls):
        """Statuses that are considered final."""
        return [cls.COMPLETED, cls.CANCELLED]
    
    @classmethod
    def can_transition_to(cls, current_status):
        """
        Get valid next statuses based on current status.
        Defines the order lifecycle workflow.
        """
        transitions = {
            cls.PENDING: [cls.CONFIRMED, cls.CANCELLED],
            cls.CONFIRMED: [cls.PROCESSING, cls.CANCELLED],
            cls.PROCESSING: [cls.DELIVERED, cls.CANCELLED],
            cls.DELIVERED: [cls.COMPLETED, cls.CANCELLED],
            cls.COMPLETED: [],
            cls.CANCELLED: [],
        }
        return transitions.get(current_status, [])


class OrderType(models.TextChoices):
    """Type of order in the marketplace."""
    
    INPUT = 'INPUT', 'Input Order'  # Farmer buying from Business
    OUTPUT = 'OUTPUT', 'Output Order'  # Business buying from Farmer


class PaymentStatus(models.TextChoices):
    """Payment status definitions."""
    
    PENDING = 'PENDING', 'Pending'
    COMPLETED = 'COMPLETED', 'Completed'
    FAILED = 'FAILED', 'Failed'
    REFUNDED = 'REFUNDED', 'Refunded'


class NotificationType(models.TextChoices):
    """Types of in-app notifications."""
    
    ORDER_PLACED = 'ORDER_PLACED', 'New Order Placed'
    ORDER_CONFIRMED = 'ORDER_CONFIRMED', 'Order Confirmed'
    ORDER_PROCESSING = 'ORDER_PROCESSING', 'Order Processing'
    ORDER_DELIVERED = 'ORDER_DELIVERED', 'Order Delivered'
    ORDER_COMPLETED = 'ORDER_COMPLETED', 'Order Completed'
    ORDER_CANCELLED = 'ORDER_CANCELLED', 'Order Cancelled'
    PAYMENT_RECEIVED = 'PAYMENT_RECEIVED', 'Payment Received'
    PAYMENT_FAILED = 'PAYMENT_FAILED', 'Payment Failed'
    SYSTEM = 'SYSTEM', 'System Notification'


class ProductCategory(models.TextChoices):
    """Categories for agricultural inputs."""
    
    FERTILIZERS = 'FERTILIZERS', 'Fertilizers'
    SEEDS = 'SEEDS', 'Seeds'
    PESTICIDES = 'PESTICIDES', 'Pesticides'
    HERBICIDES = 'HERBICIDES', 'Herbicides'
    TOOLS = 'TOOLS', 'Farm Tools'
    EQUIPMENT = 'EQUIPMENT', 'Equipment'
    IRRIGATION = 'IRRIGATION', 'Irrigation'
    ANIMAL_FEED = 'ANIMAL_FEED', 'Animal Feed'
    VETERINARY = 'VETERINARY', 'Veterinary Supplies'
    PACKAGING = 'PACKAGING', 'Packaging Materials'


class QualityGrade(models.TextChoices):
    """Quality grades for agricultural outputs."""
    
    PREMIUM = 'PREMIUM', 'Premium'
    GRADE_A = 'GRADE_A', 'Grade A'
    GRADE_B = 'GRADE_B', 'Grade B'
    GRADE_C = 'GRADE_C', 'Grade C'


class MeasurementUnit(models.TextChoices):
    """Common measurement units in agriculture."""
    
    KG = 'KG', 'Kilogram'
    TON = 'TON', 'Ton'
    BAG = 'BAG', 'Bag'
    LITER = 'LITER', 'Liter'
    PIECE = 'PIECE', 'Piece'
    SACK = 'SACK', 'Sack'
    BUNDLE = 'BUNDLE', 'Bundle'
    CARTON = 'CARTON', 'Carton'