"""
Custom managers for Order model.
"""

from django.db import models
from django.utils import timezone
from datetime import timedelta

from apps.core.managers import BaseQuerySet, BaseManager
from apps.core.constants import OrderStatus, OrderType


class OrderQuerySet(BaseQuerySet):
    """Custom queryset for Order model."""
    
    def for_user(self, user):
        """Get orders where user is either buyer or seller."""
        return self.filter(
            models.Q(buyer=user) | models.Q(seller=user)
        )
    
    def as_buyer(self, user):
        """Get orders where user is the buyer."""
        return self.filter(buyer=user)
    
    def as_seller(self, user):
        """Get orders where user is the seller."""
        return self.filter(seller=user)
    
    def pending(self):
        """Get pending orders."""
        return self.filter(status=OrderStatus.PENDING)
    
    def confirmed(self):
        """Get confirmed orders."""
        return self.filter(status=OrderStatus.CONFIRMED)
    
    def processing(self):
        """Get orders in processing."""
        return self.filter(status=OrderStatus.PROCESSING)
    
    def delivered(self):
        """Get delivered orders."""
        return self.filter(status=OrderStatus.DELIVERED)
    
    def completed(self):
        """Get completed orders."""
        return self.filter(status=OrderStatus.COMPLETED)
    
    def cancelled(self):
        """Get cancelled orders."""
        return self.filter(status=OrderStatus.CANCELLED)
    
    def active(self):
        """Get active (non-final) orders."""
        return self.exclude(
            status__in=[OrderStatus.COMPLETED, OrderStatus.CANCELLED]
        )
    
    def input_orders(self):
        """Get input orders only."""
        return self.filter(order_type=OrderType.INPUT)
    
    def output_orders(self):
        """Get output orders only."""
        return self.filter(order_type=OrderType.OUTPUT)
    
    def needs_attention(self, user):
        """
        Get orders that need the user's attention.
        - Seller: PENDING orders
        - Buyer: DELIVERED orders
        """
        return self.filter(
            models.Q(seller=user, status=OrderStatus.PENDING) |
            models.Q(buyer=user, status=OrderStatus.DELIVERED)
        )
    
    def created_between(self, start_date, end_date):
        """Get orders created between dates."""
        return self.filter(created_at__date__gte=start_date, created_at__date__lte=end_date)
    
    def this_month(self):
        """Get orders created this month."""
        today = timezone.now().date()
        return self.filter(
            created_at__month=today.month,
            created_at__year=today.year
        )
    
    def with_relations(self):
        """Eager load related fields for performance."""
        return self.select_related(
            'buyer', 'seller',
            'buyer__farmer_profile',
            'buyer__business_profile',
            'seller__farmer_profile',
            'seller__business_profile',
        ).prefetch_related(
            'items__product',
            'items__harvest',
        )


class OrderManager(BaseManager):
    """Custom manager for Order."""
    
    def get_queryset(self):
        return OrderQuerySet(self.model, using=self._db)
    
    def for_user(self, user):
        return self.get_queryset().for_user(user)
    
    def as_buyer(self, user):
        return self.get_queryset().as_buyer(user)
    
    def as_seller(self, user):
        return self.get_queryset().as_seller(user)
    
    def pending(self):
        return self.get_queryset().pending()
    
    def completed(self):
        return self.get_queryset().completed()
    
    def active(self):
        return self.get_queryset().active()
    
    def needs_attention(self, user):
        return self.get_queryset().needs_attention(user)
    
    def with_relations(self):
        return self.get_queryset().with_relations()
    
    def this_month(self):
        return self.get_queryset().this_month()