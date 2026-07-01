"""
Core application for AgroTrade.

This app contains shared functionality used across all other apps:
- Abstract base models
- Custom model managers
- View mixins for authentication and role-based access
- Utility functions
- Custom template tags and context processors
- Application constants and enums
"""

default_app_config = 'apps.core.apps.CoreConfig'