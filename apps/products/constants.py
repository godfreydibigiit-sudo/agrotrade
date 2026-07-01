"""Constants for Products app."""

from apps.core.constants import ProductCategory, QualityGrade, MeasurementUnit

# Product availability status
PRODUCT_STATUS_CHOICES = [
    ('AVAILABLE', 'Available'),
    ('OUT_OF_STOCK', 'Out of Stock'),
    ('DISCONTINUED', 'Discontinued'),
]

# Pricing period
PRICING_PERIOD = [
    ('PER_UNIT', 'Per Unit'),
    ('PER_KG', 'Per Kilogram'),
    ('PER_BAG', 'Per Bag'),
    ('PER_TON', 'Per Ton'),
    ('PER_LITER', 'Per Liter'),
]

# Default product image paths
DEFAULT_PRODUCT_IMAGE = 'products/default-product.png'
DEFAULT_HARVEST_IMAGE = 'products/default-harvest.png'