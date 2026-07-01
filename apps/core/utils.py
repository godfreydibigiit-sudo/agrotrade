"""
Utility functions for the AgroTrade application.

Contains helper functions that don't fit into models or views:
- Order number generation
- Slug generation
- File validation
- Date formatting
- Pagination helpers
"""

import uuid
import hashlib
from datetime import datetime
from typing import Optional, Tuple
from django.utils import timezone
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from slugify import slugify


def generate_order_number(order_type: str = 'AGT') -> str:
    """
    Generate a unique order number.
    
    Format: AGT-YYYYMMDD-XXXXXX (where XXXXXX is a short hash)
    
    Args:
        order_type: Prefix for the order number (default: 'AGT')
    
    Returns:
        A unique order number string
    """
    today = timezone.now().strftime('%Y%m%d')
    unique_id = str(uuid.uuid4().int)[:6]
    return f"{order_type}-{today}-{unique_id}"


def generate_transaction_id() -> str:
    """
    Generate a unique transaction ID for simulated payments.
    
    Format: TXN-YYYYMMDD-XXXX-XXXX (UUID-based)
    
    Returns:
        A unique transaction ID string
    """
    unique_id = str(uuid.uuid4()).replace('-', '')[:16]
    today = timezone.now().strftime('%Y%m%d')
    return f"TXN-{today}-{unique_id[:4]}-{unique_id[4:8]}"


def generate_unique_slug(instance, source_field: str, slug_field: str = 'slug') -> str:
    """
    Generate a unique slug for a model instance.
    
    Args:
        instance: The model instance
        source_field: The field to generate slug from
        slug_field: The field to store slug in
    
    Returns:
        A unique slug string
    """
    source_value = getattr(instance, source_field, '')
    base_slug = slugify(source_value)
    
    # Get the model class
    model_class = instance.__class__
    
    # Ensure uniqueness
    unique_slug = base_slug
    counter = 1
    
    while model_class.objects.filter(**{slug_field: unique_slug}).exclude(pk=instance.pk).exists():
        unique_slug = f"{base_slug}-{counter}"
        counter += 1
    
    return unique_slug


def validate_file_size(file, max_size_mb: int = 5) -> Tuple[bool, Optional[str]]:
    """
    Validate file size doesn't exceed the maximum allowed.
    
    Args:
        file: The uploaded file object
        max_size_mb: Maximum file size in megabytes
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    max_size_bytes = max_size_mb * 1024 * 1024
    
    if file.size > max_size_bytes:
        return False, f"File size must not exceed {max_size_mb}MB. Your file is {file.size / (1024 * 1024):.2f}MB."
    
    return True, None


def validate_file_extension(file, allowed_extensions: list) -> Tuple[bool, Optional[str]]:
    """
    Validate file extension is in the allowed list.
    
    Args:
        file: The uploaded file object
        allowed_extensions: List of allowed extensions (e.g., ['.jpg', '.png'])
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    import os
    ext = os.path.splitext(file.name)[1].lower()
    
    if ext not in allowed_extensions:
        allowed = ', '.join(allowed_extensions)
        return False, f"File type not allowed. Allowed types: {allowed}"
    
    return True, None


def get_paginated_objects(queryset, page_number: int, per_page: int = 12):
    """
    Paginate a queryset and return paginated data.
    
    Args:
        queryset: The queryset to paginate
        page_number: The current page number
        per_page: Number of items per page
    
    Returns:
        Tuple of (page_obj, is_paginated)
    """
    paginator = Paginator(queryset, per_page)
    
    try:
        page_obj = paginator.page(page_number)
    except PageNotAnInteger:
        # If page is not an integer, deliver first page
        page_obj = paginator.page(1)
    except EmptyPage:
        # If page is out of range, deliver last page
        page_obj = paginator.page(paginator.num_pages)
    
    return page_obj, page_obj.has_other_pages()


def format_currency(amount: float, currency: str = 'TZS') -> str:
    """
    Format a decimal amount as currency string.
    
    Args:
        amount: The amount to format
        currency: Currency code (default: TZS for Tanzanian Shilling)
    
    Returns:
        Formatted currency string
    """
    if amount is None:
        return f"{currency} 0.00"
    
    return f"{currency} {amount:,.2f}"


def calculate_order_total(unit_price: float, quantity: float) -> float:
    """
    Calculate the total for an order item.
    
    Args:
        unit_price: Price per unit
        quantity: Quantity ordered
    
    Returns:
        Total amount
    """
    return round(unit_price * quantity, 2)


def get_client_ip(request) -> str:
    """
    Get the client IP address from request.
    
    Args:
        request: Django request object
    
    Returns:
        Client IP address string
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0].strip()
    else:
        ip = request.META.get('REMOTE_ADDR', '0.0.0.0')
    
    return ip


def hash_file_content(file) -> str:
    """
    Generate MD5 hash of file content for integrity checks.
    
    Args:
        file: The file object
    
    Returns:
        MD5 hash string
    """
    md5_hash = hashlib.md5()
    
    for chunk in file.chunks():
        md5_hash.update(chunk)
    
    return md5_hash.hexdigest()


def get_file_upload_path(instance, filename: str, folder: str) -> str:
    """
    Generate a unique file path for uploads.
    
    Args:
        instance: The model instance
        filename: Original filename
        folder: Upload folder name
    
    Returns:
        Upload path string (e.g., 'products/product_123_image.jpg')
    """
    import os
    ext = os.path.splitext(filename)[1].lower()
    new_filename = f"{uuid.uuid4().hex}{ext}"
    
    return f"{folder}/{new_filename}"