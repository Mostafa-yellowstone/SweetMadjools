"""
Sweet Medjool – API Views & Serializers
========================================
Clean Architecture with Service Layer, Repository Pattern,
and full DRF implementation.
"""

from rest_framework import serializers, viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.core.cache import cache
from django.db import models, transaction
from django.utils import timezone
from decimal import Decimal
import logging

from apps.users.models import User
from apps.products.models import Category, Product, ProductImage, ProductVariant, Inventory, Coupon
from apps.orders.models import Order, OrderItem
from apps.reviews.models import Review

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────
# SERIALIZERS
# ─────────────────────────────────────────────

class CategorySerializer(serializers.Serializer):
    id          = serializers.UUIDField(read_only=True)
    name        = serializers.CharField(max_length=100)
    slug        = serializers.SlugField()
    description = serializers.CharField()
    image       = serializers.ImageField(required=False)
    is_active   = serializers.BooleanField(default=True)
    product_count = serializers.SerializerMethodField()

    def get_product_count(self, obj):
        return obj.products.filter(status='active').count()


class ProductImageSerializer(serializers.Serializer):
    id         = serializers.UUIDField(read_only=True)
    image      = serializers.ImageField()
    alt_text   = serializers.CharField(required=False)
    sort_order = serializers.IntegerField(default=0)
    is_primary = serializers.BooleanField(default=False)


class ProductVariantSerializer(serializers.Serializer):
    id            = serializers.UUIDField(read_only=True)
    name          = serializers.CharField()
    sku           = serializers.CharField()
    price         = serializers.DecimalField(max_digits=10, decimal_places=2)
    compare_price = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)


class ProductListSerializer(serializers.Serializer):
    """Lightweight serializer for list views."""
    id            = serializers.UUIDField(read_only=True)
    name          = serializers.CharField()
    slug          = serializers.SlugField()
    short_desc    = serializers.CharField()
    price         = serializers.DecimalField(max_digits=10, decimal_places=2)
    compare_price = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    discount_pct  = serializers.SerializerMethodField()
    avg_rating    = serializers.DecimalField(max_digits=3, decimal_places=2, read_only=True)
    review_count  = serializers.IntegerField(read_only=True)
    is_featured   = serializers.BooleanField()
    is_best_seller= serializers.BooleanField()
    primary_image = serializers.SerializerMethodField()
    category_name = serializers.SerializerMethodField()
    is_in_stock   = serializers.SerializerMethodField()

    def get_discount_pct(self, obj):
        if obj.compare_price and obj.compare_price > obj.price:
            return round((1 - obj.price / obj.compare_price) * 100)
        return 0

    def get_primary_image(self, obj):
        img = obj.images.filter(is_primary=True).first()
        if not img:
            img = obj.images.first()
        if img:
            request = self.context.get('request')
            image_url = img.image.url if hasattr(img.image, 'url') else str(img.image)
            return request.build_absolute_uri(image_url) if request else image_url
        return None

    def get_category_name(self, obj):
        return obj.category.name if obj.category else None

    def get_is_in_stock(self, obj):
        return hasattr(obj, 'inventory') and obj.inventory.is_in_stock


class ProductDetailSerializer(ProductListSerializer):
    """Full product detail serializer."""
    description = serializers.CharField()
    meta_title  = serializers.CharField()
    meta_desc   = serializers.CharField()
    weight      = serializers.DecimalField(max_digits=8, decimal_places=2)
    tags        = serializers.ListField()
    images      = ProductImageSerializer(many=True, read_only=True)
    variants    = ProductVariantSerializer(many=True, read_only=True)
    category    = CategorySerializer(read_only=True)


class OrderItemSerializer(serializers.Serializer):
    product_id   = serializers.UUIDField()
    variant_id   = serializers.UUIDField(required=False, allow_null=True)
    quantity     = serializers.IntegerField(min_value=1, max_value=100)


