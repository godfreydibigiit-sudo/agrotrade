"""
Custom model managers for AgroTrade application.

These managers provide reusable queryset methods that encapsulate
common query patterns and business logic.
"""

from django.db import models
from django.utils import timezone
from datetime import timedelta


class BaseQuerySet(models.QuerySet):
    """
    Base queryset with common utility methods.
    """
    
    def active(self):
        """Return only active records."""
        return self.filter(is_active=True)
    
    def inactive(self):
        """Return only inactive (soft-deleted) records."""
        return self.filter(is_active=False)
    
    def created_today(self):
        """Return records created today."""
        today = timezone.now().date()
        return self.filter(created_at__date=today)
    
    def created_this_week(self):
        """Return records created this week."""
        today = timezone.now().date()
        week_start = today - timedelta(days=today.weekday())
        return self.filter(created_at__date__gte=week_start)
    
    def created_this_month(self):
        """Return records created this month."""
        today = timezone.now().date()
        return self.filter(created_at__month=today.month, created_at__year=today.year)
    
    def recent(self, days=7):
        """Return records created in the last N days."""
        cutoff = timezone.now() - timedelta(days=days)
        return self.filter(created_at__gte=cutoff)


class BaseManager(models.Manager):
    """
    Base manager that uses BaseQuerySet.
    """
    
    def get_queryset(self):
        return BaseQuerySet(self.model, using=self._db)
    
    def active(self):
        return self.get_queryset().active()
    
    def inactive(self):
        return self.get_queryset().inactive()