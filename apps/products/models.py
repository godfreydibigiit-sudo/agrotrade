"""
Product models for AgroTrade marketplace.

Models:
- Category: Product categories (inputs & outputs)
- Product: Agricultural inputs listed by business owners
- Harvest: Agricultural outputs listed by farmers
"""

from django.db import models
from django.urls import reverse
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth import get_user_model

from apps.core.models import BaseModel
from apps.core.constants import MeasurementUnit, QualityGrade
from apps.core.utils import generate_unique_slug, get_file_upload_path
from apps.products.managers import ProductManager, HarvestManager

User = get_user_model()


class Category(BaseModel):
    """
    Product category model.
    
    Organizes both agricultural inputs and outputs into categories.
    """
    
    class Meta:
        db_table = 'products_category'
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'
        ordering = ['name']
    
    name = models.CharField(
        max_length=100,
        unique=True,
        help_text='Category name'
    )
    
    slug = models.SlugField(
        max_length=100,
        unique=True,
        help_text='URL-friendly category name'
    )
    
    category_type = models.CharField(
        max_length=20,
        choices=[('INPUT', 'Agricultural Input'), ('OUTPUT', 'Agricultural Output')],
        help_text='Whether this category is for inputs or outputs'
    )
    
    description = models.TextField(
        blank=True,
        help_text='Category description'
    )
    
    icon = models.CharField(
        max_length=50,
        blank=True,
        help_text='Font Awesome icon class for this category'
    )
    
    image = models.ImageField(
        upload_to='categories/',
        null=True,
        blank=True,
        help_text='Category image'
    )
    
    is_featured = models.BooleanField(
        default=False,
        help_text='Featured categories appear on homepage'
    )
    
    def __str__(self):
        return f"{self.name} ({self.get_category_type_display()})"
    
    def save(self, *args, **kwargs):
        """Auto-generate slug from name."""
        if not self.slug:
            self.slug = generate_unique_slug(self, 'name', 'slug')
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        if self.category_type == 'INPUT':
            return reverse('products:input_list_by_category', kwargs={'slug': self.slug})
        return reverse('products:output_list_by_category', kwargs={'slug': self.slug})
    
    @property
    def active_products_count(self):
        """Count of active products in this category."""
        if self.category_type == 'INPUT':
            return self.products.filter(is_available=True, is_active=True).count()
        return self.harvests.filter(is_available=True, is_active=True).count()


class Product(BaseModel):
    """
    Agricultural input product model.
    
    Listed by Business Owners for farmers to purchase.
    """
    
    # =========================================================================
    # CUSTOM MANAGER - THIS WAS MISSING!
    # =========================================================================
    objects = ProductManager()
    
    class Meta:
        db_table = 'products_product'
        verbose_name = 'Product (Input)'
        verbose_name_plural = 'Products (Inputs)'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['category', 'business_owner']),
            models.Index(fields=['is_available']),
            models.Index(fields=['price_per_unit']),
        ]
    
    # Relations
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='products',
        limit_choices_to={'category_type': 'INPUT'},
        help_text='Product category'
    )
    
    business_owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='products',
        limit_choices_to={'role': 'BUSINESS_OWNER'},
        help_text='Business owner listing this product'
    )
    
    # Basic info
    name = models.CharField(
        max_length=255,
        help_text='Product name'
    )
    
    slug = models.SlugField(
        max_length=255,
        unique=True,
        help_text='URL-friendly product name'
    )
    
    description = models.TextField(
        blank=True,
        help_text='Detailed product description'
    )
    
    brand = models.CharField(
        max_length=255,
        blank=True,
        help_text='Product brand/manufacturer'
    )
    
    # Pricing & Quantity
    price_per_unit = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        help_text='Price per unit in TZS'
    )
    
    unit = models.CharField(
        max_length=50,
        choices=MeasurementUnit.choices,
        default=MeasurementUnit.KG,
        help_text='Unit of measurement'
    )
    
    stock_quantity = models.PositiveIntegerField(
        default=0,
        help_text='Current available stock'
    )
    
    min_order_quantity = models.PositiveIntegerField(
        default=1,
        help_text='Minimum order quantity'
    )
    
    max_order_quantity = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text='Maximum order quantity (leave blank for no limit)'
    )
    
    # Status flags
    is_available = models.BooleanField(
        default=True,
        db_index=True,
        help_text='Is this product currently available?'
    )
    
    is_featured = models.BooleanField(
        default=False,
        help_text='Featured products appear on homepage'
    )
    
    # Media
    image = models.ImageField(
        upload_to='products/',
        null=True,
        blank=True,
        help_text='Product image'
    )
    
    # Additional info
    expiry_date = models.DateField(
        null=True,
        blank=True,
        help_text='Expiry date (if applicable)'
    )
    
    manufacturer = models.CharField(
        max_length=255,
        blank=True,
        help_text='Product manufacturer'
    )
    
    weight = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text='Product weight per unit'
    )
    
    def __str__(self):
        return f"{self.name} - {self.business_owner.business_profile.business_name if hasattr(self.business_owner, 'business_profile') else self.business_owner.email}"
    
    def save(self, *args, **kwargs):
        """Auto-generate slug and update availability."""
        if not self.slug:
            self.slug = generate_unique_slug(self, 'name', 'slug')
        
        # Auto-update availability based on stock
        if self.stock_quantity == 0:
            self.is_available = False
        
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        return reverse('products:input_detail', kwargs={'slug': self.slug})
    
    @property
    def is_in_stock(self):
        """Check if product is in stock."""
        return self.stock_quantity > 0
    
    @property
    def is_low_stock(self):
        """Check if product stock is low (≤ 10)."""
        return 0 < self.stock_quantity <= 10
    
    @property
    def formatted_price(self):
        """Return formatted price string."""
        return f"TZS {self.price_per_unit:,.2f} per {self.get_unit_display()}"
    
    @property
    def total_value(self):
        """Calculate total inventory value."""
        return self.price_per_unit * self.stock_quantity
    
    def update_stock(self, quantity_change: int):
        """
        Update stock quantity.
        
        Args:
            quantity_change: Positive to add, negative to remove
        """
        self.stock_quantity += quantity_change
        if self.stock_quantity < 0:
            self.stock_quantity = 0
        self.save(update_fields=['stock_quantity', 'is_available', 'updated_at'])


