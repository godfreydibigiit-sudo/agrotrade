"""
Report generation services for AgroTrade.

Provides comprehensive business analytics:
- Sales reports
- Purchase reports
- Inventory reports
- Revenue analysis
- User activity reports
"""

from django.db import models
from django.db.models import Sum, Count, Avg, Q, F, DecimalField
from django.db.models.functions import TruncMonth, TruncDate
from django.utils import timezone
from datetime import datetime, timedelta
from decimal import Decimal

from apps.core.constants import OrderStatus, OrderType
from apps.orders.models import Order, OrderItem
from apps.products.models import Product, Harvest
from apps.payments.models import Payment
from apps.payments.constants import PaymentStatus
from apps.reports.utils import (
    get_date_range,
    format_currency_report,
    calculate_percentage_change,
    group_by_period,
    get_comparison_periods,
)
from apps.users.models import User


class ReportService:
    """
    Service for generating business reports.
    
    All report calculations are centralized here for consistency.
    """
    
    @staticmethod
    def get_sales_report(user, start_date=None, end_date=None, period='this_month'):
        """
        Generate sales report for a user (as seller).
        
        Args:
            user: User to generate report for
            start_date: Start date for filtering
            end_date: End date for filtering
            period: Period name if start/end not provided
        
        Returns:
            Dict with sales report data
        """
        if not start_date or not end_date:
            start_date, end_date, period_label = get_date_range(period)
        else:
            period_label = f'{start_date} to {end_date}'
        
        # Current period sales
        sales_queryset = Order.objects.as_seller(user).filter(
            created_at__date__gte=start_date,
            created_at__date__lte=end_date,
        )
        
        completed_sales = sales_queryset.filter(status=OrderStatus.COMPLETED)
        pending_sales = sales_queryset.filter(
            status__in=[OrderStatus.PENDING, OrderStatus.CONFIRMED, OrderStatus.PROCESSING]
        )
        
        # Aggregates
        total_sales = completed_sales.count()
        total_revenue = completed_sales.aggregate(
            total=Sum('total_amount')
        )['total'] or 0
        
        average_order_value = total_revenue / total_sales if total_sales > 0 else 0
        
        # Sales by product/harvest
        items_sold = OrderItem.objects.filter(
            order__seller=user,
            order__created_at__date__gte=start_date,
            order__created_at__date__lte=end_date,
            order__status=OrderStatus.COMPLETED,
        )
        
        # Previous period comparison
        prev_start, prev_end = get_comparison_periods(start_date, end_date)
        prev_completed = Order.objects.as_seller(user).filter(
            created_at__date__gte=prev_start,
            created_at__date__lte=prev_end,
            status=OrderStatus.COMPLETED,
        )
        
        prev_revenue = prev_completed.aggregate(
            total=Sum('total_amount')
        )['total'] or 0
        
        revenue_change, is_positive = calculate_percentage_change(
            total_revenue, prev_revenue
        )
        
        # Sales by month (for chart)
        sales_by_month = group_by_period(
            completed_sales, 'created_at', 'month'
        )
        
        return {
            'period': period_label,
            'total_sales': total_sales,
            'total_revenue': total_revenue,
            'formatted_revenue': format_currency_report(total_revenue),
            'average_order_value': average_order_value,
            'formatted_aov': format_currency_report(average_order_value),
            'pending_orders': pending_sales.count(),
            'pending_value': pending_sales.aggregate(
                total=Sum('total_amount')
            )['total'] or 0,
            'formatted_pending': format_currency_report(
                pending_sales.aggregate(total=Sum('total_amount'))['total'] or 0
            ),
            'items_sold_count': items_sold.count(),
            'revenue_change': revenue_change,
            'is_revenue_positive': is_positive,
            'sales_by_month': list(sales_by_month),
            'start_date': start_date,
            'end_date': end_date,
        }
    
    @staticmethod
    def get_purchase_report(user, start_date=None, end_date=None, period='this_month'):
        """
        Generate purchase report for a user (as buyer).
        
        Args:
            user: User to generate report for
            start_date: Start date for filtering
            end_date: End date for filtering
            period: Period name if start/end not provided
        
        Returns:
            Dict with purchase report data
        """
        if not start_date or not end_date:
            start_date, end_date, period_label = get_date_range(period)
        else:
            period_label = f'{start_date} to {end_date}'
        
        purchases = Order.objects.as_buyer(user).filter(
            created_at__date__gte=start_date,
            created_at__date__lte=end_date,
        )
        
        completed_purchases = purchases.filter(status=OrderStatus.COMPLETED)
        
        total_purchases = completed_purchases.count()
        total_spent = completed_purchases.aggregate(
            total=Sum('total_amount')
        )['total'] or 0
        
        # Purchase by category
        items_bought = OrderItem.objects.filter(
            order__buyer=user,
            order__created_at__date__gte=start_date,
            order__created_at__date__lte=end_date,
            order__status=OrderStatus.COMPLETED,
        ).select_related('product__category', 'harvest__category')
        
        # Group by category
        from collections import defaultdict
        spending_by_category = defaultdict(Decimal)
        
        for item in items_bought:
            if item.product:
                category_name = item.product.category.name
            elif item.harvest:
                category_name = item.harvest.category.name
            else:
                category_name = 'Unknown'
            
            spending_by_category[category_name] += item.subtotal
        
        # Previous period
        prev_start, prev_end = get_comparison_periods(start_date, end_date)
        prev_spent = Order.objects.as_buyer(user).filter(
            created_at__date__gte=prev_start,
            created_at__date__lte=prev_end,
            status=OrderStatus.COMPLETED,
        ).aggregate(total=Sum('total_amount'))['total'] or 0
        
        spending_change, is_positive = calculate_percentage_change(
            total_spent, prev_spent
        )
        
        # Top suppliers
        top_suppliers = completed_purchases.values(
            'seller__first_name', 'seller__last_name'
        ).annotate(
            total=Sum('total_amount'),
            count=Count('id'),
        ).order_by('-total')[:5]
        
        return {
            'period': period_label,
            'total_purchases': total_purchases,
            'total_spent': total_spent,
            'formatted_spent': format_currency_report(total_spent),
            'spending_by_category': dict(spending_by_category),
            'spending_change': spending_change,
            'is_spending_positive': is_positive,
            'top_suppliers': list(top_suppliers),
            'start_date': start_date,
            'end_date': end_date,
        }
    
    @staticmethod
    def get_inventory_report(user):
        """
        Generate inventory report for a business owner.
        
        Args:
            user: Business owner user
        
        Returns:
            Dict with inventory report data
        """
        if user.role != 'BUSINESS_OWNER':
            return None
        
        # Product inventory
        products = Product.objects.filter(
            business_owner=user,
            is_active=True,
        ).select_related('category')
        
        total_products = products.count()
        in_stock = products.filter(stock_quantity__gt=0)
        out_of_stock = products.filter(stock_quantity=0)
        low_stock = products.filter(stock_quantity__gt=0, stock_quantity__lte=10)
        
        # Total inventory value
        total_value = Decimal(0)
        for product in in_stock:
            total_value += product.price_per_unit * product.stock_quantity
        
        # By category
        products_by_category = products.values(
            'category__name'
        ).annotate(
            count=Count('id'),
            total_stock=Sum('stock_quantity'),
        ).order_by('category__name')
        
        # Top selling products
        top_selling = Product.objects.filter(
            business_owner=user,
            order_items__order__status=OrderStatus.COMPLETED,
        ).annotate(
            times_sold=Count('order_items'),
            revenue=Sum('order_items__subtotal'),
        ).order_by('-times_sold')[:10]
        
        # Expiring soon (within 30 days)
        today = timezone.now().date()
        thirty_days = today + timedelta(days=30)
        expiring_soon = products.filter(
            expiry_date__isnull=False,
            expiry_date__lte=thirty_days,
            expiry_date__gte=today,
        )
        
        return {
            'total_products': total_products,
            'in_stock_count': in_stock.count(),
            'out_of_stock_count': out_of_stock.count(),
            'low_stock_count': low_stock.count(),
            'total_inventory_value': total_value,
            'formatted_value': format_currency_report(total_value),
            'products_by_category': list(products_by_category),
            'top_selling_products': list(top_selling),
            'expiring_soon': list(expiring_soon),
            'low_stock_items': list(low_stock[:10]),
            'out_of_stock_items': list(out_of_stock[:10]),
        }
    
    @staticmethod
    def get_farmer_report(user):
        """
        Generate farming report for a farmer.
        
        Args:
            user: Farmer user
        
        Returns:
            Dict with farming report data
        """
        if user.role != 'FARMER':
            return None
        
        # Harvest listings
        harvests = Harvest.objects.filter(
            farmer=user,
            is_active=True,
        ).select_related('category')
        
        active_listings = harvests.filter(is_available=True, quantity_available__gt=0)
        
        # Sales of harvests
        sold_harvests = OrderItem.objects.filter(
            harvest__farmer=user,
            order__status=OrderStatus.COMPLETED,
        ).select_related('harvest', 'order')
        
        total_sold_quantity = sold_harvests.aggregate(
            total=Sum('quantity')
        )['total'] or 0
        
        total_revenue = sold_harvests.aggregate(
            total=Sum('subtotal')
        )['total'] or 0
        
        # Best selling crops
        best_selling = sold_harvests.values(
            'harvest__crop_name'
        ).annotate(
            total_quantity=Sum('quantity'),
            total_revenue=Sum('subtotal'),
            times_sold=Count('id'),
        ).order_by('-total_revenue')[:10]
        
        # Quality distribution
        quality_dist = harvests.values('quality_grade').annotate(
            count=Count('id')
        ).order_by('quality_grade')
        
        # Recent harvests
        recent_harvests = harvests.order_by('-harvest_date')[:10]
        
        return {
            'active_listings_count': active_listings.count(),
            'total_harvests': harvests.count(),
            'total_sold_quantity': total_sold_quantity,
            'total_revenue': total_revenue,
            'formatted_revenue': format_currency_report(total_revenue),
            'best_selling_crops': list(best_selling),
            'quality_distribution': list(quality_dist),
            'recent_harvests': list(recent_harvests),
        }
    
    @staticmethod
    def get_dashboard_summary(user):
        """
        Generate quick dashboard summary statistics.
        
        Args:
            user: User to generate summary for
        
        Returns:
            Dict with summary statistics
        """
        today = timezone.now().date()
        thirty_days_ago = today - timedelta(days=30)
        
        # Order statistics
        all_orders = Order.objects.for_user(user)
        orders_30_days = all_orders.filter(
            created_at__date__gte=thirty_days_ago
        )
        
        summary = {
            'total_orders': all_orders.count(),
            'orders_this_month': orders_30_days.count(),
            'pending_orders': all_orders.filter(
                status__in=[OrderStatus.PENDING, OrderStatus.CONFIRMED]
            ).count(),
            'completed_orders': all_orders.filter(
                status=OrderStatus.COMPLETED
            ).count(),
        }
        
        # Financial summary
        as_seller = all_orders.as_seller(user).filter(status=OrderStatus.COMPLETED)
        as_buyer = all_orders.as_buyer(user).filter(status=OrderStatus.COMPLETED)
        
        summary['total_earned'] = as_seller.aggregate(
            total=Sum('total_amount')
        )['total'] or 0
        summary['total_spent'] = as_buyer.aggregate(
            total=Sum('total_amount')
        )['total'] or 0
        
        # 30-day earnings
        summary['earned_30_days'] = as_seller.filter(
            created_at__date__gte=thirty_days_ago
        ).aggregate(total=Sum('total_amount'))['total'] or 0
        
        summary['spent_30_days'] = as_buyer.filter(
            created_at__date__gte=thirty_days_ago
        ).aggregate(total=Sum('total_amount'))['total'] or 0
        
        # Unread notifications
        from apps.notifications.services import NotificationService
        summary['unread_notifications'] = NotificationService.get_unread_count(user)
        
        # Role-specific
        if user.role == 'BUSINESS_OWNER':
            summary['active_products'] = Product.objects.filter(
                business_owner=user, is_active=True, is_available=True
            ).count()
            summary['low_stock'] = Product.objects.filter(
                business_owner=user, is_active=True,
                stock_quantity__gt=0, stock_quantity__lte=10
            ).count()
        
        elif user.role == 'FARMER':
            summary['active_harvests'] = Harvest.objects.filter(
                farmer=user, is_active=True, is_available=True
            ).count()
        
        # Format currency values
        for key in ['total_earned', 'total_spent', 'earned_30_days', 'spent_30_days']:
            summary[f'formatted_{key}'] = format_currency_report(summary[key])
        
        return summary
    
    @staticmethod
    def get_transaction_history(user, start_date=None, end_date=None, limit=50):
        """
        Get detailed transaction history for a user.
        
        Args:
            user: User to get history for
            start_date: Optional start date filter
            end_date: Optional end date filter
            limit: Maximum number of records
        
        Returns:
            QuerySet of completed orders
        """
        transactions = Order.objects.for_user(user).filter(
            status__in=[OrderStatus.COMPLETED, OrderStatus.CANCELLED]
        ).with_relations().order_by('-created_at')
        
        if start_date:
            transactions = transactions.filter(created_at__date__gte=start_date)
        if end_date:
            transactions = transactions.filter(created_at__date__lte=end_date)
        
        return transactions[:limit]