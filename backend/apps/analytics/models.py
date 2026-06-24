from django.db import models
from django.conf import settings
import uuid


class PageView(models.Model):
    """Tracks page views and sessions for analytics."""
    id            = models.BigAutoField(primary_key=True)
    session_id    = models.CharField(max_length=64, db_index=True)
    user          = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    page          = models.CharField(max_length=500, db_index=True)
    referrer      = models.CharField(max_length=500, blank=True)
    utm_source    = models.CharField(max_length=100, blank=True)
    utm_medium    = models.CharField(max_length=100, blank=True)
    utm_campaign  = models.CharField(max_length=100, blank=True)
    ip_address    = models.GenericIPAddressField(null=True, blank=True)
    country       = models.CharField(max_length=100, blank=True, db_index=True)
    device_type   = models.CharField(max_length=20, blank=True)
    browser       = models.CharField(max_length=50, blank=True)
    duration_sec  = models.PositiveIntegerField(null=True, blank=True)
    created_at    = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = 'page_views'
        indexes  = [
            models.Index(fields=['created_at', 'page']),
            models.Index(fields=['session_id', 'created_at']),
        ]


class AuditLog(models.Model):
    """Full audit trail for compliance and debugging."""
    id         = models.BigAutoField(primary_key=True)
    user       = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    action     = models.CharField(max_length=100, db_index=True)
    model_name = models.CharField(max_length=100, db_index=True)
    object_id  = models.CharField(max_length=64, blank=True)
    changes    = models.JSONField(default=dict)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = 'audit_logs'
        ordering = ['-created_at']
        indexes  = [
            models.Index(fields=['model_name', 'object_id', 'created_at']),
            models.Index(fields=['user', 'created_at']),
        ]


class Notification(models.Model):
    """User notifications system."""
    TYPE_ORDER   = 'order'
    TYPE_PROMO   = 'promo'
    TYPE_REVIEW  = 'review'
    TYPE_SYSTEM  = 'system'
    TYPE_CHOICES = [
        (TYPE_ORDER,  'Order Update'),
        (TYPE_PROMO,  'Promotion'),
        (TYPE_REVIEW, 'Review Request'),
        (TYPE_SYSTEM, 'System'),
    ]

    id         = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user       = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    type       = models.CharField(max_length=20, choices=TYPE_CHOICES, db_index=True)
    title      = models.CharField(max_length=200)
    message    = models.TextField()
    action_url = models.CharField(max_length=300, blank=True)
    is_read    = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = 'notifications'
        ordering = ['-created_at']
        indexes  = [models.Index(fields=['user', 'is_read', 'created_at'])]
