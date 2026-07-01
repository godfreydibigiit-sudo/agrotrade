"""
Signal handlers for User-related events.
"""
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model

from apps.core.constants import UserRole

User = get_user_model()


@receiver(pre_save, sender=User)
def ensure_username_before_save(sender, instance, **kwargs):
    """
    FINAL SAFETY NET: Ensure username exists before ANY save.
    This runs before model save() method.
    """
    if not instance.username:
        import re
        import uuid
        
        # Generate from email
        if instance.email:
            base = instance.email.split('@')[0].lower()
        elif instance.first_name:
            base = instance.first_name.lower()
        else:
            base = 'user'
        
        base = re.sub(r'[^a-z0-9]', '', base)[:25]
        
        if len(base) < 3:
            base = f"user{base}"
        
        # Check uniqueness
        username = base
        counter = 1
        
        while User.objects.filter(username=username).exclude(pk=instance.pk).exists():
            username = f"{base}{counter}"
            counter += 1
            
            if counter > 100:
                username = f"{base}{uuid.uuid4().hex[:8]}"
                break
        
        instance.username = username


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """
    Automatically create the appropriate profile when a new User is created.
    """
    if created:
        if instance.role == UserRole.FARMER:
            from apps.users.models import FarmerProfile
            FarmerProfile.objects.get_or_create(user=instance)
        
        elif instance.role == UserRole.BUSINESS_OWNER:
            from apps.users.models import BusinessProfile
            BusinessProfile.objects.get_or_create(
                user=instance,
                defaults={
                    'business_name': instance.get_full_name() or 'New Business',
                    'business_license_number': f"PENDING-{instance.pk}",
                    'business_address': 'To be updated',
                    'business_type': 'To be specified',
                }
            )