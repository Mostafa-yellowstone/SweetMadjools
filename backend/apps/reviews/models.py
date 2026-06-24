from django.db import models
from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from apps.products.models import Product
from apps.orders.models import Order
import uuid


class Review(models.Model):
    """Verified customer product reviews."""
    STATUS_PENDING  = 'pending'
    STATUS_APPROVED = 'approved'
    STATUS_REJECTED = 'rejected'
    STATUS_CHOICES  = [
        (STATUS_PENDING,  'Pending Moderation'),
        (STATUS_APPROVED, 'Approved'),
        (STATUS_REJECTED, 'Rejected'),
    ]

    id          = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product     = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews', db_index=True)
    user        = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reviews')
    order       = models.ForeignKey(Order, null=True, blank=True, on_delete=models.SET_NULL)
    rating      = models.PositiveSmallIntegerField(
        db_index=True,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    title       = models.CharField(max_length=200)
    body        = models.TextField()
    status      = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING, db_index=True)
    is_verified = models.BooleanField(default=False)  # Verified purchase
    helpful_yes = models.PositiveIntegerField(default=0)
    helpful_no  = models.PositiveIntegerField(default=0)
    images      = models.JSONField(default=list)  # List of image URLs
    moderated_by= models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='moderated_reviews')
    moderated_at= models.DateTimeField(null=True, blank=True)
    created_at  = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        db_table     = 'reviews'
        unique_together = ('product', 'user', 'order')
        ordering     = ['-created_at']
        indexes      = [
            models.Index(fields=['product', 'status', 'rating']),
            models.Index(fields=['user', 'created_at']),
        ]
