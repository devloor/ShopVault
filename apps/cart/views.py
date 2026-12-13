from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from apps.products.models import Product
from apps.core.utils import safe_referer_redirect
from .models import Cart, CartItem


def merge_session_cart(session_key, user):
    """Merge an anonymous session cart into the authenticated user's cart."""
    if not session_key or not user or not user.is_authenticated:
        return None
    cart, _ = Cart.objects.get_or_create(user=user)
    session_carts = Cart.objects.filter(session_key=session_key, user__isnull=True)
    for session_cart in session_carts:
        for item in session_cart.items.select_related('product').all():
            max_allowed = min(30, item.product.stock) if item.product.stock > 0 else 0
            if max_allowed <= 0:
                continue
            existing, created_item = CartItem.objects.get_or_create(
                cart=cart,
                product=item.product,
                defaults={'quantity': min(item.quantity, max_allowed)},
            )
            if not created_item:
                existing.quantity = min(existing.quantity + item.quantity, max_allowed)
                existing.save()
        session_cart.delete()
    return cart


def _get_cart(request):
    """Get or create cart for current user/session."""
    if request.user.is_authenticated:
        session_key = request.session.session_key
        cart = merge_session_cart(session_key, request.user)
        if cart is None:
            cart, _ = Cart.objects.get_or_create(user=request.user)
    else:
        if not request.session.session_key:
            request.session.create()
        session_key = request.session.session_key
        cart = Cart.objects.filter(session_key=session_key, user__isnull=True).first()
        if cart is None:
            cart = Cart.objects.create(session_key=session_key)
    return cart


def cart_view(request):
    cart = _get_cart(request)
    items = cart.items.select_related('product').all()
    return render(request, 'cart/cart.html', {
        'cart': cart,
        'items': items,
        'qty_range': range(1, 31),
    })


@require_POST
def add_to_cart(request, product_id):
    cart = _get_cart(request)
    product = get_object_or_404(Product, pk=product_id)
    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'

    # Reject out-of-stock products
    if product.stock <= 0:
        msg = f'"{product.title}" is currently out of stock.'
        if is_ajax:
            return JsonResponse({'success': False, 'message': msg})
        messages.error(request, msg)
        return safe_referer_redirect(request, fallback='/')

    # Validate quantity
    try:
        qty = int(request.POST.get('quantity', 1))
        qty = max(1, min(30, qty))
    except (ValueError, TypeError):
        qty = 1

    max_allowed = min(30, product.stock)
    qty = min(qty, max_allowed)

    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={'quantity': qty},
    )

    if not created:
        cart_item.quantity = min(cart_item.quantity + qty, max_allowed)
        cart_item.save()

    msg = f'Added "{product.title}" to your cart (Qty: {cart_item.quantity}).'

    if is_ajax:
        return JsonResponse({
            'success': True,
            'message': msg,
            'cart_count': cart.total_items,
        })

    messages.success(request, msg)
    return safe_referer_redirect(request, fallback='/')


@require_POST
def update_cart(request, item_id):
    cart = _get_cart(request)
    cart_item = get_object_or_404(CartItem, pk=item_id, cart=cart)

    if cart_item.product.stock <= 0:
        product_title = cart_item.product.title
        cart_item.delete()
        messages.warning(request, f'Removed "{product_title}" because it is out of stock.')
        return redirect('cart:cart')

    try:
        qty = int(request.POST.get('quantity', 1))
        qty = max(1, min(30, qty))
    except (ValueError, TypeError):
        qty = 1

    if qty > cart_item.product.stock:
        qty = cart_item.product.stock
        messages.warning(request, f'Only {cart_item.product.stock} available.')

    cart_item.quantity = qty
    cart_item.save()
    return redirect('cart:cart')


@require_POST
def remove_from_cart(request, item_id):
    cart = _get_cart(request)
    cart_item = get_object_or_404(CartItem, pk=item_id, cart=cart)
    product_title = cart_item.product.title
    cart_item.delete()
    messages.info(request, f'Removed "{product_title}" from your cart.')
    return redirect('cart:cart')
