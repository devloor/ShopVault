from urllib.parse import urlsplit

from django.contrib.auth.models import User
from django.core import mail
from django.core.cache import cache
from django.test import TestCase, override_settings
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

    @override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
    def test_password_reset_flow_sends_email_and_updates_password(self):
        response = self.client.post(reverse('accounts:password_reset'), {
            'email': self.user.email,
        })

        self.assertRedirects(response, reverse('accounts:password_reset_done'))
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('Reset your ShopVault password', mail.outbox[0].subject)

        reset_url = next(
            line for line in mail.outbox[0].body.splitlines()
            if '/accounts/password/reset/' in line
        )
        reset_path = urlsplit(reset_url).path
        response = self.client.get(reset_path, follow=True)
        self.assertContains(response, 'Set a new password')

        password_path = urlsplit(response.redirect_chain[-1][0]).path
        response = self.client.post(password_path, {
            'new_password1': 'NewStrongPass456!',
            'new_password2': 'NewStrongPass456!',
        }, follow=True)

        self.assertRedirects(response, reverse('accounts:password_reset_complete'))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('NewStrongPass456!'))
