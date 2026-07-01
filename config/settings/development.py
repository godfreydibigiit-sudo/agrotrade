"""
Development settings for AgroTrade project.

These settings are NOT suitable for production use.
They enable debug tools and local development features.
"""

from .base import *

# =============================================================================
# DEVELOPMENT-SPECIFIC SETTINGS
# =============================================================================

DEBUG = True

ALLOWED_HOSTS = ['localhost', '127.0.0.1', '0.0.0.0']

# =============================================================================
# DEVELOPMENT APPS
# =============================================================================

INSTALLED_APPS += [
    'django_extensions',
    # 'debug_toolbar',
]

# =============================================================================
# DEVELOPMENT MIDDLEWARE
# =============================================================================

MIDDLEWARE = [
    # 'debug_toolbar.middleware.DebugToolbarMiddleware',
] + MIDDLEWARE

# =============================================================================
# DEBUG TOOLBAR CONFIGURATION
# =============================================================================

INTERNAL_IPS = ['127.0.0.1', 'localhost']

# DEBUG_TOOLBAR_CONFIG = {
#     'DISABLE_PANELS': [],
#     'SHOW_TOOLBAR_CALLBACK': lambda request: True,
#     'SHOW_TEMPLATE_CONTEXT': True,
# }

# DEBUG_TOOLBAR_PANELS = [
#     'debug_toolbar.panels.history.HistoryPanel',
#     'debug_toolbar.panels.versions.VersionsPanel',
#     'debug_toolbar.panels.timer.TimerPanel',
#     'debug_toolbar.panels.settings.SettingsPanel',
#     'debug_toolbar.panels.headers.HeadersPanel',
#     'debug_toolbar.panels.request.RequestPanel',
#     'debug_toolbar.panels.sql.SQLPanel',
#     'debug_toolbar.panels.staticfiles.StaticFilesPanel',
#     'debug_toolbar.panels.templates.TemplatesPanel',
#     'debug_toolbar.panels.cache.CachePanel',
#     'debug_toolbar.panels.signals.SignalsPanel',
#     'debug_toolbar.panels.redirects.RedirectsPanel',
#     'debug_toolbar.panels.profiling.ProfilingPanel',
# ]

# =============================================================================
# EMAIL BACKEND (Console for development)
# =============================================================================

EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# =============================================================================
# CACHING (Local memory for development)
# =============================================================================

CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'unique-snowflake',
    }
}

# =============================================================================
# DJANGO EXTENSIONS
# =============================================================================

SHELL_PLUS = "ipython"
SHELL_PLUS_PRINT_SQL = True
SHELL_PLUS_PRINT_SQL_TRUNCATE = 1000

# =============================================================================
# LOGGING (More verbose for development)
# =============================================================================

LOGGING['loggers']['django']['level'] = 'INFO'
LOGGING['loggers']['apps']['level'] = 'DEBUG'