class Harvest(BaseModel):
    """
    Agricultural output/harvest model.
    
    Listed by Farmers for business owners to purchase.
    """
    
    # =========================================================================
    # CUSTOM MANAGER - THIS WAS MISSING!
    # =========================================================================
    objects = HarvestManager()
    
    class Meta:
        db_table = 'products_harvest'
        verbose_name = 'Harvest (Output)'
        verbose_name_plural = 'Harvests (Outputs)'
        ordering = ['-harvest_date']
        indexes = [
            models.Index(fields=['category', 'farmer']),
            models.Index(fields=['is_available']),
            models.Index(fields=['quality_grade']),
        ]
    
    # Relations
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='harvests',
        limit_choices_to={'category_type': 'OUTPUT'},
        help_text='Crop category'
    )
    
    farmer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='harvests',
        limit_choices_to={'role': 'FARMER'},
        help_text='Farmer listing this harvest'
    )
    
    # Basic info
    crop_name = models.CharField(
        max_length=255,
        help_text='Name of the crop'
    )
    
    slug = models.SlugField(
        max_length=255,
        unique=True,
        help_text='URL-friendly crop name'
    )
    
    description = models.TextField(
        blank=True,
        help_text='Description of the harvest'
    )
    
    variety = models.CharField(
        max_length=255,
        blank=True,
        help_text='Crop variety (e.g., Pishori Rice, Katumani Maize)'
    )
    
    # Quantity & Pricing
    quantity_available = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        help_text='Total quantity available for sale'
    )
    
    unit = models.CharField(
        max_length=50,
        choices=MeasurementUnit.choices,
        default=MeasurementUnit.KG,
        help_text='Unit of measurement'
    )
    
    price_per_unit = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        help_text='Price per unit in TZS'
    )
    
    # Quality
    quality_grade = models.CharField(
        max_length=20,
        choices=QualityGrade.choices,
        default=QualityGrade.GRADE_A,
        help_text='Quality grade of the harvest'
    )
    
    moisture_content = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        help_text='Moisture content percentage'
    )
    
    # Dates
    harvest_date = models.DateField(
        help_text='Date of harvest'
    )
    
    # Status
    is_available = models.BooleanField(
        default=True,
        db_index=True,
        help_text='Is this harvest still available?'
    )
    
    is_negotiable = models.BooleanField(
        default=False,
        help_text='Is the price negotiable?'
    )
    
    # Media
    image = models.ImageField(
        upload_to='harvests/',
        null=True,
        blank=True,
        help_text='Harvest/crop image'
    )
    
    # Location
    pickup_location = models.CharField(
        max_length=255,
        blank=True,
        help_text='Location where harvest can be picked up'
    )
    
    def __str__(self):
        return f"{self.crop_name} - {self.farmer.get_full_name()}"
    
    def save(self, *args, **kwargs):
        """Auto-generate slug."""
        if not self.slug:
            self.slug = generate_unique_slug(self, 'crop_name', 'slug')
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        return reverse('products:output_detail', kwargs={'slug': self.slug})
    
    @property
    def is_in_stock(self):
        """Check if harvest is still available."""
        return self.quantity_available > 0 and self.is_available
    
    @property
    def formatted_price(self):
        """Return formatted price string."""
        return f"TZS {self.price_per_unit:,.2f} per {self.get_unit_display()}"
    
    @property
    def total_value(self):
        """Calculate total harvest value."""
        return self.price_per_unit * self.quantity_available