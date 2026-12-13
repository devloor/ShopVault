from decimal import Decimal
from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse
from apps.cart.models import Cart, CartItem
from apps.products.models import Product


class CartTests(TestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user(username='cartuser', email='cart@example.com', password='Password123!')
        self.product = Product.objects.create(title='USB Hub', price=Decimal('25.00'), stock=3)

    def test_add_to_cart_increments_and_caps_at_stock(self):
        url = reverse('cart:add', args=[self.product.pk])
        self.client.post(url, {'quantity': '2'})
        self.client.post(url, {'quantity': '2'})
        item = CartItem.objects.get(product=self.product)
        self.assertEqual(item.quantity, 3)

    def test_add_to_cart_blocks_external_referer(self):
        url = reverse('cart:add', args=[self.product.pk])
        resp = self.client.post(url, {'quantity': '1'}, HTTP_REFERER='https://evil.example.com/x')
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp.url, '/')

    def test_update_cart_removes_zero_stock_item_and_displays_stock_status(self):
        self.client.post(reverse('cart:add', args=[self.product.pk]), {'quantity': '1'})
        item = CartItem.objects.get(product=self.product)
        self.product.stock = 0
        self.product.save()

        cart_resp = self.client.get(reverse('cart:cart'))
        self.assertContains(cart_resp, 'Out of Stock')

        upd_resp = self.client.post(reverse('cart:update', args=[item.pk]), {'quantity': '2'})
        self.assertEqual(upd_resp.status_code, 302)
        self.assertFalse(CartItem.objects.filter(pk=item.pk).exists())

    def test_guest_cart_preserved_after_login(self):
        self.client.post(reverse('cart:add', args=[self.product.pk]), {'quantity': '2'})
        login_resp = self.client.post(
            reverse('accounts:login'),
            {'username': 'cartuser', 'password': 'Password123!'},
        )
        self.assertEqual(login_resp.status_code, 302)
        user_cart = Cart.objects.get(user=self.user)
        self.assertEqual(user_cart.total_items, 2)
