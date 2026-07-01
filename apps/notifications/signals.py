"""
Signal handlers for automatic notification creation.

These signals listen to model events and automatically
create appropriate notifications for users.
"""

from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from apps.orders.models import Order
from apps.payments.models import Payment
from apps.core.constants import OrderStatus, PaymentStatus
from apps.notifications.services import NotificationService


# =============================================================================
# ORDER SIGNALS
# =============================================================================

@receiver(post_save, sender=Order)
def notify_on_order_created(sender, instance, created, **kwargs):
    """
    Send notification when a new order is created.
    """
    if created:
        NotificationService.notify_new_order(instance)


@receiver(pre_save, sender=Order)
def track_order_status_change(sender, instance, **kwargs):
    """
    Track order status changes to send notifications.
    We use pre_save to compare old and new status.
    """
    if instance.pk:
        try:
            old_instance = Order.objects.get(pk=instance.pk)
            instance._old_status = old_instance.status
        except Order.DoesNotExist:
            instance._old_status = None
    else:
        instance._old_status = None


@receiver(post_save, sender=Order)
def notify_on_order_status_change(sender, instance, created, **kwargs):
    """
    Send notifications when order status changes.
    """
    if created:
        return  # Already handled by notify_on_order_created
    
    old_status = getattr(instance, '_old_status', None)
    new_status = instance.status
    
    if old_status != new_status:
        # Handle cancellation notification
        if new_status == OrderStatus.CANCELLED:
            # Determine who cancelled (based on who can transition to CANCELLED)
            # Default to buyer, but could be seller
            cancelled_by = instance.buyer
            NotificationService.notify_order_cancelled(instance, cancelled_by)
        else:
            # Handle other status changes
            NotificationService.notify_order_status_change(instance)


# =============================================================================
# PAYMENT SIGNALS
# =============================================================================

@receiver(post_save, sender=Payment)
def notify_on_payment_status_change(sender, instance, created, **kwargs):
    """
    Send notifications when payment status changes.
    """
    if created:
        return
    
    if instance.status == PaymentStatus.COMPLETED:
        NotificationService.notify_payment_received(instance)
    
    elif instance.status == PaymentStatus.FAILED:
        NotificationService.notify_payment_failed(instance)