class OrderCreateSerializer(serializers.Serializer):
    """Validates and creates a new order."""
    email            = serializers.EmailField()
    phone            = serializers.CharField(required=False, allow_blank=True)
    items            = OrderItemSerializer(many=True, min_length=1)
    shipping_address = serializers.DictField()
    billing_address  = serializers.DictField(required=False)
    coupon_code      = serializers.CharField(required=False, allow_blank=True)
    shipping_method  = serializers.CharField(default='standard')
    notes            = serializers.CharField(required=False, allow_blank=True)

    def validate_items(self, items):
        if not items:
            raise serializers.ValidationError('At least one item is required.')
        return items


class OrderSerializer(serializers.Serializer):
    id              = serializers.UUIDField(read_only=True)
    order_number    = serializers.CharField(read_only=True)
    status          = serializers.CharField()
    subtotal        = serializers.DecimalField(max_digits=12, decimal_places=2)
    tax_amount      = serializers.DecimalField(max_digits=12, decimal_places=2)
    shipping_amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    discount_amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    total           = serializers.DecimalField(max_digits=12, decimal_places=2)
    created_at      = serializers.DateTimeField(read_only=True)
    tracking_number = serializers.CharField(required=False)
    estimated_delivery = serializers.DateField(required=False)


class ReviewCreateSerializer(serializers.Serializer):
    rating = serializers.IntegerField(min_value=1, max_value=5)
    title  = serializers.CharField(max_length=200)
    body   = serializers.CharField(min_length=10)


class ReviewSerializer(ReviewCreateSerializer):
    id          = serializers.UUIDField(read_only=True)
    user_name   = serializers.SerializerMethodField()
    is_verified = serializers.BooleanField(read_only=True)
    helpful_yes = serializers.IntegerField(read_only=True)
    created_at  = serializers.DateTimeField(read_only=True)

    def get_user_name(self, obj):
        if obj.user:
            return f'{obj.user.first_name} {obj.user.last_name[0]}.'
        return 'Anonymous'


class UserRegisterSerializer(serializers.Serializer):
    email      = serializers.EmailField()
    password   = serializers.CharField(min_length=8, write_only=True)
    first_name = serializers.CharField()
    last_name  = serializers.CharField()
    phone      = serializers.CharField(required=False, allow_blank=True)

    def validate_password(self, value):
        if not any(c.isupper() for c in value):
            raise serializers.ValidationError('Password must contain at least one uppercase letter.')
        if not any(c.isdigit() for c in value):
            raise serializers.ValidationError('Password must contain at least one digit.')
        return value


# ─────────────────────────────────────────────
# VIEWS (API ViewSets)
# ─────────────────────────────────────────────

