"""
Django base settings for AgroTrade project.

Contains all common settings shared across development and production
environments. Follows Django best practices for security and performance.
"""

import os
from pathlib import Path
from decouple import config, Csv
from django.contrib.messages import constants as messages

# =============================================================================
# PATH CONFIGURATION
# =============================================================================

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Apps directory
APPS_DIR = BASE_DIR / 'apps'

# =============================================================================
# SECURITY SETTINGS
# =============================================================================

SECRET_KEY = config('SECRET_KEY', default='django-insecure-dev-key-change-in-production')

DEBUG = config('DEBUG', default=False, cast=bool)

ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='', cast=Csv())

# =============================================================================
# APPLICATION DEFINITION
# =============================================================================

DJANGO_APPS = [
    'jazzmin',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
]

THIRD_PARTY_APPS = [
    'crispy_forms',
    'crispy_bootstrap5',
    'django_cleanup',  # Auto-delete file when model is deleted
]

LOCAL_APPS = [
    'apps.core',
    'apps.users',
    'apps.products',
    'apps.orders',
    'apps.payments',
    'apps.notifications',
    'apps.reports',
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

# =============================================================================
# JAZZMIN SETTINGS - Modern SaaS Admin Dashboard
# =============================================================================

JAZZMIN_SETTINGS = {
    # Site branding
    "site_title": "AgroTrade Admin",
    "site_header": "AgroTrade",
    "site_brand": "AgroTrade",
    "site_logo": None,  # Add path to logo if available: "images/logo.svg"
    "site_logo_classes": "img-circle",
    "site_icon": None,
    "welcome_sign": "Welcome to AgroTrade Administration",
    "copyright": "AgroTrade Ltd",
    
    # Search
    "search_model": ["users.User", "products.Product", "orders.Order"],
    
    # User avatar
    "user_avatar": None,
    
    ############
    # Top Menu #
    ############
    "topmenu_links": [
        # URL that gets reversed
        {"name": "Home", "url": "admin:index", "permissions": ["auth.view_user"]},
        # External URL that opens in a new window
        {"name": "View Site", "url": "core:home", "new_window": True},
        # Model admin to link to
        {"model": "users.User"},
        # App with dropdown menu
        {"app": "products"},
    ],
    
    #############
    # User Menu #
    #############
    "usermenu_links": [
        {"name": "View Site", "url": "core:home", "new_window": True},
        {"model": "users.user"},
    ],
    
    #############
    # Side Menu #
    #############
    "show_sidebar": True,
    "navigation_expanded": True,
    "hide_apps": [],
    "hide_models": [],
    
    # Custom icons for side menu apps
    "icons": {
        # Django default apps
        "auth": "fas fa-users-cog",
        "auth.user": "fas fa-user",
        "auth.Group": "fas fa-users",
        "admin.LogEntry": "fas fa-history",
        "sessions.Session": "fas fa-clock",
        "contenttypes.ContentType": "fas fa-cubes",
        
        # AgroTrade apps
        "users": "fas fa-users",
        "users.User": "fas fa-user-circle",
        "users.FarmerProfile": "fas fa-tractor",
        "users.BusinessProfile": "fas fa-building",
        "products": "fas fa-boxes",
        "products.Category": "fas fa-tags",
        "products.Product": "fas fa-box",
        "products.Harvest": "fas fa-seedling",
        "orders": "fas fa-shopping-cart",
        "orders.Order": "fas fa-clipboard-list",
        "orders.OrderItem": "fas fa-list-ol",
        "payments": "fas fa-credit-card",
        "payments.Payment": "fas fa-money-bill-wave",
        "notifications": "fas fa-bell",
        "notifications.Notification": "fas fa-envelope",
        "reports": "fas fa-chart-bar",
        "core": "fas fa-cog",
    },
    
    # Custom icons for specific models
    "default_icon_parents": "fas fa-chevron-circle-right",
    "default_icon_children": "fas fa-circle",
    
    #################
    # Related Modal #
    #################
    "related_modal_active": True,
    
    #############
    # UI Tweaks #
    #############
    "custom_css": None,
    "custom_js": None,
    "use_google_fonts_cdn": True,
    "show_ui_builder": False,
    
    ###############
    # Change view #
    ###############
    "changeform_format": "horizontal_tabs",
    "changeform_format_overrides": {
        "users.user": "collapsible",
        "users.businessprofile": "vertical_tabs",
    },
    
    # Language chooser
    "language_chooser": False,
}

# =============================================================================
# JAZZMIN UI TWEAKS - Visual Customization
# =============================================================================

JAZZMIN_UI_TWEAKS = {
    # Theme
    "navbar_small_text": False,
    "footer_small_text": False,
    "body_small_text": False,
    "brand_small_text": False,
    "brand_colour": "navbar-dark",
    "accent": "accent-teal",
    "navbar": "navbar-dark",
    "no_navbar_border": False,
    "navbar_fixed": True,
    "layout_boxed": False,
    "footer_fixed": False,
    "sidebar_fixed": True,
    "sidebar": "sidebar-dark-teal",
    "sidebar_nav_small_text": False,
    "sidebar_disable_expand": False,
    "sidebar_nav_child_indent": True,
    "sidebar_nav_compact_style": False,
    "sidebar_nav_legacy_style": False,
    "sidebar_nav_flat_style": False,
    "theme": "default",
    "dark_mode_theme": None,
    "button_classes": {
        "primary": "btn-outline-primary",
        "secondary": "btn-outline-secondary",
        "info": "btn-info",
        "warning": "btn-warning",
        "danger": "btn-danger",
        "success": "btn-success",
    },
    "actions_sticky_top": True,

    # Custom CSS & JS
    "custom_css": "css/admin-custom.css",
    "custom_js": "js/admin-custom.js",
}

# =============================================================================
# MIDDLEWARE CONFIGURATION
# =============================================================================

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',  # Static files in production
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# =============================================================================
# URL CONFIGURATION
# =============================================================================

ROOT_URLCONF = 'config.urls'

WSGI_APPLICATION = 'config.wsgi.application'

ASGI_APPLICATION = 'config.asgi.application'

# =============================================================================
# TEMPLATE CONFIGURATION
# =============================================================================

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                # Django default context processors
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                # Custom context processors
                'apps.core.context_processors.site_settings',
                'apps.core.context_processors.notifications_context',
                'apps.core.context_processors.user_role_context',
            ],
            'builtins': [
                'apps.core.templatetags.core_tags',
            ],
        },
    },
]

