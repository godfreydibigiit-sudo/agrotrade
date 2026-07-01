"""Admin configuration for Payments app."""

from django.contrib import admin
from apps.payments.models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    """Admin for Payment model."""
    list_display = [
        'transaction_id', 'order', 'payer', 'payee',
        'amount', 'status', 'payment_method', 'payment_date'
    ]
    list_filter = ['status', 'payment_method', 'created_at']
    search_fields = ['transaction_id', 'order__order_number', 'payer__email']
    readonly_fields = ['transaction_id', 'created_at', 'updated_at']
    raw_id_fields = ['order', 'payer', 'payee']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Payment Information', {
            'fields': ('transaction_id', 'order', 'status', 'payment_method')
        }),
        ('Parties', {
            'fields': ('payer', 'payee')
        }),
        ('Financial', {
            'fields': ('amount',)
        }),
        ('Processing', {
            'fields': ('payment_date', 'failure_reason', 'payment_details')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )