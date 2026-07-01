"""
Custom context processors for AgroTrade.

Context processors add variables to the template context for ALL views.
These are configured in settings.TEMPLATES.OPTIONS.context_processors.
"""

from django.conf import settings
from django.utils import timezone


def site_settings(request):
    """
    Add site-wide settings to template context.
    Available in all templates as {{ site_settings.xxx }}
    """
    return {
        'site_settings': {
            'site_name': 'AgroTrade',
            'site_description': 'B2B Agricultural Marketplace',
            'site_tagline': 'Connecting Farmers and Businesses',
            'current_year': timezone.now().year,
            'version': '1.0.0',
            'support_email': 'support@agrotrade.com',
            'contact_phone': '+255 000 000 000',
            'currency': 'TZS',
        }
    }


def notifications_context(request):
    """
    Add unread notification count to context.
    Used in the navigation bar notification badge.
    
    Avoids hitting database for unauthenticated users.
    """
    context = {
        'unread_notifications_count': 0,
        'unread_notifications': [],
    }
    
    if request.user.is_authenticated:
        try:
            from apps.notifications.models import Notification
            
            notifications = Notification.objects.filter(
                recipient=request.user,
                is_read=False
            ).select_related('related_order')
            
            context['unread_notifications_count'] = notifications.count()
            context['unread_notifications'] = notifications[:5]  # Latest 5
            
        except Exception:
            # If notifications app isn't ready yet, gracefully handle
            pass
    
    return context


def user_role_context(request):
    """
    Add user role-related context for template access control.
    
    Usage in templates:
        {% if is_farmer %} ... {% endif %}
        {% if is_business_owner %} ... {% endif %}
    """
    context = {
        'is_farmer': False,
        'is_business_owner': False,
        'user_role': None,
        'user_profile': None,
    }
    
    if request.user.is_authenticated:
        user = request.user
        context['user_role'] = user.role
        context['is_farmer'] = user.role == 'FARMER'
        context['is_business_owner'] = user.role == 'BUSINESS_OWNER'
        
        # Add profile if exists
        if user.role == 'FARMER' and hasattr(user, 'farmer_profile'):
            context['user_profile'] = user.farmer_profile
        elif user.role == 'BUSINESS_OWNER' and hasattr(user, 'business_profile'):
            context['user_profile'] = user.business_profile
    
    return context