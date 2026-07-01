"""
Constants for Notifications app.
"""

from apps.core.constants import NotificationType

# Notification categories for grouping
NOTIFICATION_CATEGORIES = {
    'ORDER': [
        NotificationType.ORDER_PLACED,
        NotificationType.ORDER_CONFIRMED,
        NotificationType.ORDER_PROCESSING,
        NotificationType.ORDER_DELIVERED,
        NotificationType.ORDER_COMPLETED,
        NotificationType.ORDER_CANCELLED,
    ],
    'PAYMENT': [
        NotificationType.PAYMENT_RECEIVED,
        NotificationType.PAYMENT_FAILED,
    ],
    'SYSTEM': [
        NotificationType.SYSTEM,
    ],
}

# Icons for each notification type (Font Awesome classes)
NOTIFICATION_ICONS = {
    NotificationType.ORDER_PLACED: 'fas fa-shopping-cart text-primary',
    NotificationType.ORDER_CONFIRMED: 'fas fa-check-circle text-info',
    NotificationType.ORDER_PROCESSING: 'fas fa-cog text-primary',
    NotificationType.ORDER_DELIVERED: 'fas fa-truck text-success',
    NotificationType.ORDER_COMPLETED: 'fas fa-check-double text-success',
    NotificationType.ORDER_CANCELLED: 'fas fa-times-circle text-danger',
    NotificationType.PAYMENT_RECEIVED: 'fas fa-money-bill-wave text-success',
    NotificationType.PAYMENT_FAILED: 'fas fa-exclamation-triangle text-warning',
    NotificationType.SYSTEM: 'fas fa-info-circle text-secondary',
}

# Badge colors for notification types
NOTIFICATION_BADGE_CLASSES = {
    NotificationType.ORDER_PLACED: 'bg-primary',
    NotificationType.ORDER_CONFIRMED: 'bg-info',
    NotificationType.ORDER_PROCESSING: 'bg-primary',
    NotificationType.ORDER_DELIVERED: 'bg-success',
    NotificationType.ORDER_COMPLETED: 'bg-success',
    NotificationType.ORDER_CANCELLED: 'bg-danger',
    NotificationType.PAYMENT_RECEIVED: 'bg-success',
    NotificationType.PAYMENT_FAILED: 'bg-warning',
    NotificationType.SYSTEM: 'bg-secondary',
}

# Maximum notifications to keep per user (older ones get deleted)
MAX_NOTIFICATIONS_PER_USER = 500

# Notification polling interval (milliseconds)
POLL_INTERVAL = 30000  # 30 seconds