class ProductViewSet(viewsets.ViewSet):
    """
    GET  /api/v1/products/           — List active products
    GET  /api/v1/products/{id_or_slug}/ — Product detail
    GET  /api/v1/products/featured/  — Featured products
    GET  /api/v1/products/best-sellers/ — Best sellers
    POST /api/v1/products/{id}/reviews/ — Create review
    """
    permission_classes = [permissions.AllowAny]

    def list(self, request):
        cache_key = f'products_list_{request.GET.urlencode()}'
        data = cache.get(cache_key)
        if not data:
            queryset = Product.objects.filter(status='active').prefetch_related('images', 'variants', 'inventory')
            
            category_slug = request.query_params.get('category')
            if category_slug:
                queryset = queryset.filter(category__slug=category_slug)
                
            is_featured = request.query_params.get('is_featured')
            if is_featured:
                queryset = queryset.filter(is_featured=is_featured.lower() == 'true')
                
            is_best_seller = request.query_params.get('is_best_seller')
            if is_best_seller:
                queryset = queryset.filter(is_best_seller=is_best_seller.lower() == 'true')
            
            search_query = request.query_params.get('search')
            if search_query:
                queryset = queryset.filter(
                    models.Q(name__icontains=search_query) | 
                    models.Q(description__icontains=search_query)
                )

            serializer = ProductListSerializer(queryset, many=True, context={'request': request})
            data = serializer.data
            cache.set(cache_key, data, timeout=300)
        return Response(data)

    def retrieve(self, request, pk=None):
        cache_key = f'product_detail_{pk}'
        data = cache.get(cache_key)
        if not data:
            try:
                import uuid
                try:
                    uuid_val = uuid.UUID(pk)
                    product = Product.objects.get(pk=uuid_val)
                except ValueError:
                    product = Product.objects.get(slug=pk)
            except Product.DoesNotExist:
                return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)
                
            serializer = ProductDetailSerializer(product, context={'request': request})
            data = serializer.data
            cache.set(cache_key, data, timeout=600)
        return Response(data)

    @action(detail=False, methods=['get'])
    def featured(self, request):
        queryset = Product.objects.filter(status='active', is_featured=True).prefetch_related('images', 'variants', 'inventory')
        serializer = ProductListSerializer(queryset, many=True, context={'request': request})
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def best_sellers(self, request):
        queryset = Product.objects.filter(status='active', is_best_seller=True).prefetch_related('images', 'variants', 'inventory')
        serializer = ProductListSerializer(queryset, many=True, context={'request': request})
        return Response(serializer.data)

    @action(detail=True, methods=['post'], permission_classes=[permissions.AllowAny])
    def reviews(self, request, pk=None):
        try:
            product = Product.objects.get(pk=pk)
        except Product.DoesNotExist:
            return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)
            
        serializer = ReviewCreateSerializer(data=request.data)
        if serializer.is_valid():
            user = request.user if request.user.is_authenticated else User.objects.filter(role='customer').first()
            if not user:
                return Response({'error': 'No customer user found to attribute the review to.'}, status=status.HTTP_400_BAD_REQUEST)
                
            Review.objects.create(
                product=product,
                user=user,
                rating=serializer.validated_data['rating'],
                title=serializer.validated_data['title'],
                body=serializer.validated_data['body'],
                status='approved',
                is_verified=True
            )
            
            # Recalculate average rating
            reviews = product.reviews.filter(status='approved')
            count = reviews.count()
            if count > 0:
                avg = reviews.aggregate(avg=models.Avg('rating'))['avg']
                product.avg_rating = round(avg, 2)
                product.review_count = count
                product.save(update_fields=['avg_rating', 'review_count'])

            # Invalidate cache
            cache.delete(f'product_detail_{pk}')
            cache.delete(f'product_detail_{product.slug}')

            return Response({'message': 'Review created successfully', 'status': 'ok'}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class OrderViewSet(viewsets.ViewSet):
    """
    POST /api/v1/orders/          — Create order
    POST /api/v1/orders/validate_coupon/ — Validate coupon
    """
    permission_classes = [permissions.AllowAny]

    def create(self, request):
        serializer = OrderCreateSerializer(data=request.data)
        if serializer.is_valid():
            try:
                user = request.user if request.user.is_authenticated else None
                
                with transaction.atomic():
                    items_data = serializer.validated_data['items']
                    subtotal = Decimal('0.00')
                    validated_items = []
                    
                    for item_data in items_data:
                        try:
                            product = Product.objects.select_for_update().get(pk=item_data['product_id'], status='active')
                        except Product.DoesNotExist:
                            return Response({'error': f"Product {item_data['product_id']} not found or inactive"}, status=status.HTTP_404_NOT_FOUND)
                            
                        inventory = product.inventory
                        if inventory.track_inventory:
                            available = inventory.quantity_on_hand - inventory.quantity_reserved
                            if available < item_data['quantity']:
                                return Response({'error': f"Insufficient stock for {product.name}"}, status=status.HTTP_400_BAD_REQUEST)
                                
                        price = product.price
                        item_total = price * item_data['quantity']
                        subtotal += item_total
                        
                        validated_items.append({
                            'product': product,
                            'quantity': item_data['quantity'],
                            'price': price,
                            'total': item_total,
                        })
                        
                    # Apply coupon
                    discount = Decimal('0.00')
                    coupon_code = serializer.validated_data.get('coupon_code', '')
                    coupon = None
                    if coupon_code:
                        try:
                            coupon = Coupon.objects.get(code=coupon_code.upper(), is_active=True)
                            if subtotal >= coupon.min_order_value:
                                if coupon.type == 'percentage':
                                    discount = (subtotal * coupon.value / 100).quantize(Decimal('0.01'))
                                elif coupon.type == 'fixed':
                                    discount = min(coupon.value, subtotal)
                        except Coupon.DoesNotExist:
                            return Response({'error': 'Invalid coupon code'}, status=status.HTTP_400_BAD_REQUEST)
                            
                    shipping = Decimal('0.00')  # Free shipping standard
                    tax = ((subtotal - discount) * Decimal('0.08')).quantize(Decimal('0.01'))
                    total = subtotal - discount + tax + shipping
                    
                    order = Order.objects.create(
                        user=user,
                        email=serializer.validated_data['email'],
                        phone=serializer.validated_data.get('phone', ''),
                        subtotal=subtotal,
                        tax_amount=tax,
                        shipping_amount=shipping,
                        discount_amount=discount,
                        total=total,
                        shipping_address=serializer.validated_data['shipping_address'],
                        billing_address=serializer.validated_data.get('billing_address', serializer.validated_data['shipping_address']),
                        coupon=coupon,
                        coupon_code=coupon_code,
                        shipping_method=serializer.validated_data.get('shipping_method', 'standard'),
                        notes=serializer.validated_data.get('notes', ''),
                        status=Order.STATUS_CONFIRMED
                    )
                    
                    for item in validated_items:
                        OrderItem.objects.create(
                            order=order,
                            product=item['product'],
                            product_name=item['product'].name,
                            product_sku=item['product'].sku,
                            quantity=item['quantity'],
                            unit_price=item['price'],
                            total_price=item['total'],
                        )
                        # Deduct inventory
                        Inventory.objects.filter(product=item['product']).update(
                            quantity_on_hand=models.F('quantity_on_hand') - item['quantity']
                        )
                        
                return Response(
                    {
                        'status': 'success',
                        'message': 'Order created successfully',
                        'order_number': order.order_number,
                        'total': float(order.total)
                    },
                    status=status.HTTP_201_CREATED
                )
            except Exception as e:
                logger.error(f'Order creation failed: {e}', exc_info=True)
                return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
                
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny])
    def validate_coupon(self, request):
        code = request.data.get('code', '').strip().upper()
        subtotal = Decimal(str(request.data.get('subtotal', '0.00')))
        if not code:
            return Response({'error': 'Coupon code is required'}, status=status.HTTP_400_BAD_REQUEST)
            
        try:
            coupon = Coupon.objects.get(code=code, is_active=True)
            now = timezone.now()
            if coupon.valid_from > now or coupon.valid_until < now:
                return Response({'valid': False, 'error': 'Coupon is expired or not active yet'})
            if subtotal < coupon.min_order_value:
                return Response({'valid': False, 'error': f'Minimum order value of ${coupon.min_order_value} required'})
                
            discount = Decimal('0.00')
            if coupon.type == 'percentage':
                discount = (subtotal * coupon.value / 100).quantize(Decimal('0.01'))
            elif coupon.type == 'fixed':
                discount = min(coupon.value, subtotal)
                
            return Response({
                'valid': True,
                'code': coupon.code,
                'type': coupon.type,
                'value': float(coupon.value),
                'discount': float(discount)
            })
        except Coupon.DoesNotExist:
            return Response({'valid': False, 'error': 'Invalid coupon code'})


class UserViewSet(viewsets.ViewSet):
    """User authentication and profile management."""

    @action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny])
    def register(self, request):
        serializer = UserRegisterSerializer(data=request.data)
        if serializer.is_valid():
            User.objects.create_user(
                email=serializer.validated_data['email'],
                password=serializer.validated_data['password'],
                first_name=serializer.validated_data['first_name'],
                last_name=serializer.validated_data['last_name'],
                phone=serializer.validated_data.get('phone', '')
            )
            return Response(
                {'message': 'Registration successful. You can now log in.'},
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def me(self, request):
        return Response({
            'id': str(request.user.id),
            'email': request.user.email,
            'name': request.user.full_name,
            'role': request.user.role,
            'loyalty_points': request.user.loyalty_points,
        })
