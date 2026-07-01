"""
Custom validators for user-related fields.
Simplified for testing - make more strict in production.
"""
import re
from django.core.exceptions import ValidationError
from django.utils.deconstruct import deconstructible


@deconstructible
class PhoneNumberValidator:
    """Simple phone number validator."""
    
    def __call__(self, value):
        cleaned = re.sub(r'[\s\-\(\)\.]', '', value)
        
        # Very permissive: 9-16 digits, optional leading +
        if not re.match(r'^[\+]?[0-9]{9,16}$', cleaned):
            raise ValidationError('Enter a valid phone number.')
    
    def __eq__(self, other):
        return isinstance(other, PhoneNumberValidator)


@deconstructible
class BusinessLicenseValidator:
    """Simple business license validator."""
    
    def __call__(self, value):
        cleaned = value.strip()
        
        if len(cleaned) < 3:
            raise ValidationError('License number must be at least 3 characters.')
        
        if len(cleaned) > 50:
            raise ValidationError('License number must be 50 characters or less.')
    
    def __eq__(self, other):
        return isinstance(other, BusinessLicenseValidator)


def validate_business_license_file(value):
    """Validate uploaded business license document."""
    max_size = 5 * 1024 * 1024  # 5MB
    if value.size > max_size:
        raise ValidationError(f'File size must not exceed 5MB.')
    
    allowed = ['.pdf', '.jpg', '.jpeg', '.png']
    import os
    ext = os.path.splitext(value.name)[1].lower()
    if ext not in allowed:
        raise ValidationError(f'Allowed file types: {", ".join(allowed)}')


def validate_farm_size(value):
    """Validate farm size."""
    if value is not None and value <= 0:
        raise ValidationError('Farm size must be greater than 0.')


def validate_crop_list(value):
    """Validate crop list."""
    pass  # Always pass for now