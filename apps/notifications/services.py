"""
Notification service for creating and managing notifications.

Centralizes all notification creation logic and ensures
consistent notification delivery across the application.
"""

from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model

from apps.core.constants import NotificationType, OrderStatus
from apps.notifications.models import Notification
from apps.notifications.constants import MAX_NOTIFICATIONS_PER_USER

User = get_user_model()


class NotificationService:
    """
    Service for creating and managing in-app notifications.
    
    All notification creation flows through this service
    to ensure consistency and proper formatting.
    """
    
    @staticmethod
    def create_notification(
        recipient,
        notification_type,
        title,
        message,
        related_order=None,
        related_payment=None,
        action_url='',
        send_immediately=True
    ):
        """
        Create a new notification for a user.
        
        Args:
            recipient: User to receive notification
            notification_type: Type from NotificationType enum
            title: Notification title
            message: Notification message body
            related_order: Optional related order
            related_payment: Optional related payment
            action_url: Optional URL to navigate to
            send_immediately: If True, create notification now
        
        Returns:
            Created Notification instance or None
        """
        if not send_immediately:
            return None
        
        # Validate recipient
        if not recipient or not recipient.is_active:
            return None
        
        notification = Notification.objects.create(
            recipient=recipient,
            notification_type=notification_type,
            title=title,
            message=message,
            related_order=related_order,
            related_payment=related_payment,
            action_url=action_url,
        )
        
        # Cleanup old notifications if exceeding limit
        Notification.cleanup_old_notifications(recipient, MAX_NOTIFICATIONS_PER_USER)
        
        return notification
    
    # =========================================================================
    # ORDER NOTIFICATIONS
    # =========================================================================
    
    @staticmethod
    def notify_new_order(order):
        """
        Notify seller about a new order.
        """
        title = f'New Order Received: {order.order_number}'
        
        buyer_name = order.buyer.get_full_name()
        order_type = order.get_order_type_display()
        
        message = (
            f'You have received a new {order_type.lower()} from {buyer_name}. '
            f'Total amount: TZS {order.total_amount:,.2f}. '
            f'Please confirm or cancel this order.'
        )
        
        return NotificationService.create_notification(
            recipient=order.seller,
            notification_type=NotificationType.ORDER_PLACED,
            title=title,
            message=message,
            related_order=order,
        )
    
    @staticmethod
    def notify_order_confirmed(order):
        """
        Notify buyer that their order has been confirmed.
        """
        title = f'Order Confirmed: {order.order_number}'
        
        seller_name = order.seller.get_full_name()
        
        message = (
            f'Your order {order.order_number} has been confirmed by {seller_name}. '
            f'The seller is now preparing your order for delivery.'
        )
        
        return NotificationService.create_notification(
            recipient=order.buyer,
            notification_type=NotificationType.ORDER_CONFIRMED,
            title=title,
            message=message,
            related_order=order,
        )
    
    @staticmethod
    def notify_order_processing(order):
        """
        Notify buyer that their order is being processed.
        """
        title = f'Order Processing: {order.order_number}'
        
        message = (
            f'Your order {order.order_number} is now being processed. '
            f'You will be notified when it is delivered.'
        )
        
        return NotificationService.create_notification(
            recipient=order.buyer,
            notification_type=NotificationType.ORDER_PROCESSING,
            title=title,
            message=message,
            related_order=order,
        )
    
    @staticmethod
    def notify_order_delivered(order):
        """
        Notify buyer that their order has been delivered.
        """
        title = f'Order Delivered: {order.order_number}'
        
        message = (
            f'Your order {order.order_number} has been delivered. '
            f'Please confirm receipt to complete the transaction.'
        )
        
        return NotificationService.create_notification(
            recipient=order.buyer,
            notification_type=NotificationType.ORDER_DELIVERED,
            title=title,
            message=message,
            related_order=order,
        )
    
    @staticmethod
    def notify_order_completed(order):
        """
        Notify seller that the order has been completed.
        """
        title = f'Order Completed: {order.order_number}'
        
        buyer_name = order.buyer.get_full_name()
        
        message = (
            f'Order {order.order_number} has been completed! '
            f'{buyer_name} has confirmed receipt. '
            f'Total amount: TZS {order.total_amount:,.2f}.'
        )
        
        return NotificationService.create_notification(
            recipient=order.seller,
            notification_type=NotificationType.ORDER_COMPLETED,
            title=title,
            message=message,
            related_order=order,
        )
    
    @staticmethod
    def notify_order_cancelled(order, cancelled_by):
        """
        Notify the other party that an order has been cancelled.
        
        Args:
            order: The cancelled order
            cancelled_by: User who cancelled the order
        """
        title = f'Order Cancelled: {order.order_number}'
        
        cancelled_by_name = cancelled_by.get_full_name()
        reason = order.cancellation_reason or 'No reason provided'
        
        # Determine who to notify
        if cancelled_by == order.buyer:
            recipient = order.seller
        else:
            recipient = order.buyer
        
        message = (
            f'Order {order.order_number} has been cancelled by {cancelled_by_name}. '
            f'Reason: {reason}'
        )
        
        return NotificationService.create_notification(
            recipient=recipient,
            notification_type=NotificationType.ORDER_CANCELLED,
            title=title,
            message=message,
            related_order=order,
        )
    
    @staticmethod
    def notify_order_status_change(order):
        """
        Send appropriate notification based on current order status.
        Called by post_save signal when order status changes.
        """
        status_handlers = {
            OrderStatus.CONFIRMED: NotificationService.notify_order_confirmed,
            OrderStatus.PROCESSING: NotificationService.notify_order_processing,
            OrderStatus.DELIVERED: NotificationService.notify_order_delivered,
            OrderStatus.COMPLETED: NotificationService.notify_order_completed,
        }
        
        handler = status_handlers.get(order.status)
        if handler:
            handler(order)
    
    # =========================================================================
    # PAYMENT NOTIFICATIONS
    # =========================================================================
    
    @staticmethod
    def notify_payment_received(payment):
        """
        Notify payee that payment has been received.
        """
        title = f'Payment Received: {payment.transaction_id}'
        
        payer_name = payment.payer.get_full_name()
        
        message = (
            f'Payment of TZS {payment.amount:,.2f} received from {payer_name} '
            f'for order {payment.order.order_number}. '
            f'Transaction ID: {payment.transaction_id}'
        )
        
        return NotificationService.create_notification(
            recipient=payment.payee,
            notification_type=NotificationType.PAYMENT_RECEIVED,
            title=title,
            message=message,
            related_order=payment.order,
            related_payment=payment,
        )
    
    @staticmethod
    def notify_payment_failed(payment):
        """
        Notify payer that payment has failed.
        """
        title = f'Payment Failed: {payment.transaction_id}'
        
        message = (
            f'Your payment of TZS {payment.amount:,.2f} for order '
            f'{payment.order.order_number} has failed. '
            f'Reason: {payment.failure_reason}. Please try again.'
        )
        
        return NotificationService.create_notification(
            recipient=payment.payer,
            notification_type=NotificationType.PAYMENT_FAILED,
            title=title,
            message=message,
            related_order=payment.order,
            related_payment=payment,
        )
    
    # =========================================================================
    # BULK OPERATIONS
    # =========================================================================
    
    @staticmethod
    def mark_all_as_read(user):
        """
        Mark all notifications as read for a user.
        
        Args:
            user: User whose notifications to mark as read
        
        Returns:
            Number of notifications marked as read
        """
        now = timezone.now()
        count = Notification.objects.filter(
            recipient=user,
            is_read=False
        ).update(
            is_read=True,
            read_at=now,
            updated_at=now
        )
        
        return count
    
    @staticmethod
    def delete_all_read(user):
        """
        Delete all read notifications for a user.
        
        Args:
            user: User whose read notifications to delete
        
        Returns:
            Number of notifications deleted
        """
        count, _ = Notification.objects.filter(
            recipient=user,
            is_read=True
        ).delete()
        
        return count
    
    @staticmethod
    def get_unread_count(user):
        """
        Get count of unread notifications for a user.
        
        Args:
            user: User to get count for
        
        Returns:
            Number of unread notifications
        """
        if not user or not user.is_authenticated:
            return 0
        
        return Notification.objects.filter(
            recipient=user,
            is_read=False
        ).count()
    
    @staticmethod
    def get_recent_notifications(user, limit=5):
        """
        Get recent notifications for a user.
        
        Args:
            user: User to get notifications for
            limit: Maximum number of notifications
        
        Returns:
            QuerySet of recent notifications
        """
        return Notification.objects.filter(
            recipient=user
        ).select_related(
            'related_order', 'related_payment'
        ).order_by('-created_at')[:limit]