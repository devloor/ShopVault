from allauth.account.models import EmailAddress


def is_email_verified(user):
    if not user.is_authenticated or not user.email:
        return False
    return EmailAddress.objects.filter(
        user=user,
        email__iexact=user.email,
        verified=True,
    ).exists()
