from django.db import models
from django.conf import settings
import uuid


class Category(models.Model):
    """Hierarchical product categories."""
    id          = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name        = models.CharField(max_length=100, db_index=True)
    slug        = models.SlugField(unique=True, db_index=True)
    description = models.TextField(blank=True)
    image       = models.ImageField(upload_to='categories/', blank=True, null=True)
    parent      = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL, related_name='children')
    sort_order  = models.PositiveIntegerField(default=0, db_index=True)
    is_active   = models.BooleanField(default=True, db_index=True)
    meta_title  = models.CharField(max_length=160, blank=True)
    meta_desc   = models.CharField(max_length=320, blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table  = 'categories'
        ordering  = ['sort_order', 'name']
        verbose_name_plural = 'categories'

    def __str__(self):
        return self.name


class Product(models.Model):
    """Core product model with full e-commerce features."""
    STATUS_ACTIVE   = 'active'
    STATUS_DRAFT    = 'draft'
    STATUS_ARCHIVED = 'archived'
    STATUS_CHOICES  = [
        (STATUS_ACTIVE, 'Active'),
        (STATUS_DRAFT,  'Draft'),
        (STATUS_ARCHIVED,'Archived'),
    ]

    id              = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    sku             = models.CharField(max_length=64, unique=True, db_index=True)
    name            = models.CharField(max_length=200, db_index=True)
    slug            = models.SlugField(unique=True, db_index=True)
    description     = models.TextField()
    short_desc      = models.CharField(max_length=300, blank=True)
    category        = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='products', db_index=True)
    price           = models.DecimalField(max_digits=10, decimal_places=2, db_index=True)
    compare_price   = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    cost            = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    status          = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_DRAFT, db_index=True)
    weight          = models.DecimalField(max_digits=8, decimal_places=2, help_text='Weight in grams')
    is_featured     = models.BooleanField(default=False, db_index=True)
    is_best_seller  = models.BooleanField(default=False, db_index=True)
    meta_title      = models.CharField(max_length=160, blank=True)
    meta_desc       = models.CharField(max_length=320, blank=True)
    tags            = models.JSONField(default=list, blank=True)
    avg_rating      = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    review_count    = models.PositiveIntegerField(default=0)
    sold_count      = models.PositiveIntegerField(default=0)
    view_count      = models.PositiveIntegerField(default=0)
    created_at      = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at      = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'products'
        ordering = ['-is_featured', '-sold_count', '-created_at']
        indexes  = [
            models.Index(fields=['status', 'is_featured', 'category']),
            models.Index(fields=['price', 'avg_rating']),
            models.Index(fields=['slug']),
        ]

    def __str__(self):
        return self.name

    @property
    def discount_pct(self):
        if self.compare_price and self.compare_price > self.price:
            return round((1 - self.price / self.compare_price) * 100)
        return 0


class ProductImage(models.Model):
    """Multiple product images with ordering."""
    id         = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product    = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image      = models.ImageField(upload_to='products/')
    alt_text   = models.CharField(max_length=200, blank=True)
    sort_order = models.PositiveIntegerField(default=0)
    is_primary = models.BooleanField(default=False)

    class Meta:
        db_table = 'product_images'
        ordering = ['sort_order']


class ProductVariant(models.Model):
    """Product variants (size, weight options)."""
    id          = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product     = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='variants')
    name        = models.CharField(max_length=100)  # "500g", "1kg", "2kg"
    sku         = models.CharField(max_length=64, unique=True)
    price       = models.DecimalField(max_digits=10, decimal_places=2)
    compare_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    is_active   = models.BooleanField(default=True)
    sort_order  = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = 'product_variants'
        ordering = ['sort_order']


class Inventory(models.Model):
    """Real-time inventory tracking with warehouse location."""
    id                = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product           = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='inventory')
    quantity_on_hand  = models.IntegerField(default=0, db_index=True)
    quantity_reserved = models.IntegerField(default=0)
    quantity_incoming = models.IntegerField(default=0)
    reorder_point     = models.IntegerField(default=10)
    reorder_qty       = models.IntegerField(default=50)
    warehouse_location= models.CharField(max_length=50, blank=True)
    track_inventory   = models.BooleanField(default=True)
    allow_backorder   = models.BooleanField(default=False)
    updated_at        = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'inventory'

    @property
    def available_qty(self):
        return self.quantity_on_hand - self.quantity_reserved

    @property
    def is_in_stock(self):
        return self.available_qty > 0 or not self.track_inventory


class Coupon(models.Model):
    """Flexible coupon/discount system."""
    TYPE_PERCENTAGE = 'percentage'
    TYPE_FIXED      = 'fixed'
    TYPE_FREE_SHIP  = 'free_shipping'
    TYPE_CHOICES    = [
        (TYPE_PERCENTAGE, 'Percentage Off'),
        (TYPE_FIXED,      'Fixed Amount'),
        (TYPE_FREE_SHIP,  'Free Shipping'),
    ]

    id              = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code            = models.CharField(max_length=50, unique=True, db_index=True)
    type            = models.CharField(max_length=20, choices=TYPE_CHOICES)
    value           = models.DecimalField(max_digits=10, decimal_places=2)
    min_order_value = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    max_discount    = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    usage_limit     = models.PositiveIntegerField(null=True, blank=True)
    usage_per_user  = models.PositiveIntegerField(default=1)
    times_used      = models.PositiveIntegerField(default=0)
    is_active       = models.BooleanField(default=True, db_index=True)
    valid_from      = models.DateTimeField()
    valid_until     = models.DateTimeField(db_index=True)
    applies_to      = models.ManyToManyField(Product, blank=True)
    created_by      = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    created_at      = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'coupons'
