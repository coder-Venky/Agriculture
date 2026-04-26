from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count
from products.models import Cart, Wishlist, Product
from orders.models import Order


@login_required
def dashboard(request):
    user = request.user
    cart_count = Cart.objects.filter(user=user).count()
    wishlist_count = Wishlist.objects.filter(user=user).count()
    orders = Order.objects.filter(user=user).order_by('-ordered_at')[:5]
    total_orders = Order.objects.filter(user=user).count()

    ordered_categories = Order.objects.filter(user=user).values('items__product__category').distinct()
    recommended = Product.objects.filter(
        category__in=ordered_categories, status='available'
    )[:8]
    if not recommended.exists():
        recommended = Product.objects.filter(is_featured=True, status='available')[:8]

    context = {
        'cart_count': cart_count,
        'wishlist_count': wishlist_count,
        'recent_orders': orders,
        'total_orders': total_orders,
        'recommended': recommended,
    }
    return render(request, 'customer/dashboard.html', context)


@login_required
def cart_view(request):
    cart_items = Cart.objects.filter(user=request.user).select_related('product', 'product__farmer', 'product__category')
    subtotal = sum(item.get_total_price() for item in cart_items)
    delivery_charge = 0 if subtotal >= 500 else 40
    total = subtotal + delivery_charge
    return render(request, 'customer/cart.html', {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'delivery_charge': delivery_charge,
        'total': total,
    })


@login_required
def wishlist_view(request):
    wishlist_items = Wishlist.objects.filter(user=request.user).select_related('product', 'product__farmer', 'product__category')
    return render(request, 'customer/wishlist.html', {'wishlist_items': wishlist_items})


@login_required
def orders_view(request):
    orders = Order.objects.filter(user=request.user).prefetch_related('items').order_by('-ordered_at')
    status_filter = request.GET.get('status', '')
    if status_filter:
        orders = orders.filter(status=status_filter)
    return render(request, 'customer/orders.html', {
        'orders': orders,
        'status_filter': status_filter,
        'order_status_choices': Order.STATUS_CHOICES,
    })
