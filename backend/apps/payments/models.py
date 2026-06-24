from django.db import models
from apps.orders.models import Order
import uuid


class Payment(models.Model):
    """Payment records with full audit trail."""
    STATUS_PENDING   = 'pending'
    STATUS_SUCCESS   = 'succeeded'
    STATUS_FAILED    = 'failed'
    STATUS_REFUNDED  = 'refunded'
    STATUS_CHOICES   = [
        (STATUS_PENDING,  'Pending'),
        (STATUS_SUCCESS,  'Succeeded'),
        (STATUS_FAILED,   'Failed'),
        (STATUS_REFUNDED, 'Refunded'),
    ]

    METHOD_CARD    = 'card'
    METHOD_PAYPAL  = 'paypal'
    METHOD_APPLE   = 'apple_pay'
    METHOD_GOOGLE  = 'google_pay'
    METHOD_CHOICES = [
        (METHOD_CARD,   'Credit/Debit Card'),
        (METHOD_PAYPAL, 'PayPal'),
        (METHOD_APPLE,  'Apple Pay'),
        (METHOD_GOOGLE, 'Google Pay'),
    ]

    id               = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order            = models.ForeignKey(Order, on_delete=models.PROTECT, related_name='payments')
    gateway          = models.CharField(max_length=50, default='stripe')
    gateway_payment_id = models.CharField(max_length=200, unique=True, db_index=True)
    gateway_charge_id  = models.CharField(max_length=200, blank=True)
    method           = models.CharField(max_length=20, choices=METHOD_CHOICES, default=METHOD_CARD)
    status           = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING, db_index=True)
    amount           = models.DecimalField(max_digits=12, decimal_places=2)
    currency         = models.CharField(max_length=3, default='USD')
    card_last4       = models.CharField(max_length=4, blank=True)
    card_brand       = models.CharField(max_length=20, blank=True)
    billing_address  = models.JSONField(null=True, blank=True)
    metadata         = models.JSONField(default=dict)
    failure_code     = models.CharField(max_length=100, blank=True)
    failure_message  = models.TextField(blank=True)
    refunded_amount  = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    refunded_at      = models.DateTimeField(null=True, blank=True)
    created_at       = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = 'payments'
        indexes  = [
            models.Index(fields=['order', 'status']),
            models.Index(fields=['gateway_payment_id']),
        ]
