"""
Custom managers for Product and Harvest models.
"""

from django.db import models
from apps.core.managers import BaseQuerySet, BaseManager


class ProductQuerySet(BaseQuerySet):
    """Custom queryset for Product model."""
    
    def available(self):
        """Return available and in-stock products."""
        return self.filter(is_available=True, is_active=True, stock_quantity__gt=0)
    
    def out_of_stock(self):
        """Return out of stock products."""
        return self.filter(stock_quantity=0)
    
    def low_stock(self, threshold=10):
        """Return products with low stock."""
        return self.filter(stock_quantity__gt=0, stock_quantity__lte=threshold)
    
    def by_category(self, category):
        """Filter products by category."""
        return self.filter(category=category)
    
    def by_business(self, business_owner):
        """Filter products by business owner."""
        return self.filter(business_owner=business_owner)
    
    def featured(self):
        """Return featured products."""
        return self.filter(is_featured=True, is_available=True)
    
    def price_range(self, min_price, max_price):
        """Filter products by price range."""
        return self.filter(price_per_unit__gte=min_price, price_per_unit__lte=max_price)
    
    def search(self, query):
        """Search products by name or description."""
        return self.filter(
            models.Q(name__icontains=query) |
            models.Q(description__icontains=query) |
            models.Q(brand__icontains=query) |
            models.Q(category__name__icontains=query)
        )


class ProductManager(BaseManager):
    """Custom manager for Product."""
    
    def get_queryset(self):
        return ProductQuerySet(self.model, using=self._db).select_related(
            'category', 'business_owner'
        )
    
    def available(self):
        return self.get_queryset().available()
    
    def low_stock(self, threshold=10):
        return self.get_queryset().low_stock(threshold)
    
    def search(self, query):
        return self.get_queryset().search(query)


class HarvestQuerySet(BaseQuerySet):
    """Custom queryset for Harvest model."""
    
    def available(self):
        """Return available harvests."""
        return self.filter(is_available=True, is_active=True, quantity_available__gt=0)
    
    def by_category(self, category):
        """Filter harvests by category."""
        return self.filter(category=category)
    
    def by_farmer(self, farmer):
        """Filter harvests by farmer."""
        return self.filter(farmer=farmer)
    
    def by_quality(self, quality_grade):
        """Filter harvests by quality grade."""
        return self.filter(quality_grade=quality_grade)
    
    def price_range(self, min_price, max_price):
        """Filter harvests by price range."""
        return self.filter(price_per_unit__gte=min_price, price_per_unit__lte=max_price)
    
    def recent_harvests(self, days=30):
        """Return harvests from recent days."""
        from django.utils import timezone
        cutoff = timezone.now().date() - timezone.timedelta(days=days)
        return self.filter(harvest_date__gte=cutoff)
    
    def search(self, query):
        """Search harvests by crop name or description."""
        return self.filter(
            models.Q(crop_name__icontains=query) |
            models.Q(description__icontains=query) |
            models.Q(variety__icontains=query) |
            models.Q(category__name__icontains=query)
        )


class HarvestManager(BaseManager):
    """Custom manager for Harvest."""
    
    def get_queryset(self):
        return HarvestQuerySet(self.model, using=self._db).select_related(
            'category', 'farmer'
        )
    
    def available(self):
        return self.get_queryset().available()
    
    def search(self, query):
        return self.get_queryset().search(query)