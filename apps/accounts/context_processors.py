from django.conf import settings
from .utils import is_email_verified


def social_auth(request):
    providers = getattr(settings, 'SOCIALACCOUNT_PROVIDERS', {})
    google = bool(providers.get('google', {}).get('APP', {}).get('client_id'))
    github = bool(providers.get('github', {}).get('APP', {}).get('client_id'))
    return {
        'google_oauth_enabled': google,
        'github_oauth_enabled': github,
        'social_oauth_enabled': google or github,
    }


def email_verification(request):
    return {
        'user_email_verified': is_email_verified(request.user),
    }