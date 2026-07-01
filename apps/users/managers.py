"""
Custom managers for User model.
"""
import re
import uuid
from django.contrib.auth.models import BaseUserManager
from django.db import models
from django.utils import timezone


class UserQuerySet(models.QuerySet):
    """Custom queryset for User model with role filtering."""
    
    def farmers(self):
        return self.filter(role='FARMER')
    
    def business_owners(self):
        return self.filter(role='BUSINESS_OWNER')
    
    def admins(self):
        return self.filter(role='ADMIN')
    
    def active(self):
        return self.filter(is_active=True)


class UserManager(BaseUserManager):
    """
    Custom manager for User model.
    Uses email as the unique identifier with auto-generated username.
    """
    
    def get_queryset(self):
        return UserQuerySet(self.model, using=self._db)
    
    def _generate_username(self, email='', first_name='', last_name=''):
        """
        Generate a unique username from available data.
        """
        if email:
            base = email.split('@')[0].lower()
        elif first_name and last_name:
            base = f"{first_name}{last_name}".lower()
        elif first_name:
            base = first_name.lower()
        else:
            base = 'user'
        
        # Remove special characters
        base = re.sub(r'[^a-z0-9]', '', base)
        
        # Ensure minimum length
        if len(base) < 3:
            base = f"user{base}"
        
        # Truncate to reasonable length
        base = base[:25]
        
        # Find unique username
        username = base
        counter = 1
        
        while self.filter(username=username).exists():
            username = f"{base}{counter}"
            counter += 1
            # Prevent infinite loop
            if counter > 1000:
                username = f"{base}{uuid.uuid4().hex[:8]}"
                break
        
        return username
    
    def create_user(self, email, password=None, **extra_fields):
        """
        Create and save a regular user with the given email and password.
        
        FIX: Only set username if NOT already provided in extra_fields.
        """
        if not email:
            raise ValueError('Users must have an email address')
        
        email = self.normalize_email(email)
        
        # Only generate username if not explicitly provided
        if 'username' not in extra_fields or not extra_fields.get('username'):
            extra_fields['username'] = self._generate_username(
                email=email,
                first_name=extra_fields.get('first_name', ''),
                last_name=extra_fields.get('last_name', ''),
            )
        
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, email, password=None, **extra_fields):
        """
        Create and save a SuperUser with the given email and password.
        
        FIX: Don't pass username if it's already in extra_fields.
        """
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('role', 'ADMIN')
        
        # Only generate username if not provided
        if 'username' not in extra_fields or not extra_fields.get('username'):
            extra_fields['username'] = self._generate_username(
                email=email,
                first_name=extra_fields.get('first_name', ''),
            )
        
        return self.create_user(email, password, **extra_fields)
    
    def farmers(self):
        return self.get_queryset().farmers()
    
    def business_owners(self):
        return self.get_queryset().business_owners()