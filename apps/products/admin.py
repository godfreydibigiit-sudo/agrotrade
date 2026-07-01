"""Admin configuration for Products app."""
from django.contrib import admin
from apps.products.models import Category, Product, Harvest


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'category_type_badge', 'slug', 'is_featured', 'is_active', 'product_count']
    list_filter = ['category_type', 'is_featured', 'is_active']
    search_fields = ['name']
    prepopulated_fields = {'slug': ('name',)}
    ordering = ['category_type', 'name']
    list_per_page = 25
    
    def category_type_badge(self, obj):
        colors = {
            'INPUT': ('#DBEAFE', '#1E40AF', '📦 Input'),
            'OUTPUT': ('#D1FAE5', '#065F46', '🌾 Output'),
        }
        bg, color, label = colors.get(obj.category_type, ('#F1F5F9', '#475569', obj.category_type))
        from django.utils.html import format_html
        return format_html(
            '<span style="background: {}; color: {}; padding: 4px 10px; border-radius: 20px; font-size: 0.75rem; font-weight: 500;">{}</span>',
            bg, color, label
        )
    category_type_badge.short_description = 'Type'
    
    def product_count(self, obj):
        return obj.active_products_count
    product_count.short_description = 'Products'


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'business_owner_email', 'price_per_unit', 'stock_badge', 'is_available']
    list_filter = ['category', 'is_available', 'is_featured', 'created_at']
    search_fields = ['name', 'description', 'business_owner__email']
    raw_id_fields = ['business_owner']
    readonly_fields = ['slug', 'created_at', 'updated_at']
    list_per_page = 25
    
    def business_owner_email(self, obj):
        return obj.business_owner.email
    business_owner_email.short_description = 'Business Owner'
    
    def stock_badge(self, obj):
        if obj.stock_quantity > 20:
            bg, color, label = '#D1FAE5', '#065F46', f'✅ {obj.stock_quantity}'
        elif obj.stock_quantity > 0:
            bg, color, label = '#FEF3C7', '#92400E', f'⚠️ {obj.stock_quantity}'
        else:
            bg, color, label = '#FEE2E2', '#991B1B', '❌ Out'
        from django.utils.html import format_html
        return format_html(
            '<span style="background: {}; color: {}; padding: 4px 10px; border-radius: 20px; font-size: 0.75rem; font-weight: 500;">{}</span>',
            bg, color, label
        )
    stock_badge.short_description = 'Stock'


@admin.register(Harvest)
class HarvestAdmin(admin.ModelAdmin):
    list_display = ['crop_name', 'variety', 'farmer_email', 'quality_badge', 'quantity_available', 'price_per_unit']
    list_filter = ['quality_grade', 'is_available', 'category', 'harvest_date']
    search_fields = ['crop_name', 'variety', 'farmer__email']
    raw_id_fields = ['farmer']
    readonly_fields = ['slug', 'created_at', 'updated_at']
    list_per_page = 25
    
    def farmer_email(self, obj):
        return obj.farmer.email
    farmer_email.short_description = 'Farmer'
    
    def quality_badge(self, obj):
        colors = {
            'PREMIUM': ('#FEF3C7', '#92400E', '⭐ Premium'),
            'GRADE_A': ('#D1FAE5', '#065F46', '🅰️ Grade A'),
            'GRADE_B': ('#DBEAFE', '#1E40AF', '🅱️ Grade B'),
            'GRADE_C': ('#F1F5F9', '#475569', '©️ Grade C'),
        }
        bg, color, label = colors.get(obj.quality_grade, ('#F1F5F9', '#475569', obj.quality_grade))
        from django.utils.html import format_html
        return format_html(
            '<span style="background: {}; color: {}; padding: 4px 10px; border-radius: 20px; font-size: 0.75rem; font-weight: 500;">{}</span>',
            bg, color, label
        )
    quality_badge.short_description = 'Quality'