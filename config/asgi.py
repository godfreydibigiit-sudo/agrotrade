"""
ASGI config for AgroTrade project.

It exposes the ASGI callable as a module-level variable named ``application``.
Used for async-capable servers like Daphne, Uvicorn, etc.
"""

import os
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

application = get_asgi_application()