"""
Constants for Orders app.
Extends core constants with order-specific configurations.
"""

from apps.core.constants import OrderStatus, OrderType

# Order status flow definition
ORDER_STATUS_FLOW = {
    OrderStatus.PENDING: {
        'next': [OrderStatus.CONFIRMED, OrderStatus.CANCELLED],
        'allowed_actors': ['SELLER', 'BUYER'],
        'description': 'Order is awaiting seller confirmation',
        'badge_class': 'bg-warning text-dark',
    },
    OrderStatus.CONFIRMED: {
        'next': [OrderStatus.PROCESSING, OrderStatus.CANCELLED],
        'allowed_actors': ['SELLER'],
        'description': 'Order confirmed, preparing for delivery',
        'badge_class': 'bg-info text-white',
    },
    OrderStatus.PROCESSING: {
        'next': [OrderStatus.DELIVERED, OrderStatus.CANCELLED],
        'allowed_actors': ['SELLER'],
        'description': 'Order is being processed and prepared',
        'badge_class': 'bg-primary text-white',
    },
    OrderStatus.DELIVERED: {
        'next': [OrderStatus.COMPLETED],
        'allowed_actors': ['BUYER'],
        'description': 'Order delivered, awaiting buyer confirmation',
        'badge_class': 'bg-success text-white',
    },
    OrderStatus.COMPLETED: {
        'next': [],
        'allowed_actors': [],
        'description': 'Order completed successfully',
        'badge_class': 'bg-success text-white',
    },
    OrderStatus.CANCELLED: {
        'next': [],
        'allowed_actors': [],
        'description': 'Order has been cancelled',
        'badge_class': 'bg-danger text-white',
    },
}

# Who can perform which status transitions
STATUS_TRANSITION_PERMISSIONS = {
    OrderStatus.PENDING: {
        OrderStatus.CONFIRMED: ['SELLER'],
        OrderStatus.CANCELLED: ['BUYER', 'SELLER'],
    },
    OrderStatus.CONFIRMED: {
        OrderStatus.PROCESSING: ['SELLER'],
        OrderStatus.CANCELLED: ['SELLER'],
    },
    OrderStatus.PROCESSING: {
        OrderStatus.DELIVERED: ['SELLER'],
        OrderStatus.CANCELLED: ['SELLER'],
    },
    OrderStatus.DELIVERED: {
        OrderStatus.COMPLETED: ['BUYER'],
    },
}

# Timeouts (in days)
ORDER_AUTO_CANCEL_DAYS = 7  # Auto-cancel pending orders after 7 days
DELIVERY_TIMEOUT_DAYS = 14  # Auto-complete after delivery confirmation

# Order number prefix
ORDER_NUMBER_PREFIX = 'AGT'