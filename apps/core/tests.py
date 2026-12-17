from decimal import Decimal
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from apps.orders.models import Order
from apps.products.models import Category, Product, Review, Wishlist


class CoreViewsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='alice', email='alice@example.com', password='Password123!')
        self.staff = User.objects.create_user(
            username='adminuser', email='admin@example.com', password='Password123!', is_staff=True
        )
        self.category = Category.objects.create(name='Electronics', slug='electronics')
        self.in_stock = Product.objects.create(
            title='Wireless Headphones',
            brand='SoundPro',
            price=Decimal('99.99'),
            category=self.category,
            stock=4,
            rating=Decimal('4.50'),
        )
        self.out_of_stock = Product.objects.create(
            title='Vintage Speaker',
            brand='SoundPro',
            price=Decimal('49.99'),
            category=self.category,
            stock=0,
            rating=Decimal('3.00'),
        )

    def test_search_suggestions_accessible_anonymously(self):
        resp = self.client.get(reverse('core:search_suggestions'), {'q': 'Headphones'})
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(len(data['suggestions']), 1)
        self.assertEqual(data['suggestions'][0]['title'], 'Wireless Headphones')

    def test_search_in_stock_label_and_filter_preservation(self):
        resp = self.client.get(
            reverse('core:search'),
            {'q': 'SoundPro', 'in_stock': '1', 'price_min': '10'},
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'In Stock Only')
        self.assertNotContains(resp, 'Include Out of Stock')
        self.assertContains(resp, 'Wireless Headphones')
        self.assertNotContains(resp, 'Vintage Speaker')
        self.assertContains(resp, 'price_min=10')
        # Global footer is rendered on non-home pages too
        self.assertContains(resp, 'Conditions of Use')

    def test_privacy_and_terms_pages_render_cookie_controls_and_current_practices(self):
        privacy = self.client.get(reverse('core:privacy'))
        self.assertEqual(privacy.status_code, 200)
        self.assertContains(privacy, 'id="cookie-consent"')
        self.assertContains(privacy, 'Analytics and advertising cookies or scripts are not currently active.')
        self.assertContains(privacy, 'Nigeria Data Protection Act 2023')
        self.assertContains(privacy, 'ShopVault is a portfolio demo, not a live store.')

        terms = self.client.get(reverse('core:conditions'))
        self.assertEqual(terms.status_code, 200)
        self.assertContains(terms, 'Demo Terms of Use')
        self.assertContains(terms, 'does not process payments')
        self.assertContains(terms, 'not a contract for a commercial store')

    def test_wishlist_remove_requires_post_and_blocks_external_referer(self):
        Wishlist.objects.create(user=self.user, product=self.in_stock)
        self.client.force_login(self.user)

        wl_resp = self.client.get(reverse('core:wishlist'))
        self.assertEqual(wl_resp.status_code, 200)
        self.assertContains(wl_resp, '<form method="POST" action="/wishlist/toggle/')

        get_resp = self.client.get(reverse('core:toggle_wishlist', args=[self.in_stock.pk]))
        self.assertEqual(get_resp.status_code, 405)

        post_resp = self.client.post(
            reverse('core:toggle_wishlist', args=[self.in_stock.pk]),
            HTTP_REFERER='https://evil.example.com/phish',
        )
        self.assertEqual(post_resp.status_code, 302)
        self.assertEqual(post_resp.url, self.in_stock.get_absolute_url())
        self.assertFalse(Wishlist.objects.filter(user=self.user, product=self.in_stock).exists())

    def test_product_review_stats_unfiltered_and_qty_capped_to_stock(self):
        other = User.objects.create_user(username='bob', email='bob@example.com', password='Password123!')
        Review.objects.create(product=self.in_stock, user=self.user, rating=5, title='Great')
        Review.objects.create(product=self.in_stock, user=other, rating=2, title='Okay')

        resp = self.client.get(reverse('core:product', args=[self.in_stock.pk]), {'min_rating': '4'})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.context['review_stats']['count'], 2)
        self.assertEqual(list(resp.context['qty_range']), [1, 2, 3, 4])

    def test_admin_dashboard_excludes_cancelled_orders_and_uses_json_script(self):
        Order.objects.create(
            user=self.user, full_name='Alice', email='alice@example.com',
            address='123 Main', city='Lagos', postal_code='10001',
            total_amount=Decimal('100.00'), status='delivered',
        )
        Order.objects.create(
            user=self.user, full_name='Alice', email='alice@example.com',
            address='123 Main', city='Lagos', postal_code='10001',
            total_amount=Decimal('250.00'), status='cancelled',
        )
        self.client.force_login(self.staff)
        resp = self.client.get(reverse('core:admin_dashboard'))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.context['total_revenue'], Decimal('100.00'))
        self.assertContains(resp, 'id="revenue-by-day-data"')
        self.assertContains(resp, 'id="status-counts-data"')
