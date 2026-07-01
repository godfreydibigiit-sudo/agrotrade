"""
Payment models for AgroTrade.

Simulated payment system that tracks payment status
and links to orders.
"""

from django.db import models
from django.urls import reverse
from django.core.validators import MinValueValidator

from apps.core.models import BaseModel
from apps.core.constants import PaymentStatus
from apps.payments.constants import PAYMENT_METHODS
from apps.core.utils import generate_transaction_id


class Payment(BaseModel):
    """
    Payment model for order transactions.
    
    Each order has exactly one payment.
    Payment is created when order is confirmed and processed
    when buyer makes payment.
    """
    
    class Meta:
        db_table = 'payments_payment'
        verbose_name = 'Payment'
        verbose_name_plural = 'Payments'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['order']),
            models.Index(fields=['status']),
            models.Index(fields=['transaction_id']),
        ]
    
    order = models.OneToOneField(
        'orders.Order',
        on_delete=models.PROTECT,
        related_name='payment',
        help_text='Related order'
    )
    
    payer = models.ForeignKey(
        'users.User',
        on_delete=models.PROTECT,
        related_name='payments_made',
        help_text='User making the payment'
    )
    
    payee = models.ForeignKey(
        'users.User',
        on_delete=models.PROTECT,
        related_name='payments_received',
        help_text='User receiving the payment'
    )
    
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        help_text='Payment amount in TZS'
    )
    
    payment_method = models.CharField(
        max_length=50,
        choices=PAYMENT_METHODS,
        default='SIMULATED',
        help_text='Payment method used'
    )
    
    transaction_id = models.CharField(
        max_length=100,
        unique=True,
        help_text='Unique transaction reference'
    )
    
    status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING,
        db_index=True,
        help_text='Payment status'
    )
    
    payment_date = models.DateTimeField(
        null=True,
        blank=True,
        help_text='When payment was processed'
    )
    
    payment_details = models.JSONField(
        default=dict,
        blank=True,
        help_text='Additional payment details (simulated response)'
    )
    
    failure_reason = models.TextField(
        blank=True,
        help_text='Reason for payment failure (if any)'
    )
    
    def __str__(self):
        return f"Payment {self.transaction_id} - {self.get_status_display()}"
    
    def get_absolute_url(self):
        return reverse('payments:payment_detail', kwargs={'pk': self.pk})
    
    def save(self, *args, **kwargs):
        """Auto-generate transaction ID."""
        if not self.transaction_id:
            self.transaction_id = generate_transaction_id()
        super().save(*args, **kwargs)
    
    @property
    def is_completed(self):
        """Check if payment is completed."""
        return self.status == PaymentStatus.COMPLETED
    
    @property
    def is_pending(self):
        """Check if payment is pending."""
        return self.status == PaymentStatus.PENDING
    
    @property
    def can_be_processed(self):
        """Check if payment can be processed."""
        return self.status == PaymentStatus.PENDING