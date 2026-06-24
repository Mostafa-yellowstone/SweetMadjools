from django.core.management.base import BaseCommand
from django.utils import timezone
from decimal import Decimal
from datetime import timedelta
from apps.users.models import User
from apps.products.models import Category, Product, ProductImage, Inventory, Coupon
from apps.reviews.models import Review


class Command(BaseCommand):
    help = 'Seeds the database with premium Sweet Medjools products, categories, coupons, and an admin user.'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding database...')

        # 1. Create Admin User
        admin_email = 'admin@sweetmedjools.com'
        admin_user = User.objects.filter(email=admin_email).first()
        if not admin_user:
            admin_user = User.objects.create_superuser(
                email=admin_email,
                password='AdminPassword123',
                first_name='Sweet',
                last_name='Admin',
                role=User.ROLE_ADMIN
            )
            self.stdout.write(self.style.SUCCESS(f'Created superuser: {admin_email} (Password: AdminPassword123)'))
        else:
            self.stdout.write('Superuser already exists.')

        # Create a mock customer user for reviews
        customer_email = 'customer@sweetmedjools.com'
        customer_user = User.objects.filter(email=customer_email).first()
        if not customer_user:
            customer_user = User.objects.create_user(
                email=customer_email,
                password='CustomerPassword123',
                first_name='Sarah',
                last_name='Al-Mansouri',
                role=User.ROLE_CUSTOMER
            )
            self.stdout.write('Created customer user for mock reviews.')

        # 2. Create Categories
        categories_data = [
            {'name': 'Classic Collection', 'slug': 'classic', 'desc': 'Pure, natural perfection'},
            {'name': 'Gift Sets', 'slug': 'gift', 'desc': 'The perfect luxury gift'},
            {'name': 'Stuffed Collection', 'slug': 'stuffed', 'desc': 'Artisan filled creations'}
        ]

        categories = {}
        for cat_data in categories_data:
            cat, created = Category.objects.get_or_create(
                slug=cat_data['slug'],
                defaults={
                    'name': cat_data['name'],
                    'description': cat_data['desc'],
                    'is_active': True
                }
            )
            categories[cat_data['slug']] = cat
            if created:
                self.stdout.write(f"Created category: {cat.name}")

        # 3. Create Products
        products_data = [
            {
                'name': 'Royal Medjool Dates',
                'sku': 'PRD-ROYAL-MEDJOOL',
                'slug': 'royal-medjool-dates',
                'price': Decimal('29.99'),
                'compare_price': Decimal('39.99'),
                'short_desc': 'Our flagship selection of hand-picked jumbo Medjool dates.',
                'desc': 'Our flagship selection of hand-picked jumbo Medjool dates. Grown in the fertile valleys of the Middle East, each date is selected at peak ripeness for maximum sweetness and that perfectly soft, caramel-like texture.',
                'weight': Decimal('1000.00'),
                'category': categories['classic'],
                'is_featured': True,
                'is_best_seller': True,
                'image_path': 'products/product-1.png',
                'review_count': 284,
                'avg_rating': Decimal('5.00')
            },
            {
                'name': 'Luxury Gift Box',
                'sku': 'PRD-LUXURY-GIFT-BOX',
                'slug': 'luxury-gift-box',
                'price': Decimal('59.99'),
                'compare_price': None,
                'short_desc': 'The ultimate luxury gift for those who deserve the finest.',
                'desc': 'The ultimate luxury gift for those who deserve the finest. Our signature gift box contains a curated selection of our premium Medjool dates, presented in a bespoke matte black box with gold foil accents.',
                'weight': Decimal('1500.00'),
                'category': categories['gift'],
                'is_featured': True,
                'is_best_seller': False,
                'image_path': 'products/product-2.png',
                'review_count': 156,
                'avg_rating': Decimal('5.00')
            },
            {
                'name': 'Pistachio Stuffed Dates',
                'sku': 'PRD-PISTACHIO-STUFFED',
                'slug': 'pistachio-stuffed-dates',
                'price': Decimal('34.99'),
                'compare_price': Decimal('44.99'),
                'short_desc': 'Artisan-crafted premium Medjool dates filled with roasted Sicilian pistachios.',
                'desc': 'Artisan-crafted premium Medjool dates filled with roasted Sicilian pistachios. Each date is hand-stuffed with care, creating a perfect balance of the natural caramel sweetness and the rich, nutty pistachio.',
                'weight': Decimal('750.00'),
                'category': categories['stuffed'],
                'is_featured': True,
                'is_best_seller': True,
                'image_path': 'products/product-3.png',
                'review_count': 312,
                'avg_rating': Decimal('5.00')
            },
            {
                'name': 'Signature Medjool 2kg',
                'sku': 'PRD-SIGNATURE-MEDJOOL-2KG',
                'slug': 'signature-medjool-2kg',
                'price': Decimal('49.99'),
                'compare_price': None,
                'short_desc': 'Our premium bulk selection — perfect for families or gifting.',
                'desc': 'Our premium bulk selection — perfect for families or gifting. Two full kilograms of our finest hand-selected Medjool dates, vacuum-sealed to preserve peak freshness and delivered in our premium packaging.',
                'weight': Decimal('2000.00'),
                'category': categories['classic'],
                'is_featured': False,
                'is_best_seller': True,
                'image_path': 'products/hero-dates.png',
                'review_count': 198,
                'avg_rating': Decimal('5.00')
            }
        ]

        for p_data in products_data:
            img_path = p_data.pop('image_path')
            prod, created = Product.objects.get_or_create(
                sku=p_data['sku'],
                defaults={
                    'name': p_data['name'],
                    'slug': p_data['slug'],
                    'price': p_data['price'],
                    'compare_price': p_data['compare_price'],
                    'short_desc': p_data['short_desc'],
                    'description': p_data['desc'],
                    'weight': p_data['weight'],
                    'category': p_data['category'],
                    'is_featured': p_data['is_featured'],
                    'is_best_seller': p_data['is_best_seller'],
                    'status': Product.STATUS_ACTIVE,
                    'review_count': p_data['review_count'],
                    'avg_rating': p_data['avg_rating']
                }
            )

            # Create or update inventory
            Inventory.objects.get_or_create(
                product=prod,
                defaults={
                    'quantity_on_hand': 500,
                    'track_inventory': True
                }
            )

            # Create or update product image
            ProductImage.objects.get_or_create(
                product=prod,
                image=img_path,
                defaults={
                    'is_primary': True,
                    'alt_text': prod.name
                }
            )

            # Seed a default review for products
            Review.objects.get_or_create(
                product=prod,
                user=customer_user,
                defaults={
                    'rating': 5,
                    'title': 'Absolutely outstanding quality!',
                    'body': f'The quality of these {prod.name} dates is simply unmatched. The texture is soft and caramel-like. Will order again!',
                    'status': Review.STATUS_APPROVED,
                    'is_verified': True
                }
            )

            if created:
                self.stdout.write(f"Created product: {prod.name}")

        # 4. Create Coupons
        coupons_data = [
            {
                'code': 'SWEET10',
                'type': Coupon.TYPE_PERCENTAGE,
                'value': Decimal('10.00'),
                'min_order_value': Decimal('0.00')
            },
            {
                'code': 'LUXURY20',
                'type': Coupon.TYPE_PERCENTAGE,
                'value': Decimal('20.00'),
                'min_order_value': Decimal('50.00')
            }
        ]

        now = timezone.now()
        future = now + timedelta(days=365)

        for c_data in coupons_data:
            coupon, created = Coupon.objects.get_or_create(
                code=c_data['code'],
                defaults={
                    'type': c_data['type'],
                    'value': c_data['value'],
                    'min_order_value': c_data['min_order_value'],
                    'is_active': True,
                    'valid_from': now,
                    'valid_until': future,
                    'created_by': admin_user
                }
            )
            if created:
                self.stdout.write(f"Created coupon: {coupon.code}")

        self.stdout.write(self.style.SUCCESS('Successfully seeded database!'))
