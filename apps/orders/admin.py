"""Admin configuration for Orders app."""

from django.contrib import admin
from apps.orders.models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    """Inline for order items."""
    model = OrderItem
    extra = 0
    readonly_fields = ['subtotal', 'created_at']
    fields = ['product', 'harvest', 'quantity', 'unit_price', 'subtotal']
    raw_id_fields = ['product', 'harvest']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Admin for Order model."""
    list_display = [
        'order_number', 'order_type', 'buyer', 'seller',
        'status', 'total_amount', 'created_at'
    ]
    list_filter = ['order_type', 'status', 'created_at']
    search_fields = ['order_number', 'buyer__email', 'seller__email']
    readonly_fields = ['order_number', 'created_at', 'updated_at']
    raw_id_fields = ['buyer', 'seller']
    inlines = [OrderItemInline]
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Order Information', {
            'fields': ('order_number', 'order_type', 'status')
        }),
        ('Parties', {
            'fields': ('buyer', 'seller')
        }),
        ('Financial', {
            'fields': ('total_amount',)
        }),
        ('Notes', {
            'fields': ('buyer_notes', 'seller_notes', 'cancellation_reason')
        }),
        ('Key Dates', {
            'fields': (
                'confirmed_at', 'processed_at', 'delivered_at',
                'completed_at', 'cancelled_at'
            ),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['mark_as_completed', 'mark_as_cancelled']
    
    def mark_as_completed(self, request, queryset):
        """Admin action to mark orders as completed."""
        for order in queryset:
            if order.status == 'DELIVERED':
                order.status = 'COMPLETED'
                from django.utils import timezone
                order.completed_at = timezone.now()
                order.save()
        self.message_user(request, f'{queryset.count()} orders marked as completed.')
    mark_as_completed.short_description = 'Mark selected orders as completed'
    
    def mark_as_cancelled(self, request, queryset):
        """Admin action to cancel orders."""
        for order in queryset:
            if order.status not in ['COMPLETED', 'CANCELLED']:
                from apps.orders.services import OrderService
                OrderService._restore_inventory(order)
                order.status = 'CANCELLED'
                from django.utils import timezone
                order.cancelled_at = timezone.now()
                order.cancellation_reason = 'Cancelled by admin'
                order.save()
        self.message_user(request, f'{queryset.count()} orders cancelled.')
    mark_as_cancelled.short_description = 'Cancel selected orders'


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    """Admin for OrderItem model."""
    list_display = ['order', 'item_name', 'quantity', 'unit_price', 'subtotal']
    search_fields = ['order__order_number']
    raw_id_fields = ['order', 'product', 'harvest']