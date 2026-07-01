"""
User models for AgroTrade.

Custom User model with role-based profiles.
Uses email for authentication instead of username.
"""

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.core.validators import MinLengthValidator

from apps.core.models import BaseModel
from apps.core.constants import UserRole
from apps.users.managers import UserManager
from apps.users.validators import (
    PhoneNumberValidator,
    BusinessLicenseValidator,
    validate_business_license_file,
    validate_farm_size,
)
from apps.users.constants import BUSINESS_CATEGORIES, FARM_SIZE_UNITS


class User(AbstractUser, BaseModel):
    """
    Custom User model for AgroTrade.
    
    Extends Django's AbstractUser to add:
    - Role-based user types (Farmer, Business Owner, Admin)
    - Phone number
    - Location
    - Profile relationship
    
    Email is the primary identifier for authentication.
    """
    
    class Meta:
        db_table = 'users_user'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-date_joined']
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['role']),
            models.Index(fields=['phone_number']),
        ]
    
    # Role field
    role = models.CharField(
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.FARMER,
        db_index=True,
        help_text='User role determines permissions and dashboard access'
    )
    
    # Contact information
    phone_number = models.CharField(
        max_length=17,
        unique=True,
        null=True,
        blank=True,
        validators=[PhoneNumberValidator()],
        help_text='Enter phone number in format: +255XXXXXXXXX'
    )
    
    # Location
    location = models.CharField(
        max_length=255,
        blank=True,
        help_text='City, Region, or District'
    )
    
    # Override email field to be required and unique
    email = models.EmailField(
        unique=True,
        db_index=True,
        error_messages={
            'unique': 'A user with this email address already exists.',
        }
    )
    
    # Use email for authentication
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']
    
    # Custom manager
    objects = UserManager()
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.get_role_display()})"
    
    def get_absolute_url(self):
        """Return URL to user's profile page."""
        if self.role == UserRole.FARMER:
            return reverse('users:farmer_profile', kwargs={'pk': self.pk})
        elif self.role == UserRole.BUSINESS_OWNER:
            return reverse('users:business_profile', kwargs={'pk': self.pk})
        return reverse('users:profile')
    
    @property
    def is_farmer(self):
        """Check if user is a farmer."""
        return self.role == UserRole.FARMER
    
    @property
    def is_business_owner(self):
        """Check if user is a business owner."""
        return self.role == UserRole.BUSINESS_OWNER
    
    @property
    def profile(self):
        """Get the appropriate profile based on role."""
        if self.is_farmer:
            return self.farmer_profile
        elif self.is_business_owner:
            return self.business_profile
        return None
    
    @property
    def full_location(self):
        """Return formatted location string."""
        if self.location:
            return self.location
        return 'Location not set'
    
    def get_dashboard_url(self):
        """Get the dashboard URL based on user role."""
        dashboard_urls = {
            UserRole.FARMER: 'core:farmer_dashboard',
            UserRole.BUSINESS_OWNER: 'core:business_dashboard',
            UserRole.ADMIN: 'admin:index',
        }
        url_name = dashboard_urls.get(self.role, 'core:home')
        return reverse(url_name)
    
    # Inside apps/users/models.py, add to the User class:

def save(self, *args, **kwargs):
    """
    Safety net: Ensure username is NEVER saved as empty.
    Generates a username if one doesn't exist.
    """
    if not self.username:
        import re
        import uuid
        
        # Generate username from available data
        if self.email:
            base = self.email.split('@')[0].lower()
        elif self.first_name and self.last_name:
            base = f"{self.first_name}{self.last_name}".lower()
        elif self.first_name:
            base = self.first_name.lower()
        else:
            base = 'user'
        
        # Clean the base
        base = re.sub(r'[^a-z0-9]', '', base)[:25]
        
        if len(base) < 3:
            base = f"user{base}"
        
        # Ensure uniqueness
        username = base
        counter = 1
        
        while User.objects.filter(username=username).exclude(pk=self.pk).exists():
            username = f"{base}{counter}"
            counter += 1
            
            # Failsafe: prevent infinite loop
            if counter > 100:
                username = f"{base}{uuid.uuid4().hex[:8]}"
                break
        
        self.username = username
    
    super().save(*args, **kwargs)


