from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse
from apps.accounts.forms import SafeRegistrationForm, UserProfileForm


class AccountSecurityTests(TestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user(username='member1', email='member1@example.com', password='Password123!')
        self.other = User.objects.create_user(username='member2', email='member2@example.com', password='Password123!')

    def test_login_rate_limiting_cannot_be_bypassed_by_clearing_cookies(self):
        url = reverse('accounts:login')
        for _ in range(5):
            self.client.cookies.clear()
            self.client.post(url, {'username': 'member1', 'password': 'WrongPassword!'})

        self.client.cookies.clear()
        locked_resp = self.client.post(url, {'username': 'member1', 'password': 'Password123!'})
        self.assertEqual(locked_resp.status_code, 429)
        self.assertFalse(locked_resp.wsgi_request.user.is_authenticated)

    def test_profile_rejects_duplicate_email(self):
        form = UserProfileForm(
            data={'first_name': 'Mem', 'last_name': 'One', 'email': 'MEMBER2@example.com'},
            user=self.user,
        )
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)

    def test_registration_allows_normal_substrings_without_false_positives(self):
        form = SafeRegistrationForm(data={
            'username': 'union_dev',
            'email': 'union_dev@example.com',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })
        self.assertTrue(form.is_valid(), form.errors)
