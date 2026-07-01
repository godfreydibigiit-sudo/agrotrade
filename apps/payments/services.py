"""
Payment processing service for AgroTrade.

Simulates payment gateway integration with:
- Transaction ID generation
- Processing delay simulation
- Success/failure simulation
- Payment status tracking
"""

import time
import random
import uuid
from datetime import datetime
from decimal import Decimal
from django.db import transaction as db_transaction
from django.utils import timezone
from django.core.exceptions import ValidationError

from apps.core.constants import PaymentStatus
from apps.payments.constants import SIMULATED_PROCESSING_TIME, SIMULATED_SUCCESS_RATE
from apps.payments.models import Payment
from django.db import models


class PaymentService:
    """
    Service for processing simulated payments.
    
    In a real application, this would integrate with:
    - Mobile money APIs (M-Pesa, Tigo Pesa, Airtel Money)
    - Bank transfer gateways
    - Credit card processors
    """
    
    @staticmethod
    def create_payment(order):
        """
        Create a payment record for an order.
        
        Args:
            order: Order instance to create payment for
        
        Returns:
            Created Payment instance
        """
        # Check if payment already exists
        if hasattr(order, 'payment'):
            return order.payment
        
        payment = Payment.objects.create(
            order=order,
            payer=order.buyer,
            payee=order.seller,
            amount=order.total_amount,
            payment_method='SIMULATED',
        )
        
        return payment
    
    @staticmethod
    def process_payment(payment, payment_method='SIMULATED'):
        """
        Process a payment (simulated).
        
        Args:
            payment: Payment instance to process
            payment_method: Payment method to use
        
        Returns:
            dict with payment result
        
        Raises:
            ValidationError: If payment is already processed
        """
        if payment.status != PaymentStatus.PENDING:
            raise ValidationError(f'Payment is already {payment.get_status_display()}.')
        
        if payment.amount <= 0:
            raise ValidationError('Payment amount must be greater than zero.')
        
        # Simulate processing delay
        time.sleep(SIMULATED_PROCESSING_TIME)
        
        # Simulate payment processing
        is_successful = random.randint(1, 100) <= SIMULATED_SUCCESS_RATE
        
        with db_transaction.atomic():
            if is_successful:
                return PaymentService._mark_as_completed(payment, payment_method)
            else:
                return PaymentService._mark_as_failed(payment, 'Simulated payment processing error')
    
    @staticmethod
    def _mark_as_completed(payment, payment_method):
        """
        Mark payment as completed.
        
        Args:
            payment: Payment instance
            payment_method: Payment method used
        
        Returns:
            dict with success details
        """
        payment.status = PaymentStatus.COMPLETED
        payment.payment_method = payment_method
        payment.payment_date = timezone.now()
        payment.payment_details = {
            'processor': 'Simulated Payment Gateway',
            'response_code': '00',
            'response_message': 'Transaction approved',
            'authorization_id': str(uuid.uuid4()),
            'processing_time': f'{SIMULATED_PROCESSING_TIME}s (simulated)',
            'timestamp': timezone.now().isoformat(),
        }
        payment.save()
        
        return {
            'success': True,
            'transaction_id': payment.transaction_id,
            'amount': str(payment.amount),
            'status': 'COMPLETED',
            'message': 'Payment processed successfully',
            'timestamp': payment.payment_date.isoformat(),
        }
    
    @staticmethod
    def _mark_as_failed(payment, reason):
        """
        Mark payment as failed.
        
        Args:
            payment: Payment instance
            reason: Failure reason
        
        Returns:
            dict with failure details
        """
        payment.status = PaymentStatus.FAILED
        payment.failure_reason = reason
        payment.payment_details = {
            'processor': 'Simulated Payment Gateway',
            'response_code': '99',
            'response_message': reason,
            'timestamp': timezone.now().isoformat(),
        }
        payment.save()
        
        return {
            'success': False,
            'transaction_id': payment.transaction_id,
            'amount': str(payment.amount),
            'status': 'FAILED',
            'message': reason,
            'timestamp': timezone.now().isoformat(),
        }
    
    @staticmethod
    def retry_payment(payment):
        """
        Retry a failed payment.
        
        Args:
            payment: Failed payment to retry
        
        Returns:
            dict with payment result
        """
        if payment.status != PaymentStatus.FAILED:
            raise ValidationError('Only failed payments can be retried.')
        
        # Reset to pending
        payment.status = PaymentStatus.PENDING
        payment.failure_reason = ''
        payment.payment_details = {}
        payment.save()
        
        # Process again
        return PaymentService.process_payment(payment, payment.payment_method)
    
    @staticmethod
    def get_user_payment_stats(user):
        """
        Get payment statistics for a user.
        
        Args:
            user: User to get stats for
        
        Returns:
            dict with payment statistics
        """
        payments_made = Payment.objects.filter(payer=user)
        payments_received = Payment.objects.filter(payee=user)
        
        return {
            'total_paid': payments_made.filter(status=PaymentStatus.COMPLETED).aggregate(
                total=models.Sum('amount')
            )['total'] or 0,
            'total_received': payments_received.filter(status=PaymentStatus.COMPLETED).aggregate(
                total=models.Sum('amount')
            )['total'] or 0,
            'pending_payments': payments_made.filter(status=PaymentStatus.PENDING).count(),
            'failed_payments': payments_made.filter(status=PaymentStatus.FAILED).count(),
            'completed_payments': payments_made.filter(status=PaymentStatus.COMPLETED).count(),
        }
    
    # For proper functioning, import models at module level
    from django.db import models