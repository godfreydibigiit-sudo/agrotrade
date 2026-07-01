"""
Users application for AgroTrade.

Handles:
- Custom User model with role-based authentication
- Farmer and Business Owner profile management
- User registration with role-specific forms
- Authentication views (login, logout, password reset)
- Profile management and updates
"""

default_app_config = 'apps.users.apps.UsersConfig'