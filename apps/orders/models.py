"""
Order models for AgroTrade marketplace.

A unified Order model handles both input and output orders
with a clear bidirectional transaction flow.
"""

from django.db import models, transaction
from django.urls import reverse
from django.utils import timezone
from django.core.validators import MinValueValidator
from django.contrib.auth import get_user_model

from apps.core.models import BaseModel
from apps.core.constants import OrderStatus, OrderType
from apps.orders.managers import OrderManager
from apps.core.utils import generate_order_number

User = get_user_model()

# Order number prefix
ORDER_NUMBER_PREFIX = 'AGT'


class Order(BaseModel):
    """
    Unified Order model for both input and output orders.
    
    Input Order: Farmer (buyer) purchases from Business Owner (seller)
    Output Order: Business Owner (buyer) purchases from Farmer (seller)
    
    The order tracks the complete lifecycle from creation to completion.
    """
    
    # =========================================================================
    # CUSTOM MANAGER
    # =========================================================================
    objects = OrderManager()
    
    class Meta:
        db_table = 'orders_order'
        verbose_name = 'Order'
        verbose_name_plural = 'Orders'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['order_number']),
            models.Index(fields=['buyer', 'status']),
            models.Index(fields=['seller', 'status']),
            models.Index(fields=['order_type', 'status']),
            models.Index(fields=['created_at']),
        ]
    
    # Order type
    order_type = models.CharField(
        max_length=20,
        choices=OrderType.choices,
        help_text='Type of order (input or output)'
    )
    
    # Unique order number (AGT-YYYYMMDD-XXXXXX)
    order_number = models.CharField(
        max_length=50,
        unique=True,
        db_index=True,
        help_text='Unique order reference number'
    )
    
    # Transaction parties
    buyer = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='purchased_orders',
        help_text='User who placed the order (buyer)'
    )
    
    seller = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='sold_orders',
        help_text='User who will fulfill the order (seller)'
    )
    
    # Order status
    status = models.CharField(
        max_length=30,
        choices=OrderStatus.choices,
        default=OrderStatus.PENDING,
        db_index=True,
        help_text='Current order status'
    )
    
    # Financial
    total_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        default=0,
        help_text='Total order amount in TZS'
    )
    
    # Notes
    buyer_notes = models.TextField(
        blank=True,
        help_text='Notes from the buyer'
    )
    
    seller_notes = models.TextField(
        blank=True,
        help_text='Notes from the seller'
    )
    
    cancellation_reason = models.TextField(
        blank=True,
        help_text='Reason for order cancellation'
    )
    
    # Key dates
    confirmed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text='When the seller confirmed the order'
    )
    
    processed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text='When processing started'
    )
    
    delivered_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text='When the order was delivered'
    )
    
    completed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text='When the order was completed'
    )
    
    cancelled_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text='When the order was cancelled'
    )
    
    def __str__(self):
        return f"Order {self.order_number} - {self.get_order_type_display()}"
    
    def save(self, *args, **kwargs):
        """Auto-generate order number on creation."""
        if not self.order_number:
            self.order_number = generate_order_number(ORDER_NUMBER_PREFIX)
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        return reverse('orders:order_detail', kwargs={'order_number': self.order_number})
    
    @property
    def is_input_order(self):
        """Check if this is an input order (Farmer buying from Business)."""
        return self.order_type == OrderType.INPUT
    
    @property
    def is_output_order(self):
        """Check if this is an output order (Business buying from Farmer)."""
        return self.order_type == OrderType.OUTPUT
    
    @property
    def can_be_confirmed(self):
        """Check if order can be confirmed."""
        return self.status == OrderStatus.PENDING
    
    @property
    def can_be_processed(self):
        """Check if order can be processed."""
        return self.status == OrderStatus.CONFIRMED
    
    @property
    def can_be_delivered(self):
        """Check if order can be marked as delivered."""
        return self.status == OrderStatus.PROCESSING
    
    @property
    def can_be_completed(self):
        """Check if order can be completed."""
        return self.status == OrderStatus.DELIVERED
    
    @property
    def can_be_cancelled(self):
        """Check if order can be cancelled."""
        return self.status in [
            OrderStatus.PENDING,
            OrderStatus.CONFIRMED,
            OrderStatus.PROCESSING,
        ]
    
    @property
    def is_active_order(self):
        """Check if order is still active (not final)."""
        return self.status not in [OrderStatus.COMPLETED, OrderStatus.CANCELLED]
    
    @property
    def total_items(self):
        """Get total number of items in order."""
        return self.items.count()
    
    def calculate_total(self):
        """Recalculate and update order total from order items."""
        total = self.items.aggregate(
            total=models.Sum('subtotal')
        )['total'] or 0
        self.total_amount = total
        self.save(update_fields=['total_amount', 'updated_at'])
        return total


class OrderItem(BaseModel):
    """
    Individual items within an order.
    
    Links to either a Product (input) or Harvest (output).
    Captures price snapshot at time of order.
    """
    
    class Meta:
        db_table = 'orders_order_item'
        verbose_name = 'Order Item'
        verbose_name_plural = 'Order Items'
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['order']),
        ]
    
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items',
        help_text='Parent order'
    )
    
    # Link to product or harvest (one must be set)
    product = models.ForeignKey(
        'products.Product',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='order_items',
        help_text='Product for input orders'
    )
    
    harvest = models.ForeignKey(
        'products.Harvest',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='order_items',
        help_text='Harvest for output orders'
    )
    
    # Quantity
    quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        help_text='Quantity ordered'
    )
    
    # Price snapshot (preserves price at time of order)
    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text='Price per unit at time of order'
    )
    
    # Calculated subtotal
    subtotal = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text='Line total (quantity × unit_price)'
    )
    
    def __str__(self):
        if self.product:
            item_name = self.product.name
        elif self.harvest:
            item_name = self.harvest.crop_name
        else:
            item_name = 'Unknown'
        return f"{item_name} x {self.quantity}"
    
    def save(self, *args, **kwargs):
        """Auto-calculate subtotal."""
        self.subtotal = self.quantity * self.unit_price
        super().save(*args, **kwargs)
    
    @property
    def item_name(self):
        """Get the name of the ordered item."""
        if self.product:
            return self.product.name
        elif self.harvest:
            return self.harvest.crop_name
        return 'Unknown Item'
    
    @property
    def item_type(self):
        """Get the type of item."""
        return 'PRODUCT' if self.product else 'HARVEST'