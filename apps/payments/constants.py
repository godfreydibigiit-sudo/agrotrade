"""
Constants for Payments app.
"""

from apps.core.constants import PaymentStatus

# Payment methods
PAYMENT_METHODS = [
    ('SIMULATED', 'Simulated Payment'),
    ('MOBILE_MONEY', 'Mobile Money (M-Pesa, Tigo Pesa)'),
    ('BANK_TRANSFER', 'Bank Transfer'),
    ('CASH', 'Cash on Delivery'),
]

# Payment processing time (seconds) - for simulation
SIMULATED_PROCESSING_TIME = 2  # 2 seconds delay for realism

# Transaction ID prefix
TXN_PREFIX = 'TXN'

# Payment success rate for simulation (percentage)
SIMULATED_SUCCESS_RATE = 95  # 95% success rate