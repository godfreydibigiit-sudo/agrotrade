"""
Business logic services for Order processing.

All order state transitions, inventory management, and
business rules are centralized here for consistency.
"""

from django.db import transaction as db_transaction
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.contrib import messages

from apps.core.constants import OrderStatus, OrderType
from apps.orders.constants import STATUS_TRANSITION_PERMISSIONS
from apps.orders.models import Order, OrderItem
from django.db import models


class OrderService:
    """
    Service class for order operations.
    
    Centralizes all business logic for:
    - Order creation
    - Status transitions
    - Inventory synchronization
    - Order cancellation and restoration
    """
    
    @staticmethod
    def create_order(buyer, seller, items_data, order_type, buyer_notes=''):
        """
        Create a new order with items.
        
        Args:
            buyer: User who is buying
            seller: User who is selling
            items_data: List of dicts with keys: 'product' or 'harvest', 'quantity'
            order_type: OrderType.INPUT or OrderType.OUTPUT
            buyer_notes: Optional notes from buyer
        
        Returns:
            Created Order instance
        
        Raises:
            ValidationError: If validation fails
        """
        # Validate user roles
        if order_type == OrderType.INPUT:
            if buyer.role != 'FARMER' or seller.role != 'BUSINESS_OWNER':
                raise ValidationError('Input orders require Farmer buyer and Business Owner seller.')
        else:
            if buyer.role != 'BUSINESS_OWNER' or seller.role != 'FARMER':
                raise ValidationError('Output orders require Business Owner buyer and Farmer seller.')
        
        # Prevent self-orders
        if buyer == seller:
            raise ValidationError('You cannot place an order with yourself.')
        
        with db_transaction.atomic():
            # Create order
            order = Order.objects.create(
                order_type=order_type,
                buyer=buyer,
                seller=seller,
                status=OrderStatus.PENDING,
                buyer_notes=buyer_notes,
            )
            
            total_amount = 0
            
            # Create order items
            for item_data in items_data:
                if order_type == OrderType.INPUT:
                    product = item_data.get('product')
                    quantity = item_data.get('quantity', 1)
                    
                    # Validate product
                    if not product:
                        raise ValidationError('Product is required for input orders.')
                    
                    if product.business_owner != seller:
                        raise ValidationError(f'Product {product.name} does not belong to the seller.')
                    
                    if not product.is_available:
                        raise ValidationError(f'Product {product.name} is not available.')
                    
                    if product.stock_quantity < quantity:
                        raise ValidationError(
                            f'Insufficient stock for {product.name}. '
                            f'Available: {product.stock_quantity}, Requested: {quantity}'
                        )
                    
                    # Check min/max order quantity
                    if product.min_order_quantity and quantity < product.min_order_quantity:
                        raise ValidationError(
                            f'Minimum order quantity for {product.name} is {product.min_order_quantity}.'
                        )
                    
                    if product.max_order_quantity and quantity > product.max_order_quantity:
                        raise ValidationError(
                            f'Maximum order quantity for {product.name} is {product.max_order_quantity}.'
                        )
                    
                    # Create order item
                    order_item = OrderItem.objects.create(
                        order=order,
                        product=product,
                        quantity=quantity,
                        unit_price=product.price_per_unit,
                    )
                    
                    # Reserve inventory (deduct from available stock)
                    product.update_stock(-quantity)
                    
                else:  # OUTPUT order
                    harvest = item_data.get('harvest')
                    quantity = item_data.get('quantity', 1)
                    
                    if not harvest:
                        raise ValidationError('Harvest is required for output orders.')
                    
                    if harvest.farmer != seller:
                        raise ValidationError(f'Harvest {harvest.crop_name} does not belong to the seller.')
                    
                    if not harvest.is_available:
                        raise ValidationError(f'Harvest {harvest.crop_name} is not available.')
                    
                    if harvest.quantity_available < quantity:
                        raise ValidationError(
                            f'Insufficient quantity for {harvest.crop_name}. '
                            f'Available: {harvest.quantity_available}, Requested: {quantity}'
                        )
                    
                    order_item = OrderItem.objects.create(
                        order=order,
                        harvest=harvest,
                        quantity=quantity,
                        unit_price=harvest.price_per_unit,
                    )
                    
                    # Reserve harvest quantity
                    harvest.quantity_available -= quantity
                    if harvest.quantity_available <= 0:
                        harvest.is_available = False
                    harvest.save(update_fields=['quantity_available', 'is_available', 'updated_at'])
                
                total_amount += order_item.subtotal
            
            # Update order total
            order.total_amount = total_amount
            order.save(update_fields=['total_amount'])
            
            return order
    
    @staticmethod
    def confirm_order(order, user):
        """
        Seller confirms the order.
        
        Args:
            order: Order instance
            user: User confirming the order (must be seller)
        
        Returns:
            Updated order
        """
        # Validate
        OrderService._validate_transition(order, user, OrderStatus.CONFIRMED)
        
        with db_transaction.atomic():
            order.status = OrderStatus.CONFIRMED
            order.confirmed_at = timezone.now()
            order.save(update_fields=['status', 'confirmed_at', 'updated_at'])
        
        return order
    
    @staticmethod
    def process_order(order, user):
        """
        Mark order as being processed.
        
        Args:
            order: Order instance
            user: User processing the order (must be seller)
        """
        OrderService._validate_transition(order, user, OrderStatus.PROCESSING)
        
        with db_transaction.atomic():
            order.status = OrderStatus.PROCESSING
            order.processed_at = timezone.now()
            order.save(update_fields=['status', 'processed_at', 'updated_at'])
        
        return order
    
    @staticmethod
    def deliver_order(order, user):
        """
        Mark order as delivered.
        
        Args:
            order: Order instance
            user: User marking delivery (must be seller)
        """
        OrderService._validate_transition(order, user, OrderStatus.DELIVERED)
        
        with db_transaction.atomic():
            order.status = OrderStatus.DELIVERED
            order.delivered_at = timezone.now()
            order.save(update_fields=['status', 'delivered_at', 'updated_at'])
        
        return order
    
    @staticmethod
    def complete_order(order, user):
        """
        Buyer confirms receipt and completes the order.
        
        Args:
            order: Order instance
            user: User completing the order (must be buyer)
        """
        OrderService._validate_transition(order, user, OrderStatus.COMPLETED)
        
        with db_transaction.atomic():
            order.status = OrderStatus.COMPLETED
            order.completed_at = timezone.now()
            order.save(update_fields=['status', 'completed_at', 'updated_at'])
        
        return order
    
    @staticmethod
    def cancel_order(order, user, reason=''):
        """
        Cancel an order and restore inventory.
        
        Args:
            order: Order instance
            user: User cancelling the order
            reason: Optional cancellation reason
        """
        OrderService._validate_transition(order, user, OrderStatus.CANCELLED)
        
        with db_transaction.atomic():
            # Restore inventory
            OrderService._restore_inventory(order)
            
            order.status = OrderStatus.CANCELLED
            order.cancelled_at = timezone.now()
            order.cancellation_reason = reason
            order.save(update_fields=[
                'status', 'cancelled_at', 'cancellation_reason', 'updated_at'
            ])
        
        return order
    
    @staticmethod
    def _validate_transition(order, user, new_status):
        """
        Validate that the status transition is allowed.
        
        Args:
            order: Order instance
            user: User attempting the transition
            new_status: Target status
        
        Raises:
            ValidationError: If transition is not allowed
        """
        current_status = order.status
        
        # Check if transition is valid
        allowed_transitions = STATUS_TRANSITION_PERMISSIONS.get(current_status, {})
        
        if new_status not in allowed_transitions:
            raise ValidationError(
                f'Cannot change order status from {current_status} to {new_status}.'
            )
        
        # Check user permissions
        allowed_roles = allowed_transitions[new_status]
        user_role = 'SELLER' if user == order.seller else 'BUYER'
        
        if user_role not in allowed_roles:
            role_display = 'seller' if user_role == 'BUYER' else 'buyer'
            raise ValidationError(
                f'Only the {role_display} can perform this action.'
            )
    
    @staticmethod
    def _restore_inventory(order):
        """
        Restore inventory when an order is cancelled.
        """
        for item in order.items.all():
            if item.product:
                # Restore product stock
                item.product.update_stock(item.quantity)
            
            elif item.harvest:
                # Restore harvest quantity
                item.harvest.quantity_available += item.quantity
                item.harvest.is_available = True
                item.harvest.save(update_fields=['quantity_available', 'is_available', 'updated_at'])
    
    @staticmethod
    def get_order_stats(user):
        """
        Get order statistics for a user.
        
        Args:
            user: User to get stats for
        
        Returns:
            Dict with order statistics
        """
        orders = Order.objects.for_user(user)
        
        return {
            'total_orders': orders.count(),
            'pending_orders': orders.pending().count(),
            'completed_orders': orders.completed().count(),
            'cancelled_orders': orders.cancelled().count(),
            'active_orders': orders.active().count(),
            'total_spent': orders.as_buyer(user).completed().aggregate(
                 total=models.Sum('total_amount')
            )['total'] or 0,

            'total_earned': orders.as_seller(user).completed().aggregate(
                 total=models.Sum('total_amount')
)['total'] or 0,
        }