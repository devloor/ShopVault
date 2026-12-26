from decimal import Decimal
from allauth.account.models import EmailAddress
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from apps.accounts.models import Address
from apps.cart.models import Cart, CartItem
from apps.orders.models import Order, OrderStatusUpdate
from apps.products.models import Product


class OrderTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='buyer', email='buyer@example.com', password='Password123!')
        self.other = User.objects.create_user(username='other', email='other@example.com', password='Password123!')
        EmailAddress.objects.create(
            user=self.user,
            email=self.user.email,
            verified=True,
            primary=True,
        )
        self.address = Address.objects.create(
            user=self.user,
            label='Home',
            full_name='Buyer Name',
            street_address='10 Market Street',
            city='Abuja',
            postal_code='900001',
            country='Nigeria',
            is_default=True,
        )
        self.product = Product.objects.create(title='Desk Lamp', price=Decimal('40.00'), stock=2)
        self.cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=self.cart, product=self.product, quantity=2)

    def test_checkout_prefills_default_address_and_creates_status_update(self):
        self.client.force_login(self.user)
        get_resp = self.client.get(reverse('orders:checkout'))
        self.assertEqual(get_resp.status_code, 200)
        self.assertEqual(get_resp.context['form'].initial['city'], 'Abuja')
        self.assertContains(get_resp, 'Abuja')

        post_resp = self.client.post(reverse('orders:checkout'), {
            'full_name': 'Buyer Name',
            'email': 'buyer@example.com',
            'address': '10 Market Street',
            'city': 'Abuja',
            'postal_code': '900001',
        })
        self.assertEqual(post_resp.status_code, 302)
        order = Order.objects.get(user=self.user)
        self.assertEqual(order.total_amount, Decimal('80.00'))
        self.assertTrue(OrderStatusUpdate.objects.filter(order=order, status='pending').exists())
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 0)

    def test_checkout_prevents_overselling_when_stock_drops(self):
        self.product.stock = 1
        self.product.save()
        self.client.force_login(self.user)
        resp = self.client.post(reverse('orders:checkout'), {
            'full_name': 'Buyer Name',
            'email': 'buyer@example.com',
            'address': '10 Market Street',
            'city': 'Abuja',
            'postal_code': '900001',
        })
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(Order.objects.exists())
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 1)

    def test_checkout_blocks_user_without_email_verification_record(self):
        EmailAddress.objects.filter(user=self.user).delete()
        self.client.force_login(self.user)

        response = self.client.get(reverse('orders:checkout'), follow=True)

        self.assertEqual(response.redirect_chain[0][0], reverse('accounts:dashboard'))
        self.assertContains(response, 'Verify your email address')
        self.assertFalse(Order.objects.exists())

    def test_order_confirmation_blocks_idor(self):
        order = Order.objects.create(
            user=self.user, full_name='Buyer Name', email='buyer@example.com',
            address='10 Market Street', city='Abuja', postal_code='900001',
            total_amount=Decimal('40.00'),
        )
        self.client.force_login(self.other)
        resp = self.client.get(reverse('orders:confirmation', args=[order.pk]))
        self.assertEqual(resp.status_code, 404)
