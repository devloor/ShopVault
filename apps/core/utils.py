from django.shortcuts import redirect
from django.utils.http import url_has_allowed_host_and_scheme


def safe_referer_redirect(request, fallback='/'):
    """Redirect to HTTP_REFERER only if it targets the current host; otherwise use fallback."""
    referer = request.META.get('HTTP_REFERER', '')
    if referer and url_has_allowed_host_and_scheme(
        referer,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return redirect(referer)
    return redirect(fallback)
