"""
Notification model for AgroTrade in-app notification system.

Provides:
- User-specific notifications
- Read/unread tracking
- Related object linking
- Notification type categorization
"""

from django.db import models
from django.urls import reverse
from django.contrib.auth import get_user_model

from apps.core.models import BaseModel
from apps.core.constants import NotificationType
from apps.notifications.constants import NOTIFICATION_ICONS, NOTIFICATION_BADGE_CLASSES

User = get_user_model()


class Notification(BaseModel):
    """
    In-app notification model.
    
    Notifications are created automatically by signals
    when key events occur (orders, payments, etc.).
    """
    
    class Meta:
        db_table = 'notifications_notification'
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['recipient', 'is_read']),
            models.Index(fields=['recipient', 'notification_type']),
            models.Index(fields=['created_at']),
        ]
    
    # Recipient
    recipient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notifications',
        help_text='User who receives this notification'
    )
    
    # Notification type
    notification_type = models.CharField(
        max_length=50,
        choices=NotificationType.choices,
        default=NotificationType.SYSTEM,
        db_index=True,
        help_text='Type of notification'
    )
    
    # Content
    title = models.CharField(
        max_length=255,
        help_text='Notification title'
    )
    
    message = models.TextField(
        help_text='Notification message body'
    )
    
    # Link to related object (order, payment, etc.)
    related_order = models.ForeignKey(
        'orders.Order',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications',
        help_text='Related order (if applicable)'
    )
    
    related_payment = models.ForeignKey(
        'payments.Payment',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications',
        help_text='Related payment (if applicable)'
    )
    
    # Read status
    is_read = models.BooleanField(
        default=False,
        db_index=True,
        help_text='Has the notification been read?'
    )
    
    read_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text='When the notification was read'
    )
    
    # Action URL (optional)
    action_url = models.CharField(
        max_length=500,
        blank=True,
        help_text='URL to redirect when notification is clicked'
    )
    
    def __str__(self):
        return f"{self.get_notification_type_display()}: {self.title}"
    
    def get_absolute_url(self):
        """Get the URL to navigate to when notification is clicked."""
        if self.action_url:
            return self.action_url
        
        if self.related_order:
            return reverse('orders:order_detail', kwargs={
                'order_number': self.related_order.order_number
            })
        
        if self.related_payment:
            return reverse('payments:payment_detail', kwargs={
                'pk': self.related_payment.pk
            })
        
        return reverse('notifications:notification_list')
    
    def mark_as_read(self):
        """Mark notification as read."""
        from django.utils import timezone
        
        if not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()
            self.save(update_fields=['is_read', 'read_at', 'updated_at'])
    
    def mark_as_unread(self):
        """Mark notification as unread."""
        if self.is_read:
            self.is_read = False
            self.read_at = None
            self.save(update_fields=['is_read', 'read_at', 'updated_at'])
    
    @property
    def icon_class(self):
        """Get Font Awesome icon class for notification type."""
        return NOTIFICATION_ICONS.get(
            self.notification_type,
            'fas fa-bell text-secondary'
        )
    
    @property
    def badge_class(self):
        """Get badge CSS class for notification type."""
        return NOTIFICATION_BADGE_CLASSES.get(
            self.notification_type,
            'bg-secondary'
        )
    
    @property
    def time_ago(self):
        """Get human-readable time since notification was created."""
        from django.utils import timezone
        from datetime import timedelta
        
        now = timezone.now()
        diff = now - self.created_at
        
        if diff < timedelta(minutes=1):
            return 'Just now'
        elif diff < timedelta(hours=1):
            minutes = diff.seconds // 60
            return f'{minutes}m ago'
        elif diff < timedelta(days=1):
            hours = diff.seconds // 3600
            return f'{hours}h ago'
        elif diff < timedelta(days=7):
            days = diff.days
            return f'{days}d ago'
        else:
            return self.created_at.strftime('%b %d, %Y')
    
    @classmethod
    def cleanup_old_notifications(cls, user, keep=500):
        """
        Remove old notifications beyond the keep limit.
        
        Args:
            user: User to clean up notifications for
            keep: Number of most recent notifications to keep
        """
        notifications = cls.objects.filter(recipient=user)
        total = notifications.count()
        
        if total > keep:
            # Get IDs of notifications to delete
            ids_to_delete = notifications.order_by('-created_at')[keep:].values_list('id', flat=True)
            cls.objects.filter(id__in=list(ids_to_delete)).delete()
            return total - keep
        
        return 0