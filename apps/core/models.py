"""
Abstract base models for AgroTrade application.

Provides common fields and functionality shared across all models
to maintain DRY principles and consistency.
"""

from django.db import models
from django.utils import timezone


class TimeStampedModel(models.Model):
    """
    Abstract base model that provides self-updating 'created_at' 
    and 'updated_at' fields.
    
    All models in the application should inherit from this.
    """
    
    created_at = models.DateTimeField(
        default=timezone.now,
        editable=False,
        help_text='Timestamp when the record was created'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text='Timestamp when the record was last updated'
    )
    
    class Meta:
        abstract = True
        ordering = ['-created_at']
        get_latest_by = 'created_at'


class ActiveManager(models.Manager):
    """
    Manager that returns only active (non-deleted) records.
    Used with SoftDeleteModel for logical deletion.
    """
    
    def get_queryset(self):
        return super().get_queryset().filter(is_active=True)


class SoftDeleteModel(models.Model):
    """
    Abstract model that implements soft deletion.
    Records are marked as inactive instead of being permanently deleted.
    
    This preserves data integrity and allows for data recovery.
    """
    
    is_active = models.BooleanField(
        default=True,
        db_index=True,
        help_text='Designates whether this record should be treated as active.'
    )
    deleted_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text='Timestamp when the record was soft-deleted'
    )
    
    # Default manager returns all objects
    objects = models.Manager()
    
    # Active manager returns only non-deleted objects
    active = ActiveManager()
    
    class Meta:
        abstract = True
    
    def delete(self, using=None, keep_parents=False):
        """
        Override delete to perform soft deletion.
        """
        self.is_active = False
        self.deleted_at = timezone.now()
        self.save(update_fields=['is_active', 'deleted_at', 'updated_at'])
    
    def hard_delete(self, using=None, keep_parents=False):
        """
        Permanently delete the record from the database.
        Use with caution!
        """
        super().delete(using=using, keep_parents=keep_parents)
    
    def restore(self):
        """
        Restore a soft-deleted record.
        """
        self.is_active = True
        self.deleted_at = None
        self.save(update_fields=['is_active', 'deleted_at', 'updated_at'])


class BaseModel(TimeStampedModel, SoftDeleteModel):
    """
    Comprehensive base model that combines timestamp and soft delete
    functionality.
    
    This is the primary base class for all models in AgroTrade.
    """
    
    class Meta:
        abstract = True
        ordering = ['-created_at']
        get_latest_by = 'created_at'