from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import F
from decimal import Decimal
from apps.cart.views import _get_cart
from apps.products.models import Product
from apps.accounts.models import Address
from apps.accounts.utils import is_email_verified
from .models import Order, OrderItem, OrderStatusUpdate
from .forms import CheckoutForm


@login_required
def checkout(request):
    if not is_email_verified(request.user):
        messages.warning(
            request,
            'Please verify your email address before checkout. Use the verification banner to send a confirmation link.',
        )
        return redirect('accounts:dashboard')

    cart = _get_cart(request)
    items = cart.items.select_related('product').all()

    if not items:
        messages.warning(request, 'Your cart is empty.')
        return redirect('cart:cart')

    saved_addresses = Address.objects.filter(user=request.user)

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            # Atomic stock check + deduction inside transaction (works on SQLite & Postgres)
            try:
                with transaction.atomic():
                    # Lock product rows to prevent concurrent overselling
                    product_ids = [item.product_id for item in items]
                    locked_products = {
                        p.pk: p for p in Product.objects.select_for_update().filter(pk__in=product_ids)
                    }

                    # Validate stock with locked rows
                    stock_errors = []
                    for item in items:
                        product = locked_products[item.product_id]
                        if product.stock <= 0:
                            stock_errors.append(f'"{product.title}" is now out of stock.')
                        elif item.quantity > product.stock:
                            stock_errors.append(
                                f'Only {product.stock} of "{product.title}" available '
                                f'(you requested {item.quantity}).'
                            )

                    if stock_errors:
                        for err in stock_errors:
                            messages.error(request, err)
                        return render(request, 'orders/checkout.html', {
                            'form': form,
                            'cart': cart,
                            'items': items,
                            'saved_addresses': saved_addresses,
                        })

                    # Recalculate total from actual locked prices
                    calculated_total = Decimal('0.00')
                    order_items_data = []

                    for item in items:
                        product = locked_products[item.product_id]
                        line_total = product.price * item.quantity
                        calculated_total += line_total
                        order_items_data.append({
                            'product': product,
                            'product_title': product.title,
                            'price': product.price,
                            'quantity': item.quantity,
                        })

                    order = Order.objects.create(
                        user=request.user,
                        full_name=form.cleaned_data['full_name'],
                        email=form.cleaned_data['email'],
                        address=form.cleaned_data['address'],
                        city=form.cleaned_data['city'],
                        postal_code=form.cleaned_data['postal_code'],
                        total_amount=calculated_total,
                    )

                    OrderStatusUpdate.objects.create(
                        order=order,
                        status='pending',
                        note='Order placed',
                    )

                    for data in order_items_data:
                        updated = Product.objects.filter(
                            pk=data['product'].pk,
                            stock__gte=data['quantity'],
                        ).update(stock=F('stock') - data['quantity'])
                        if updated != 1:
                            raise ValueError(f'Insufficient stock for "{data["product_title"]}".')
                        OrderItem.objects.create(order=order, **data)

                    # Clear the cart
                    cart.items.all().delete()
            except ValueError as exc:
                messages.error(request, str(exc))
                return render(request, 'orders/checkout.html', {
                    'form': form,
                    'cart': cart,
                    'items': items,
                    'saved_addresses': saved_addresses,
                })
            messages.success(request, 'Your order has been placed successfully!')
            return redirect('orders:confirmation', order_id=order.pk)
    else:
        default_addr = saved_addresses.first()
        initial = {
            'email': request.user.email,
            'full_name': (
                default_addr.full_name
                if default_addr
                else f"{request.user.first_name} {request.user.last_name}".strip()
            ),
        }
        if default_addr:
            initial.update({
                'address': default_addr.street_address,
                'city': default_addr.city,
                'postal_code': default_addr.postal_code,
            })
        form = CheckoutForm(initial=initial)

    return render(request, 'orders/checkout.html', {
        'form': form,
        'cart': cart,
        'items': items,
        'saved_addresses': saved_addresses,
    })


@login_required
def order_confirmation(request, order_id):
    """Only the order owner can view their confirmation — prevents IDOR."""
    order = get_object_or_404(Order, pk=order_id, user=request.user)
    return render(request, 'orders/confirmation.html', {'order': order})
