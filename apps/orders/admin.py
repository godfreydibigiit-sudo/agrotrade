"""Admin configuration for Orders app."""
from django.contrib import admin
from apps.orders.models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['subtotal', 'created_at']
    fields = ['product', 'harvest', 'quantity', 'unit_price', 'subtotal']
    raw_id_fields = ['product', 'harvest']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'order_type_badge', 'buyer_email', 'seller_email', 'status_badge', 'total_amount', 'created_at']
    list_filter = ['order_type', 'status', 'created_at']
    search_fields = ['order_number', 'buyer__email', 'seller__email']
    readonly_fields = ['order_number', 'created_at', 'updated_at']
    raw_id_fields = ['buyer', 'seller']
    inlines = [OrderItemInline]
    date_hierarchy = 'created_at'
    list_per_page = 25
    
    def buyer_email(self, obj):
        return obj.buyer.email
    buyer_email.short_description = 'Buyer'
    
    def seller_email(self, obj):
        return obj.seller.email
    seller_email.short_description = 'Seller'
    
    def order_type_badge(self, obj):
        colors = {
            'INPUT': ('#DBEAFE', '#1E40AF', '📦 Input'),
            'OUTPUT': ('#D1FAE5', '#065F46', '🌾 Output'),
        }
        bg, color, label = colors.get(obj.order_type, ('#F1F5F9', '#475569', obj.order_type))
        from django.utils.html import format_html
        return format_html(
            '<span style="background: {}; color: {}; padding: 4px 10px; border-radius: 20px; font-size: 0.75rem; font-weight: 500;">{}</span>',
            bg, color, label
        )
    order_type_badge.short_description = 'Type'
    
    def status_badge(self, obj):
        colors = {
            'PENDING': ('#FEF3C7', '#92400E', '⏳ Pending'),
            'CONFIRMED': ('#DBEAFE', '#1E40AF', '✅ Confirmed'),
            'PROCESSING': ('#E0E7FF', '#3730A3', '🔄 Processing'),
            'DELIVERED': ('#D1FAE5', '#065F46', '🚚 Delivered'),
            'COMPLETED': ('#D1FAE5', '#065F46', '✔️ Completed'),
            'CANCELLED': ('#FEE2E2', '#991B1B', '❌ Cancelled'),
        }
        bg, color, label = colors.get(obj.status, ('#F1F5F9', '#475569', obj.status))
        from django.utils.html import format_html
        return format_html(
            '<span style="background: {}; color: {}; padding: 4px 10px; border-radius: 20px; font-size: 0.75rem; font-weight: 500;">{}</span>',
            bg, color, label
        )
    status_badge.short_description = 'Status'