# =============================================================================
# DATABASE CONFIGURATION
# =============================================================================

# Using dj-database-url for flexible database configuration
# Default: SQLite for development
DATABASE_URL = config('DATABASE_URL', default=f'sqlite:///{BASE_DIR / "db.sqlite3"}')

import dj_database_url
DATABASES = {
    'default': dj_database_url.parse(DATABASE_URL, conn_max_age=600)
}

# =============================================================================
# AUTHENTICATION & AUTHORIZATION
# =============================================================================

# Custom User Model
AUTH_USER_MODEL = 'users.User'

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {
            'min_length': 8,
        }
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Authentication backends
AUTHENTICATION_BACKENDS = [
    'django.contrib.auth.backends.ModelBackend',
]

# Login/Logout URLs
LOGIN_URL = 'users:login'
LOGIN_REDIRECT_URL = 'core:dashboard'
LOGOUT_REDIRECT_URL = 'core:home'

# =============================================================================
# INTERNATIONALIZATION
# =============================================================================

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'Africa/Nairobi'  # East African timezone

USE_I18N = True

USE_TZ = True

# =============================================================================
# STATIC FILES CONFIGURATION (CSS, JavaScript, Images)
# =============================================================================

STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static']

# WhiteNoise configuration for production static files
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# Static files finders
STATICFILES_FINDERS = [
    'django.contrib.staticfiles.finders.FileSystemFinder',
    'django.contrib.staticfiles.finders.AppDirectoriesFinder',
]

# =============================================================================
# MEDIA FILES CONFIGURATION (User uploaded files)
# =============================================================================

MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

# =============================================================================
# CRISPY FORMS CONFIGURATION
# =============================================================================

CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"
CRISPY_TEMPLATE_PACK = "bootstrap5"

# =============================================================================
# MESSAGES CONFIGURATION
# =============================================================================

MESSAGE_TAGS = {
    messages.DEBUG: 'alert-info',
    messages.INFO: 'alert-info',
    messages.SUCCESS: 'alert-success',
    messages.WARNING: 'alert-warning',
    messages.ERROR: 'alert-danger',
}

MESSAGE_STORAGE = 'django.contrib.messages.storage.session.SessionStorage'

# =============================================================================
# SESSION CONFIGURATION
# =============================================================================

SESSION_COOKIE_AGE = 1209600  # 2 weeks in seconds
SESSION_COOKIE_SECURE = False  # Set True in production
SESSION_EXPIRE_AT_BROWSER_CLOSE = False

# =============================================================================
# CSRF CONFIGURATION
# =============================================================================

CSRF_TRUSTED_ORIGINS = config('CSRF_TRUSTED_ORIGINS', default='', cast=Csv())
CSRF_COOKIE_SECURE = False  # Set True in production
CSRF_COOKIE_HTTPONLY = True

# =============================================================================
# SECURITY HEADERS
# =============================================================================

SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'

# =============================================================================
# FILE UPLOAD CONFIGURATION
# =============================================================================

FILE_UPLOAD_MAX_MEMORY_SIZE = 5242880  # 5MB
FILE_UPLOAD_PERMISSIONS = 0o644
DATA_UPLOAD_MAX_MEMORY_SIZE = 5242880  # 5MB

# Allowed file types
ALLOWED_IMAGE_TYPES = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
ALLOWED_DOCUMENT_TYPES = ['application/pdf', 'image/jpeg', 'image/png']

# =============================================================================
# APPLICATION-SPECIFIC SETTINGS
# =============================================================================

# AgroTrade Settings
AGROTRADE = {
    'ORDER_NUMBER_PREFIX': 'AGT',
    'BUSINESS_LICENSE_REQUIRED': True,
    'SIMULATED_PAYMENT': True,
    'MAX_ORDER_QUANTITY': 10000,
    'NOTIFICATION_POLL_INTERVAL': 30000,  # 30 seconds in milliseconds
    'SUPPORTED_CROPS': [
        'maize', 'rice', 'beans', 'wheat', 'sorghum',
        'millet', 'cassava', 'potatoes', 'tomatoes', 'onions',
        'cabbage', 'kale', 'spinach', 'bananas', 'coffee',
        'tea', 'sugarcane', 'cotton', 'sunflower', 'soybeans',
    ],
    'INPUT_CATEGORIES': [
        'fertilizers', 'seeds', 'pesticides', 'herbicides',
        'tools', 'equipment', 'irrigation', 'animal_feed',
        'veterinary', 'packaging',
    ],
}

# =============================================================================
# LOGGING CONFIGURATION
# =============================================================================

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
        },
        'file': {
            'level': 'WARNING',
            'class': 'logging.FileHandler',
            'filename': BASE_DIR / 'logs' / 'django.log',
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': 'INFO',
            'propagate': True,
        },
        'apps': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}

# Create logs directory if it doesn't exist
LOGS_DIR = BASE_DIR / 'logs'
LOGS_DIR.mkdir(exist_ok=True)

# =============================================================================
# DEFAULT AUTO FIELD
# =============================================================================

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'