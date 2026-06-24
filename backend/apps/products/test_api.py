from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient
from apps.products.models import Product, Category


class ProductAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.category = Category.objects.create(name='Test Category', slug='test')
        self.product = Product.objects.create(
            name='Test Product',
            sku='TEST-SKU',
            slug='test-product',
            price=9.99,
            weight=100,
            category=self.category,
            status='active'
        )

    def test_get_products(self):
        url = '/api/v1/products/'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['name'], 'Test Product')
