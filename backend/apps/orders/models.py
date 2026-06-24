from django.db import models
from django.conf import settings
from apps.products.models import Product, ProductVariant, Coupon
import uuid


class Order(models.Model):
    """Full e-commerce order with lifecycle management."""
    STATUS_PENDING    = 'pending'
    STATUS_CONFIRMED  = 'confirmed'
    STATUS_PROCESSING = 'processing'
    STATUS_SHIPPED    = 'shipped'
    STATUS_DELIVERED  = 'delivered'
    STATUS_CANCELLED  = 'cancelled'
    STATUS_REFUNDED   = 'refunded'
    STATUS_CHOICES = [
        (STATUS_PENDING,    'Pending Payment'),
        (STATUS_CONFIRMED,  'Confirmed'),
        (STATUS_PROCESSING, 'Processing'),
        (STATUS_SHIPPED,    'Shipped'),
        (STATUS_DELIVERED,  'Delivered'),
        (STATUS_CANCELLED,  'Cancelled'),
        (STATUS_REFUNDED,   'Refunded'),
    ]

    id              = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order_number    = models.CharField(max_length=20, unique=True, db_index=True)
    user            = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='orders', db_index=True)
    email           = models.EmailField(db_index=True)
    phone           = models.CharField(max_length=20, blank=True)
    status          = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING, db_index=True)
    # Pricing
    subtotal        = models.DecimalField(max_digits=12, decimal_places=2)
    tax_amount      = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    shipping_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total           = models.DecimalField(max_digits=12, decimal_places=2, db_index=True)
    currency        = models.CharField(max_length=3, default='USD')
    # Addresses (snapshots at time of order)
    shipping_address= models.JSONField()
    billing_address = models.JSONField()
    # Coupon
    coupon          = models.ForeignKey(Coupon, null=True, blank=True, on_delete=models.SET_NULL)
    coupon_code     = models.CharField(max_length=50, blank=True)
    # Shipping
    shipping_method = models.CharField(max_length=100, blank=True)
    tracking_number = models.CharField(max_length=100, blank=True)
    tracking_url    = models.URLField(blank=True)
    estimated_delivery = models.DateField(null=True, blank=True)
    shipped_at      = models.DateTimeField(null=True, blank=True)
    delivered_at    = models.DateTimeField(null=True, blank=True)
    # Metadata
    notes           = models.TextField(blank=True)
    ip_address      = models.GenericIPAddressField(null=True, blank=True)
    user_agent      = models.TextField(blank=True)
    source          = models.CharField(max_length=50, default='website')
    created_at      = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at      = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'orders'
        ordering = ['-created_at']
        indexes  = [
            models.Index(fields=['status', 'created_at']),
            models.Index(fields=['user', 'status']),
            models.Index(fields=['email', 'created_at']),
        ]

    def __str__(self):
        return f'Order #{self.order_number}'

    def generate_order_number(self):
        import random, string
        prefix = 'SM'
        suffix = ''.join(random.choices(string.digits, k=8))
        return f'{prefix}{suffix}'

    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = self.generate_order_number()
        super().save(*args, **kwargs)


class OrderItem(models.Model):
    """Individual line items within an order."""
    id           = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order        = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product      = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='order_items')
    variant      = models.ForeignKey(ProductVariant, null=True, blank=True, on_delete=models.PROTECT)
    product_name = models.CharField(max_length=200)  # Snapshot
    product_sku  = models.CharField(max_length=64)   # Snapshot
    quantity     = models.PositiveIntegerField()
    unit_price   = models.DecimalField(max_digits=10, decimal_places=2)
    total_price  = models.DecimalField(max_digits=12, decimal_places=2)
    weight       = models.DecimalField(max_digits=8, decimal_places=2, default=0)

    class Meta:
        db_table = 'order_items'


class Wishlist(models.Model):
    """Customer wishlist."""
    id         = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user       = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='wishlist')
    product    = models.ForeignKey(Product, on_delete=models.CASCADE)
    added_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'wishlist'
        unique_together = ('user', 'product')
