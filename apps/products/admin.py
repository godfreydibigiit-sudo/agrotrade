"""Admin configuration for Products app."""

from django.contrib import admin
from apps.products.models import Category, Product, Harvest


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Admin for Category model."""
    list_display = ['name', 'category_type', 'slug', 'is_featured', 'is_active']
    list_filter = ['category_type', 'is_featured', 'is_active']
    search_fields = ['name']
    prepopulated_fields = {'slug': ('name',)}
    ordering = ['category_type', 'name']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Admin for Product (Input) model."""
    list_display = [
        'name', 'category', 'business_owner', 'price_per_unit',
        'stock_quantity', 'is_available', 'created_at'
    ]
    list_filter = ['category', 'is_available', 'is_featured', 'created_at']
    search_fields = ['name', 'description', 'business_owner__email']
    raw_id_fields = ['business_owner']
    readonly_fields = ['slug', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('category', 'name', 'slug', 'description', 'brand')
        }),
        ('Business Owner', {
            'fields': ('business_owner',)
        }),
        ('Pricing & Stock', {
            'fields': ('price_per_unit', 'unit', 'stock_quantity', 
                      'min_order_quantity', 'max_order_quantity')
        }),
        ('Additional Info', {
            'fields': ('manufacturer', 'weight', 'expiry_date', 'image')
        }),
        ('Status', {
            'fields': ('is_available', 'is_featured')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Harvest)
class HarvestAdmin(admin.ModelAdmin):
    """Admin for Harvest (Output) model."""
    list_display = [
        'crop_name', 'variety', 'farmer', 'quality_grade',
        'quantity_available', 'price_per_unit', 'is_available'
    ]
    list_filter = ['quality_grade', 'is_available', 'category', 'harvest_date']
    search_fields = ['crop_name', 'variety', 'farmer__email']
    raw_id_fields = ['farmer']
    readonly_fields = ['slug', 'created_at', 'updated_at']