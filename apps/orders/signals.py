"""
Signal handlers for Order events.

These signals trigger notifications and other side effects
when order statuses change.
"""

from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from apps.orders.models import Order


@receiver(post_save, sender=Order)
def notify_on_order_event(sender, instance, created, **kwargs):
    """
    Send notifications on order events.
    Imported lazily to avoid circular imports.
    """
    # This will be connected when notifications app is ready
    # Import here to avoid circular dependency
    try:
        from apps.notifications.services import NotificationService
        
        if created:
            NotificationService.notify_new_order(instance)
        else:
            # Status change notification
            NotificationService.notify_order_status_change(instance)
    except ImportError:
        # Notifications app not ready yet
        pass