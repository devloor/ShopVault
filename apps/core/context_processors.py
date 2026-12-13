from apps.products.models import Category


def global_categories(request):
    categories = Category.objects.order_by('name').all()
    deliver_to = 'Nigeria'
    if getattr(request, 'user', None) and request.user.is_authenticated:
        default_addr = request.user.addresses.order_by('-is_default', '-updated_at').first()
        if default_addr:
            deliver_to = default_addr.city or default_addr.country
    return {
        'global_categories': categories,
        'deliver_to': deliver_to,
    }
