"""
Core views for AgroTrade application.

Contains:
- Home page view
- Dashboard routing (redirects based on user role)
- Custom error handlers
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.views.generic import TemplateView
from django.db.models import Count, Sum, Q
from django.utils import timezone
from datetime import timedelta


class HomeView(TemplateView):
    """Landing page for AgroTrade."""
    template_name = 'core/home.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        try:
            from apps.users.models import User
            from apps.products.models import Product, Harvest
            
            # Stats
            context['total_farmers'] = User.objects.filter(role='FARMER', is_active=True).count()
            context['total_businesses'] = User.objects.filter(role='BUSINESS_OWNER', is_active=True).count()
            context['total_products'] = Product.objects.filter(is_available=True, is_active=True).count()
            
            # Latest Inputs (8 products)
            context['latest_inputs'] = Product.objects.filter(
                is_available=True, is_active=True, stock_quantity__gt=0
            ).select_related('category', 'business_owner__business_profile').order_by('-created_at')[:8]
            
            # Latest Harvests (8 products)
            context['latest_harvests'] = Harvest.objects.filter(
                is_available=True, is_active=True, quantity_available__gt=0
            ).select_related('category', 'farmer__farmer_profile').order_by('-created_at')[:8]
            
        except Exception:
            context['total_farmers'] = 0
            context['total_businesses'] = 0
            context['total_products'] = 0
            context['latest_inputs'] = []
            context['latest_harvests'] = []
        
        return context
    
    def get(self, request, *args, **kwargs):
        """If user is authenticated, redirect to dashboard."""
        if request.user.is_authenticated:
            return redirect('core:dashboard')
        return super().get(request, *args, **kwargs)


class AboutView(TemplateView):
    """About page with platform information."""
    template_name = 'core/about.html'


class ContactView(TemplateView):
    """Contact page."""
    template_name = 'core/contact.html'


@login_required
def dashboard_router(request):
    """
    Route authenticated users to their role-specific dashboard.
    
    Farmers → Farmer Dashboard
    Business Owners → Business Dashboard
    Admin → Admin Dashboard
    """
    user = request.user
    
    if user.role == 'FARMER':
        return redirect('core:farmer_dashboard')
    elif user.role == 'BUSINESS_OWNER':
        return redirect('core:business_dashboard')
    elif user.role == 'ADMIN':
        return redirect('admin:index')
    else:
        messages.error(request, 'Invalid user role.')
        return redirect('core:home')


class FarmerDashboardView(TemplateView):
    """
    Farmer's personalized dashboard.
    Shows:
    - Recent purchases
    - Listed harvests
    - Pending orders
    - Quick actions
    """
    template_name = 'dashboard/farmer_dashboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        try:
            from apps.orders.models import Order, OrderItem
            from apps.products.models import Harvest
            from apps.notifications.models import Notification
            
            # Recent orders (as buyer)
            context['recent_orders'] = Order.objects.filter(
                buyer=user
            ).select_related('seller')[:5]
            
            # Active harvest listings
            context['active_harvests'] = Harvest.objects.filter(
                farmer=user,
                is_available=True,
                is_active=True
            ).order_by('-created_at')[:5]
            
            # Pending orders on farmer's harvests
            context['pending_sales'] = Order.objects.filter(
                seller=user,
                status__in=['PENDING', 'CONFIRMED']
            ).count()
            
            # Recent notifications
            context['recent_notifications'] = Notification.objects.filter(
                recipient=user
            ).order_by('-created_at')[:5]
            
            # Quick stats
            thirty_days_ago = timezone.now() - timedelta(days=30)
            
            context['stats'] = {
                'total_purchases': Order.objects.filter(buyer=user).count(),
                'total_sales': Order.objects.filter(seller=user).count(),
                'active_listings': Harvest.objects.filter(
                    farmer=user, is_available=True, is_active=True
                ).count(),
                'orders_this_month': Order.objects.filter(
                    buyer=user, created_at__gte=thirty_days_ago
                ).count(),
            }
            
        except Exception as e:
            # Provide empty defaults if apps aren't ready
            context['recent_orders'] = []
            context['active_harvests'] = []
            context['pending_sales'] = 0
            context['recent_notifications'] = []
            context['stats'] = {}
        
        return context


class BusinessDashboardView(TemplateView):
    """
    Business Owner's personalized dashboard.
    Shows:
    - Inventory overview
    - Recent orders (sales to farmers)
    - Procurement orders (from farmers)
    - Revenue statistics
    """
    template_name = 'dashboard/business_dashboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        try:
            from apps.orders.models import Order
            from apps.products.models import Product
            from apps.notifications.models import Notification
            
            # Inventory summary
            context['inventory'] = Product.objects.filter(
                business_owner=user, is_active=True
            ).order_by('-created_at')[:10]
            
            # Low stock items (less than 10 units)
            context['low_stock'] = Product.objects.filter(
                business_owner=user,
                is_active=True,
                stock_quantity__lte=10
            )[:5]
            
            # Recent sales (as seller to farmers)
            context['recent_sales'] = Order.objects.filter(
                seller=user
            ).select_related('buyer').order_by('-created_at')[:5]
            
            # Recent purchases from farmers
            context['recent_purchases'] = Order.objects.filter(
                buyer=user
            ).select_related('seller').order_by('-created_at')[:5]
            
            # Pending orders to process
            context['pending_orders'] = Order.objects.filter(
                seller=user,
                status='PENDING'
            ).count()
            
            # Recent notifications
            context['recent_notifications'] = Notification.objects.filter(
                recipient=user
            ).order_by('-created_at')[:5]
            
            # Quick stats
            thirty_days_ago = timezone.now() - timedelta(days=30)
            
            context['stats'] = {
                'total_products': Product.objects.filter(
                    business_owner=user, is_active=True
                ).count(),
                'total_sales': Order.objects.filter(seller=user).count(),
                'total_purchases': Order.objects.filter(buyer=user).count(),
                'revenue_this_month': Order.objects.filter(
                    seller=user,
                    created_at__gte=thirty_days_ago,
                    status__in=['COMPLETED']
                ).aggregate(
                    total=Sum('total_amount')
                )['total'] or 0,
                'low_stock_count': context['low_stock'].count(),
            }
            
        except Exception:
            context['inventory'] = []
            context['low_stock'] = []
            context['recent_sales'] = []
            context['recent_purchases'] = []
            context['pending_orders'] = 0
            context['recent_notifications'] = []
            context['stats'] = {}
        
        return context


# =============================================================================
# ERROR HANDLERS
# =============================================================================

def handler400(request, exception=None):
    """Custom 400 Bad Request handler."""
    return render(request, 'errors/400.html', status=400)


def handler403(request, exception=None):
    """Custom 403 Forbidden handler."""
    return render(request, 'errors/403.html', status=403)


def handler404(request, exception=None):
    """Custom 404 Not Found handler."""
    return render(request, 'errors/404.html', status=404)


def handler500(request):
    """Custom 500 Internal Server Error handler."""
    return render(request, 'errors/500.html', status=500)