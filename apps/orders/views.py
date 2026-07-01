"""
Views for order management.

Includes:
- Order creation
- Order listing (buyer & seller views)
- Order detail
- Status management (confirm, process, deliver, complete, cancel)
"""

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse, reverse_lazy
from django.views.generic import ListView, DetailView, View
from django.http import HttpResponseRedirect, Http404
from django.db import transaction as db_transaction

from apps.core.mixins import SuccessMessageMixin, BaseAppMixin
from apps.core.constants import OrderStatus, OrderType
from apps.orders.models import Order, OrderItem
from apps.orders.forms import OrderCreateForm, OrderConfirmationForm
from apps.orders.services import OrderService
from apps.products.models import Product, Harvest


class MyOrdersView(LoginRequiredMixin, ListView):
    """View all orders for the current user."""
    model = Order
    template_name = 'orders/order_list.html'
    context_object_name = 'orders'
    paginate_by = 15
    
    def get_queryset(self):
        queryset = Order.objects.for_user(self.request.user).with_relations()
        
        # Filter by status if provided
        status_filter = self.request.GET.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # Filter by type if provided
        type_filter = self.request.GET.get('type')
        if type_filter == 'buying':
            queryset = queryset.as_buyer(self.request.user)
        elif type_filter == 'selling':
            queryset = queryset.as_seller(self.request.user)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['active_filter'] = self.request.GET.get('status', '')
        context['type_filter'] = self.request.GET.get('type', '')
        context['order_stats'] = OrderService.get_order_stats(self.request.user)
        context['page_title'] = 'My Orders'
        return context


class OrderDetailView(LoginRequiredMixin, DetailView):
    """View order details."""
    model = Order
    template_name = 'orders/order_detail.html'
    context_object_name = 'order'
    slug_field = 'order_number'
    slug_url_kwarg = 'order_number'
    
    def get_queryset(self):
        """Only show orders belonging to the current user."""
        return Order.objects.for_user(self.request.user).with_relations()
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_buyer'] = self.object.buyer == self.request.user
        context['is_seller'] = self.object.seller == self.request.user
        context['page_title'] = f'Order {self.object.order_number}'
        return context


class CreateInputOrderView(LoginRequiredMixin, View):
    """Create an order for agricultural inputs."""
    
    def get(self, request, product_slug):
        product = get_object_or_404(Product, slug=product_slug, is_available=True)
        
        # Ensure buyer is a farmer
        if not request.user.is_farmer:
            messages.error(request, 'Only farmers can purchase agricultural inputs.')
            return redirect('products:input_detail', slug=product_slug)
        
        # Prevent buying own products
        if product.business_owner == request.user:
            messages.error(request, 'You cannot purchase your own product.')
            return redirect('products:input_detail', slug=product_slug)
        
        form = OrderCreateForm(product=product)
        
        return render(request, 'orders/create_order.html', {
            'form': form,
            'product': product,
            'page_title': f'Order: {product.name}',
        })
    
    def post(self, request, product_slug):
        product = get_object_or_404(Product, slug=product_slug, is_available=True)
        form = OrderCreateForm(request.POST, product=product)
        
        if form.is_valid():
            try:
                order = OrderService.create_order(
                    buyer=request.user,
                    seller=product.business_owner,
                    items_data=[{
                        'product': product,
                        'quantity': form.cleaned_data['quantity'],
                    }],
                    order_type=OrderType.INPUT,
                    buyer_notes=form.cleaned_data.get('buyer_notes', ''),
                )
                
                messages.success(
                    request,
                    f'Order {order.order_number} placed successfully! '
                    f'Total: TZS {order.total_amount:,.2f}'
                )
                return redirect('orders:order_detail', order_number=order.order_number)
                
            except Exception as e:
                messages.error(request, f'Error creating order: {str(e)}')
        
        return render(request, 'orders/create_order.html', {
            'form': form,
            'product': product,
            'page_title': f'Order: {product.name}',
        })


