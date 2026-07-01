"""
Production settings for AgroTrade project.

These settings are optimized for security, performance, and reliability.
NEVER run production with DEBUG=True.
"""

import os
from .base import *

# =============================================================================
# CRITICAL SECURITY SETTINGS
# =============================================================================

DEBUG = False

ALLOWED_HOSTS = [
    "agrotradee.pythonanywhere.com",
]

# SECURE SETTINGS
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 31536000  # 1 year
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# =============================================================================
# STATIC & MEDIA FILES
# =============================================================================

# WhiteNoise with compression and caching
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# Media files should use a cloud storage in real production
# For now, using local storage with proper permissions
MEDIA_ROOT = os.getenv('MEDIA_ROOT', BASE_DIR / 'media')

# =============================================================================
# DATABASE (Should be PostgreSQL in production)
# =============================================================================

# Uncomment for PostgreSQL:
# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.postgresql',
#         'NAME': config('DB_NAME'),
#         'USER': config('DB_USER'),
#         'PASSWORD': config('DB_PASSWORD'),
#         'HOST': config('DB_HOST'),
#         'PORT': config('DB_PORT', default='5432'),
#         'CONN_MAX_AGE': 600,
#         'OPTIONS': {
#             'sslmode': 'require',
#         },
#     }
# }

# =============================================================================
# CACHING (Redis recommended)
# =============================================================================

# Uncomment for Redis:
# CACHES = {
#     'default': {
#         'BACKEND': 'django.core.cache.backends.redis.RedisCache',
#         'LOCATION': config('REDIS_URL'),
#         'OPTIONS': {
#             'CLIENT_CLASS': 'django_redis.client.DefaultClient',
#         }
#     }
# }

# =============================================================================
# EMAIL CONFIGURATION
# =============================================================================

# EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
# EMAIL_HOST = config('EMAIL_HOST')
# EMAIL_PORT = config('EMAIL_PORT', cast=int)
# EMAIL_USE_TLS = True
# EMAIL_HOST_USER = config('EMAIL_HOST_USER')
# EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD')
# DEFAULT_FROM_EMAIL = config('DEFAULT_FROM_EMAIL')

# =============================================================================
# LOGGING (Production level)
# =============================================================================

LOGGING['handlers']['file']['level'] = 'ERROR'
LOGGING['loggers']['django']['level'] = 'WARNING'
LOGGING['loggers']['apps']['level'] = 'INFO'

# Add error reporting
LOGGING['handlers']['mail_admins'] = {
    'level': 'ERROR',
    'class': 'django.utils.log.AdminEmailHandler',
}
LOGGING['loggers']['django']['handlers'].append('mail_admins')

# =============================================================================
# ADMIN CONFIGURATION
# =============================================================================

# ADMINS = [('Admin', config('ADMIN_EMAIL'))]
# MANAGERS = ADMINS