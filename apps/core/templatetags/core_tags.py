"""
Custom template tags and filters for AgroTrade.

These are automatically available in all templates via settings.TEMPLATES.builtins.
"""

from django import template
from django.utils import timezone
from django.utils.safestring import mark_safe
from datetime import timedelta, datetime
import json

register = template.Library()


# =============================================================================
# SIMPLE FILTERS
# =============================================================================

@register.filter(name='multiply')
def multiply(value, arg):
    """Multiply the value by the argument."""
    try:
        return float(value) * float(arg)
    except (ValueError, TypeError):
        return 0


@register.filter(name='divide')
def divide(value, arg):
    """Divide the value by the argument."""
    try:
        return float(value) / float(arg)
    except (ValueError, TypeError, ZeroDivisionError):
        return 0


@register.filter(name='subtract')
def subtract(value, arg):
    """Subtract arg from value."""
    try:
        return float(value) - float(arg)
    except (ValueError, TypeError):
        return 0


@register.filter(name='currency')
def currency(value, currency_code='TZS'):
    """Format a number as currency."""
    try:
        value = float(value)
        return f"{currency_code} {value:,.2f}"
    except (ValueError, TypeError):
        return f"{currency_code} 0.00"


@register.filter(name='percentage')
def percentage(value, total):
    """Calculate percentage."""
    try:
        if total == 0:
            return 0
        return round((float(value) / float(total)) * 100, 2)
    except (ValueError, TypeError, ZeroDivisionError):
        return 0


@register.filter(name='get_item')
def get_item(dictionary, key):
    """Get a value from a dictionary by key."""
    if not dictionary:
        return None
    return dictionary.get(key)


@register.filter(name='time_since')
def time_since(value):
    """
    Return a human-readable time difference.
    Example: '3 hours ago', '2 days ago'
    """
    if not value:
        return ''
    
    now = timezone.now()
    diff = now - value
    
    if diff < timedelta(minutes=1):
        return 'Just now'
    elif diff < timedelta(hours=1):
        minutes = diff.seconds // 60
        return f'{minutes} minute{"s" if minutes != 1 else ""} ago'
    elif diff < timedelta(days=1):
        hours = diff.seconds // 3600
        return f'{hours} hour{"s" if hours != 1 else ""} ago'
    elif diff < timedelta(days=30):
        days = diff.days
        return f'{days} day{"s" if days != 1 else ""} ago'
    elif diff < timedelta(days=365):
        months = diff.days // 30
        return f'{months} month{"s" if months != 1 else ""} ago'
    else:
        years = diff.days // 365
        return f'{years} year{"s" if years != 1 else ""} ago'


@register.filter(name='truncate_chars')
def truncate_chars(value, max_length=100):
    """Truncate string to max_length characters."""
    if not value:
        return ''
    if len(value) <= max_length:
        return value
    return value[:max_length] + '...'


# =============================================================================
# INCLUSION TAGS
# =============================================================================

@register.inclusion_tag('partials/_pagination.html')
def show_pagination(page_obj, query_params=''):
    """Render pagination controls."""
    return {
        'page_obj': page_obj,
        'query_params': query_params,
    }


@register.inclusion_tag('partials/_messages.html')
def show_messages(messages):
    """Render Django messages."""
    return {'messages': messages}


# =============================================================================
# ASSIGNMENT TAGS
# =============================================================================

@register.simple_tag
def current_year():
    """Return the current year."""
    return timezone.now().year


@register.simple_tag
def app_version():
    """Return the application version."""
    return '1.0.0'


@register.simple_tag(takes_context=True)
def query_transform(context, **kwargs):
    """
    Update query parameters in URL while preserving existing ones.
    Useful for pagination with filters.
    
    Usage: {% query_transform page=2 %}
    """
    query = context['request'].GET.copy()
    
    for key, value in kwargs.items():
        if value is not None:
            query[key] = value
        else:
            query.pop(key, None)
    
    return query.urlencode()


# =============================================================================
# STATUS BADGE TEMPLATES
# =============================================================================

@register.filter(name='status_badge')
def status_badge(status):
    """
    Return HTML badge for order/payment status.
    Usage: {{ order.status|status_badge }}
    """
    badges = {
        'PENDING': 'bg-warning text-dark',
        'CONFIRMED': 'bg-info text-white',
        'PROCESSING': 'bg-primary text-white',
        'DELIVERED': 'bg-success text-white',
        'COMPLETED': 'bg-success text-white',
        'CANCELLED': 'bg-danger text-white',
        'FAILED': 'bg-danger text-white',
        'REFUNDED': 'bg-secondary text-white',
    }
    
    css_class = badges.get(status, 'bg-secondary text-white')
    display_text = status.replace('_', ' ').title()
    
    return mark_safe(
        f'<span class="badge {css_class}">{display_text}</span>'
    )


@register.filter(name='quality_badge')
def quality_badge(grade):
    """
    Return HTML badge for quality grade.
    """
    badges = {
        'PREMIUM': 'bg-warning text-dark',
        'GRADE_A': 'bg-success text-white',
        'GRADE_B': 'bg-info text-white',
        'GRADE_C': 'bg-secondary text-white',
    }
    
    css_class = badges.get(grade, 'bg-light text-dark')
    display_text = grade.replace('_', ' ').title()
    
    return mark_safe(
        f'<span class="badge {css_class}">{display_text}</span>'
    )