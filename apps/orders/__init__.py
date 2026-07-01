"""
Orders application for AgroTrade.

Handles:
- Input orders (Farmers buying from Business Owners)
- Output orders (Business Owners buying from Farmers)
- Order lifecycle management (PENDING → CONFIRMED → DELIVERED → COMPLETED)
- Order status transitions and validation
- Inventory synchronization
- Order history and tracking
"""

default_app_config = 'apps.orders.apps.OrdersConfig'