class FarmerProfile(BaseModel):
    """
    Extended profile for Farmer users.
    
    Contains farming-specific information:
    - Farm details
    - Crops grown
    - Farming experience
    """
    
    class Meta:
        db_table = 'users_farmer_profile'
        verbose_name = 'Farmer Profile'
        verbose_name_plural = 'Farmer Profiles'
    
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='farmer_profile',
        primary_key=False,
    )
    
    farm_name = models.CharField(
        max_length=255,
        blank=True,
        help_text='Name of your farm (optional)'
    )
    
    farm_size = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[validate_farm_size],
        help_text='Total farm size in acres/hectares'
    )
    
    farm_size_unit = models.CharField(
        max_length=20,
        choices=FARM_SIZE_UNITS,
        default='ACRES',
        help_text='Unit of measurement for farm size'
    )
    
    crops_grown = models.TextField(
        blank=True,
        help_text='List the main crops you grow, separated by commas'
    )
    
    farming_experience_years = models.PositiveIntegerField(
        default=0,
        help_text='Years of farming experience'
    )
    
    profile_picture = models.ImageField(
        upload_to='profiles/farmers/',
        null=True,
        blank=True,
        help_text='Upload a profile picture'
    )
    
    address = models.TextField(
        blank=True,
        help_text='Your physical address or farm location'
    )
    
    is_organic_farmer = models.BooleanField(
        default=False,
        help_text='Do you practice organic farming?'
    )
    
    has_irrigation = models.BooleanField(
        default=False,
        help_text='Do you have irrigation systems?'
    )
    
    def __str__(self):
        return f"Farmer Profile: {self.user.get_full_name()}"
    
    def get_absolute_url(self):
        return reverse('users:farmer_profile', kwargs={'pk': self.pk})
    
    @property
    def crops_list(self):
        """Return crops as a list."""
        if not self.crops_grown:
            return []
        return [crop.strip().title() for crop in self.crops_grown.split(',') if crop.strip()]
    
    @property
    def active_harvests_count(self):
        """Get count of active harvest listings."""
        try:
            return self.user.harvests.filter(
                is_available=True,
                is_active=True
            ).count()
        except Exception:
            return 0
    
    @property
    def total_sales_count(self):
        """Get total number of sales made."""
        try:
            return self.user.sold_orders.filter(
                status='COMPLETED'
            ).count()
        except Exception:
            return 0


class BusinessProfile(BaseModel):
    """
    Extended profile for Business Owner users.
    
    Contains business-specific information:
    - Business registration details
    - License verification
    - Business categories
    """
    
    class Meta:
        db_table = 'users_business_profile'
        verbose_name = 'Business Profile'
        verbose_name_plural = 'Business Profiles'
    
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='business_profile',
        primary_key=False,
    )
    
    business_name = models.CharField(
        max_length=255,
        help_text='Registered business name'
    )
    
    business_license_number = models.CharField(
        max_length=100,
        unique=True,
        validators=[BusinessLicenseValidator()],
        help_text='Official business registration/license number'
    )
    
    license_document = models.FileField(
        upload_to='licenses/',
        validators=[validate_business_license_file],
        help_text='Upload business license document (PDF, JPG, PNG - Max 5MB)',
        null=True,
        blank=True,
    )
    
    business_address = models.TextField(
        help_text='Physical business address'
    )
    
    business_type = models.CharField(
        max_length=100,
        help_text='Type of agricultural business (e.g., Input Supplier, Grain Trader)'
    )
    
    categories = models.JSONField(
        default=list,
        blank=True,
        help_text='Product categories this business deals in'
    )
    
    is_verified = models.BooleanField(
        default=False,
        db_index=True,
        help_text='Has the business license been verified?'
    )
    
    verified_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text='When the business was verified'
    )
    
    verified_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_businesses',
        help_text='Admin who verified this business'
    )
    
    profile_picture = models.ImageField(
        upload_to='profiles/businesses/',
        null=True,
        blank=True,
        help_text='Upload business logo or profile picture'
    )
    
    website = models.URLField(
        max_length=255,
        blank=True,
        help_text='Business website (optional)'
    )
    
    tax_id = models.CharField(
        max_length=100,
        blank=True,
        help_text='Tax Identification Number (TIN)'
    )
    
    years_in_business = models.PositiveIntegerField(
        default=0,
        help_text='How many years has this business been operating?'
    )
    
    def __str__(self):
        return f"Business Profile: {self.business_name}"
    
    def get_absolute_url(self):
        return reverse('users:business_profile', kwargs={'pk': self.pk})
    
    def verify(self, verified_by_user):
        """Verify the business license."""
        self.is_verified = True
        self.verified_at = timezone.now()
        self.verified_by = verified_by_user
        self.save(update_fields=['is_verified', 'verified_at', 'verified_by'])
    
    def unverify(self):
        """Remove business verification."""
        self.is_verified = False
        self.verified_at = None
        self.verified_by = None
        self.save(update_fields=['is_verified', 'verified_at', 'verified_by'])
    
    @property
    def is_license_uploaded(self):
        """Check if license document is uploaded."""
        return bool(self.license_document)
    
    @property
    def active_products_count(self):
        """Get count of active product listings."""
        try:
            return self.user.products.filter(
                is_available=True,
                is_active=True
            ).count()
        except Exception:
            return 0
    
    @property
    def total_sales_count(self):
        """Get total number of sales made."""
        try:
            return self.user.sold_orders.filter(
                status='COMPLETED'
            ).count()
        except Exception:
            return 0
    
    @property
    def low_stock_products_count(self):
        """Get count of products with low stock (≤10)."""
        try:
            return self.user.products.filter(
                is_active=True,
                stock_quantity__lte=10
            ).count()
        except Exception:
            return 0