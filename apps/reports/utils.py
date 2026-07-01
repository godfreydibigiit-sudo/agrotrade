"""
Utility functions for report generation.

Provides date range helpers, formatting utilities,
and common calculations used across reports.
"""

from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
from django.utils import timezone
from django.db.models import Sum, Count, Avg, Q, F, DecimalField
from django.db.models.functions import TruncMonth, TruncDay, TruncWeek
from decimal import Decimal


def get_date_range(period='this_month'):
    """
    Get date range based on period name.
    
    Args:
        period: One of 'today', 'yesterday', 'this_week', 'last_week',
                'this_month', 'last_month', 'this_quarter', 'this_year',
                'last_30_days', 'last_90_days', 'custom'
    
    Returns:
        Tuple of (start_date, end_date, period_label)
    """
    today = timezone.now().date()
    
    periods = {
        'today': (
            today,
            today,
            'Today'
        ),
        'yesterday': (
            today - timedelta(days=1),
            today - timedelta(days=1),
            'Yesterday'
        ),
        'this_week': (
            today - timedelta(days=today.weekday()),
            today,
            'This Week'
        ),
        'last_week': (
            today - timedelta(days=today.weekday() + 7),
            today - timedelta(days=today.weekday() + 1),
            'Last Week'
        ),
        'this_month': (
            today.replace(day=1),
            today,
            'This Month'
        ),
        'last_month': (
            today.replace(day=1) - timedelta(days=1),
            today.replace(day=1) - timedelta(days=1),
            'Last Month'
        ),
        'last_30_days': (
            today - timedelta(days=30),
            today,
            'Last 30 Days'
        ),
        'last_90_days': (
            today - timedelta(days=90),
            today,
            'Last 90 Days'
        ),
        'this_year': (
            today.replace(month=1, day=1),
            today,
            'This Year'
        ),
    }
    
    return periods.get(period, (today.replace(day=1), today, 'This Month'))


def format_currency_report(amount):
    """Format amount for report display."""
    if amount is None:
        return 'TZS 0.00'
    return f'TZS {Decimal(amount):,.2f}'


def calculate_percentage_change(current, previous):
    """
    Calculate percentage change between two values.
    
    Args:
        current: Current period value
        previous: Previous period value
    
    Returns:
        Tuple of (percentage_change, is_positive)
    """
    if previous and previous != 0:
        change = ((current - previous) / previous) * 100
        return round(change, 1), change >= 0
    
    return 0, True


def group_by_period(queryset, date_field, period='month'):
    """
    Group queryset by time period.
    
    Args:
        queryset: Django queryset
        date_field: Field name to group by
        period: 'day', 'week', or 'month'
    
    Returns:
        List of dicts with period data
    """
    if period == 'day':
        trunc_func = TruncDay
    elif period == 'week':
        trunc_func = TruncWeek
    else:
        trunc_func = TruncMonth
    
    return queryset.annotate(
        period=trunc_func(date_field)
    ).values('period').annotate(
        count=Count('id'),
        total=Sum('total_amount'),
    ).order_by('period')


def get_comparison_periods(start_date, end_date):
    """
    Get previous period for comparison.
    
    Args:
        start_date: Current period start
        end_date: Current period end
    
    Returns:
        Tuple of (prev_start, prev_end)
    """
    duration = end_date - start_date
    prev_end = start_date - timedelta(days=1)
    prev_start = prev_end - duration
    
    return prev_start, prev_end