class CreateOutputOrderView(LoginRequiredMixin, View):
    """Create an order for agricultural outputs."""
    
    def get(self, request, harvest_slug):
        harvest = get_object_or_404(Harvest, slug=harvest_slug, is_available=True)
        
        # Ensure buyer is a business owner
        if not request.user.is_business_owner:
            messages.error(request, 'Only business owners can purchase agricultural outputs.')
            return redirect('products:output_detail', slug=harvest_slug)
        
        # Prevent buying own harvest
        if harvest.farmer == request.user:
            messages.error(request, 'You cannot purchase your own harvest.')
            return redirect('products:output_detail', slug=harvest_slug)
        
        form = OrderCreateForm(harvest=harvest)
        
        return render(request, 'orders/create_order.html', {
            'form': form,
            'harvest': harvest,
            'page_title': f'Order: {harvest.crop_name}',
        })
    
    def post(self, request, harvest_slug):
        harvest = get_object_or_404(Harvest, slug=harvest_slug, is_available=True)
        form = OrderCreateForm(request.POST, harvest=harvest)
        
        if form.is_valid():
            try:
                order = OrderService.create_order(
                    buyer=request.user,
                    seller=harvest.farmer,
                    items_data=[{
                        'harvest': harvest,
                        'quantity': form.cleaned_data['quantity'],
                    }],
                    order_type=OrderType.OUTPUT,
                    buyer_notes=form.cleaned_data.get('buyer_notes', ''),
                )
                
                messages.success(
                    request,
                    f'Order {order.order_number} placed successfully! '
                    f'Total: TZS {order.total_amount:,.2f}'
                )
                return redirect('orders:order_detail', order_number=order.order_number)
                
            except Exception as e:
                messages.error(request, f'Error creating order: {str(e)}')
        
        return render(request, 'orders/create_order.html', {
            'form': form,
            'harvest': harvest,
            'page_title': f'Order: {harvest.crop_name}',
        })


class ConfirmOrderView(LoginRequiredMixin, View):
    """Seller confirms an order."""
    
    def get(self, request, order_number):
        order = get_object_or_404(
            Order,
            order_number=order_number,
            seller=request.user,
            status=OrderStatus.PENDING
        )
        
        form = OrderConfirmationForm(initial={'action': 'confirm'})
        
        return render(request, 'orders/order_confirm.html', {
            'form': form,
            'order': order,
            'page_title': f'Confirm Order {order.order_number}',
        })
    
    def post(self, request, order_number):
        order = get_object_or_404(
            Order,
            order_number=order_number,
            seller=request.user
        )
        
        form = OrderConfirmationForm(request.POST)
        
        if form.is_valid():
            action = form.cleaned_data['action']
            notes = form.cleaned_data.get('notes', '')
            
            try:
                if action == 'confirm':
                    OrderService.confirm_order(order, request.user)
                    order.seller_notes = notes
                    order.save(update_fields=['seller_notes'])
                    messages.success(request, f'Order {order.order_number} confirmed!')
                    
                elif action == 'cancel':
                    OrderService.cancel_order(order, request.user, notes)
                    messages.info(request, f'Order {order.order_number} cancelled.')
                
                return redirect('orders:order_detail', order_number=order.order_number)
                
            except Exception as e:
                messages.error(request, f'Error: {str(e)}')
        
        return render(request, 'orders/order_confirm.html', {
            'form': form,
            'order': order,
        })


class ProcessOrderView(LoginRequiredMixin, View):
    """Seller marks order as processing."""
    
    def post(self, request, order_number):
        order = get_object_or_404(
            Order,
            order_number=order_number,
            seller=request.user
        )
        
        try:
            OrderService.process_order(order, request.user)
            messages.success(request, f'Order {order.order_number} is now processing.')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
        
        return redirect('orders:order_detail', order_number=order_number)


class DeliverOrderView(LoginRequiredMixin, View):
    """Seller marks order as delivered."""
    
    def post(self, request, order_number):
        order = get_object_or_404(
            Order,
            order_number=order_number,
            seller=request.user
        )
        
        try:
            OrderService.deliver_order(order, request.user)
            messages.success(request, f'Order {order.order_number} marked as delivered.')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
        
        return redirect('orders:order_detail', order_number=order_number)


class CompleteOrderView(LoginRequiredMixin, View):
    """Buyer confirms receipt and completes order."""
    
    def post(self, request, order_number):
        order = get_object_or_404(
            Order,
            order_number=order_number,
            buyer=request.user
        )
        
        try:
            OrderService.complete_order(order, request.user)
            messages.success(request, f'Order {order.order_number} completed! Thank you!')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
        
        return redirect('orders:order_detail', order_number=order_number)


class CancelOrderView(LoginRequiredMixin, View):
    """Cancel an order."""
    
    def get(self, request, order_number):
        order = get_object_or_404(Order, order_number=order_number)
        
        # Verify user is buyer or seller
        if request.user not in [order.buyer, order.seller]:
            raise Http404
        
        return render(request, 'orders/order_cancel.html', {
            'order': order,
            'page_title': f'Cancel Order {order.order_number}',
        })
    
    def post(self, request, order_number):
        order = get_object_or_404(Order, order_number=order_number)
        
        if request.user not in [order.buyer, order.seller]:
            raise Http404
        
        reason = request.POST.get('reason', '')
        
        try:
            OrderService.cancel_order(order, request.user, reason)
            messages.info(request, f'Order {order.order_number} has been cancelled.')
        except Exception as e:
            messages.error(request, f'Error cancelling order: {str(e)}')
        
        return redirect('orders:order_detail', order_number=order_number)