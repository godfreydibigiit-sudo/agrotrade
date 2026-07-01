"""Admin configuration for Payments app."""
from django.contrib import admin
from apps.payments.models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['transaction_id', 'order_link', 'payer_email', 'payee_email', 'amount', 'status_badge', 'payment_date']
    list_filter = ['status', 'payment_method', 'created_at']
    search_fields = ['transaction_id', 'order__order_number', 'payer__email']
    readonly_fields = ['transaction_id', 'created_at', 'updated_at']
    raw_id_fields = ['order', 'payer', 'payee']
    date_hierarchy = 'created_at'
    list_per_page = 25
    
    def payer_email(self, obj):
        return obj.payer.email
    payer_email.short_description = 'Payer'
    
    def payee_email(self, obj):
        return obj.payee.email
    payee_email.short_description = 'Payee'
    
    def order_link(self, obj):
        from django.utils.html import format_html
        return format_html(
            '<a href="/admin/orders/order/{}/change/">{}</a>',
            obj.order_id, obj.order.order_number
        )
    order_link.short_description = 'Order'
    
    def status_badge(self, obj):
        colors = {
            'PENDING': ('#FEF3C7', '#92400E', '⏳ Pending'),
            'COMPLETED': ('#D1FAE5', '#065F46', '✅ Completed'),
            'FAILED': ('#FEE2E2', '#991B1B', '❌ Failed'),
            'REFUNDED': ('#F1F5F9', '#475569', '↩️ Refunded'),
        }
        bg, color, label = colors.get(obj.status, ('#F1F5F9', '#475569', obj.status))
        from django.utils.html import format_html
        return format_html(
            '<span style="background: {}; color: {}; padding: 4px 10px; border-radius: 20px; font-size: 0.75rem; font-weight: 500;">{}</span>',
            bg, color, label
        )
    status_badge.short_description = 'Status'