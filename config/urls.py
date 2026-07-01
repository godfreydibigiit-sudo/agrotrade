"""
Root URL configuration for AgroTrade project.

This file routes all URLs to their respective app configurations.
Follows Django URL best practices with namespaced URLs.
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include

# Admin site customization
admin.site.site_header = 'AgroTrade Administration'
admin.site.site_title = 'AgroTrade Admin Portal'
admin.site.index_title = 'Welcome to AgroTrade Admin Portal'

# Main URL patterns
urlpatterns = [
    # Django Admin
    path('admin/', admin.site.urls),
    
    # Core app (Home, Dashboard, etc.)
    path('', include('apps.core.urls', namespace='core')),
    
    # User Management (Auth, Profiles)
    path('users/', include('apps.users.urls', namespace='users')),
    
    # Products (Inputs & Outputs)
    path('products/', include('apps.products.urls', namespace='products')),
    
    # Orders
    path('orders/', include('apps.orders.urls', namespace='orders')),
    
    # Payments
    path('payments/', include('apps.payments.urls', namespace='payments')),
    
    # Notifications
    path('notifications/', include('apps.notifications.urls', namespace='notifications')),
    
    # Reports
    path('reports/', include('apps.reports.urls', namespace='reports')),
]

# =============================================================================
# DEVELOPMENT-ONLY URLS
# =============================================================================

if settings.DEBUG:
    # Debug Toolbar
    urlpatterns += [
        # path('__debug__/', include('debug_toolbar.urls')),
    ]
    
    # Serve media files in development
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
    
    # Serve static files in development (not needed with runserver)
    urlpatterns += static(
        settings.STATIC_URL,
        document_root=settings.STATIC_ROOT
    )

# =============================================================================
# CUSTOM ERROR HANDLERS
# =============================================================================

handler400 = 'apps.core.views.handler400'
handler403 = 'apps.core.views.handler403'
handler404 = 'apps.core.views.handler404'
handler500 = 'apps.core.views.handler500'