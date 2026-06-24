from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.utils import timezone
import uuid


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra):
        if not email:
            raise ValueError('Email is required')
        user = self.model(email=self.normalize_email(email), **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra):
        extra.setdefault('is_staff', True)
        extra.setdefault('is_superuser', True)
        return self.create_user(email, password, **extra)


class User(AbstractBaseUser, PermissionsMixin):
    """Custom user model with email authentication and role-based access."""
    ROLE_CUSTOMER = 'customer'
    ROLE_STAFF    = 'staff'
    ROLE_ADMIN    = 'admin'
    ROLE_CHOICES  = [
        (ROLE_CUSTOMER, 'Customer'),
        (ROLE_STAFF,    'Staff'),
        (ROLE_ADMIN,    'Admin'),
    ]

    id            = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email         = models.EmailField(unique=True, db_index=True)
    first_name    = models.CharField(max_length=80)
    last_name     = models.CharField(max_length=80)
    phone         = models.CharField(max_length=20, blank=True)
    role          = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_CUSTOMER, db_index=True)
    avatar        = models.ImageField(upload_to='avatars/', blank=True, null=True)
    date_of_birth = models.DateField(null=True, blank=True)
    loyalty_points= models.PositiveIntegerField(default=0)
    is_active     = models.BooleanField(default=True)
    is_staff      = models.BooleanField(default=False)
    email_verified= models.BooleanField(default=False)
    created_at    = models.DateTimeField(default=timezone.now, db_index=True)
    updated_at    = models.DateTimeField(auto_now=True)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)

    objects = UserManager()
    USERNAME_FIELD  = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    class Meta:
        db_table = 'users'
        indexes = [
            models.Index(fields=['email', 'is_active']),
            models.Index(fields=['role', 'created_at']),
        ]

    def __str__(self):
        return f'{self.first_name} {self.last_name} <{self.email}>'

    @property
    def full_name(self):
        return f'{self.first_name} {self.last_name}'


class Address(models.Model):
    """Reusable shipping/billing address model."""
    TYPE_SHIPPING = 'shipping'
    TYPE_BILLING  = 'billing'
    TYPE_CHOICES  = [(TYPE_SHIPPING, 'Shipping'), (TYPE_BILLING, 'Billing')]

    id           = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user         = models.ForeignKey(User, on_delete=models.CASCADE, related_name='addresses')
    type         = models.CharField(max_length=10, choices=TYPE_CHOICES, default=TYPE_SHIPPING)
    label        = models.CharField(max_length=50, blank=True)  # "Home", "Office"
    first_name   = models.CharField(max_length=80)
    last_name    = models.CharField(max_length=80)
    company      = models.CharField(max_length=120, blank=True)
    street_1     = models.CharField(max_length=200)
    street_2     = models.CharField(max_length=200, blank=True)
    city         = models.CharField(max_length=80, db_index=True)
    state        = models.CharField(max_length=80)
    postal_code  = models.CharField(max_length=20)
    country      = models.CharField(max_length=80, db_index=True)
    phone        = models.CharField(max_length=20, blank=True)
    is_default   = models.BooleanField(default=False)
    created_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table  = 'addresses'
        ordering  = ['-is_default', '-created_at']
        indexes   = [models.Index(fields=['user', 'type', 'is_default'])]

    def __str__(self):
        return f'{self.street_1}, {self.city}, {self.country}'
