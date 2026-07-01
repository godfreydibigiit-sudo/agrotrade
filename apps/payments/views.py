"""
Views for payment processing.
"""

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import DetailView, ListView, View
from django.http import JsonResponse
from django.urls import reverse

from apps.payments.models import Payment
from apps.payments.services import PaymentService
from apps.orders.models import Order
from apps.core.constants import PaymentStatus, OrderStatus


class PaymentDetailView(LoginRequiredMixin, DetailView):
    """View payment details."""
    model = Payment
    template_name = 'payments/payment_detail.html'
    context_object_name = 'payment'
    
    def get_queryset(self):
        return Payment.objects.filter(
            models.Q(payer=self.request.user) | models.Q(payee=self.request.user)
        ).select_related('order', 'payer', 'payee')


class PaymentListView(LoginRequiredMixin, ListView):
    """View all payments for current user."""
    model = Payment
    template_name = 'payments/payment_list.html'
    context_object_name = 'payments'
    paginate_by = 15
    
    def get_queryset(self):
        return Payment.objects.filter(
            models.Q(payer=self.request.user) | models.Q(payee=self.request.user)
        ).select_related('order', 'payer', 'payee').order_by('-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['payment_stats'] = PaymentService.get_user_payment_stats(self.request.user)
        context['page_title'] = 'Payment History'
        return context


class ProcessPaymentView(LoginRequiredMixin, View):
    """Process a payment for an order."""
    
    def get(self, request, order_number):
        order = get_object_or_404(
            Order,
            order_number=order_number,
            buyer=request.user,
            status__in=['CONFIRMED', 'PROCESSING', 'DELIVERED']
        )
        
        # Get or create payment
        payment = PaymentService.create_payment(order)
        
        return render(request, 'payments/process_payment.html', {
            'order': order,
            'payment': payment,
            'page_title': f'Pay for Order {order.order_number}',
        })
    
    def post(self, request, order_number):
        order = get_object_or_404(
            Order,
            order_number=order_number,
            buyer=request.user
        )
        
        payment = PaymentService.create_payment(order)
        
        try:
            result = PaymentService.process_payment(payment)
            
            if result['success']:
                messages.success(
                    request,
                    f'Payment of TZS {payment.amount:,.2f} processed successfully! '
                    f'Transaction ID: {payment.transaction_id}'
                )
            else:
                messages.error(
                    request,
                    f'Payment failed: {result["message"]}. Please try again.'
                )
            
            return redirect('payments:payment_detail', pk=payment.pk)
            
        except Exception as e:
            messages.error(request, f'Error processing payment: {str(e)}')
            return redirect('payments:process_payment', order_number=order_number)


class RetryPaymentView(LoginRequiredMixin, View):
    """Retry a failed payment."""
    
    def post(self, request, pk):
        payment = get_object_or_404(Payment, pk=pk, payer=request.user)
        
        try:
            result = PaymentService.retry_payment(payment)
            
            if result['success']:
                messages.success(request, 'Payment retry successful!')
            else:
                messages.error(request, f'Payment retry failed: {result["message"]}')
            
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
        
        return redirect('payments:payment_detail', pk=payment.pk)


# Need this import for queryset filtering
from django.db import models