from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.http import JsonResponse
from django.conf import settings
from .models import Order, OrderItem, OrderTracking
from products.models import Cart, Coupon
from accounts.models import Address
import razorpay
import json


@login_required
def checkout(request):
    cart_items = Cart.objects.filter(user=request.user).select_related('product')
    if not cart_items.exists():
        messages.warning(request, 'Your cart is empty!')
        return redirect('customer:cart')

    addresses = Address.objects.filter(user=request.user)
    default_address = addresses.filter(is_default=True).first() or addresses.first()

    subtotal = sum(item.get_total_price() for item in cart_items)
    delivery_charge = 0 if subtotal >= 500 else 40
    total = subtotal + delivery_charge

    # Apply coupon
    coupon_code = request.session.get('coupon_code', '')
    coupon = None
    discount = 0
    if coupon_code:
        try:
            coupon = Coupon.objects.get(code=coupon_code)
            if coupon.is_valid() and subtotal >= coupon.minimum_order:
                if coupon.discount_percent:
                    discount = (subtotal * coupon.discount_percent) / 100
                else:
                    discount = coupon.discount_amount
                total = total - discount
        except Coupon.DoesNotExist:
            del request.session['coupon_code']

    context = {
        'cart_items': cart_items,
        'addresses': addresses,
        'default_address': default_address,
        'subtotal': subtotal,
        'delivery_charge': delivery_charge,
        'discount': discount,
        'total': total,
        'coupon': coupon,
        'razorpay_key': settings.RAZORPAY_KEY_ID,
    }
    return render(request, 'orders/checkout.html', context)


@login_required
def apply_coupon(request):
    code = request.POST.get('coupon_code', '').upper()
    try:
        coupon = Coupon.objects.get(code=code)
        if coupon.is_valid():
            request.session['coupon_code'] = code
            return JsonResponse({'success': True, 'message': f'Coupon "{code}" applied successfully!'})
        else:
            return JsonResponse({'success': False, 'message': 'Coupon is expired or invalid.'})
    except Coupon.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Invalid coupon code.'})


@login_required
@transaction.atomic
def place_order(request):
    if request.method != 'POST':
        return redirect('orders:checkout')

    cart_items = Cart.objects.filter(user=request.user).select_related('product')
    if not cart_items.exists():
        messages.error(request, 'Your cart is empty!')
        return redirect('customer:cart')

    address_id = request.POST.get('address_id')
    payment_method = request.POST.get('payment_method', 'cod')

    if not address_id:
        messages.error(request, 'Please select a delivery address.')
        return redirect('orders:checkout')

    address = get_object_or_404(Address, id=address_id, user=request.user)

    subtotal = sum(item.get_total_price() for item in cart_items)
    delivery_charge = 0 if subtotal >= 500 else 40
    discount = 0

    coupon_code = request.session.get('coupon_code', '')
    coupon = None
    if coupon_code:
        try:
            coupon = Coupon.objects.get(code=coupon_code)
            if coupon.is_valid() and subtotal >= coupon.minimum_order:
                if coupon.discount_percent:
                    discount = (subtotal * coupon.discount_percent) / 100
                else:
                    discount = coupon.discount_amount
                coupon.used_count += 1
                coupon.save()
        except Coupon.DoesNotExist:
            coupon = None

    total = subtotal + delivery_charge - discount

    # Create order
    order = Order.objects.create(
        user=request.user,
        payment_method=payment_method,
        delivery_name=address.name,
        delivery_phone=address.phone,
        delivery_address=address.address_line1 + (f', {address.address_line2}' if address.address_line2 else ''),
        delivery_city=address.city,
        delivery_state=address.state,
        delivery_pincode=address.pincode,
        subtotal=subtotal,
        discount=discount,
        delivery_charge=delivery_charge,
        total=total,
        coupon=coupon,
    )

    # Create order items
    for item in cart_items:
        OrderItem.objects.create(
            order=order,
            product=item.product,
            farmer=item.product.farmer,
            product_name=item.product.name,
            product_image=item.product.get_image_url(),
            price=item.product.get_display_price(),
            quantity=item.quantity,
            unit=item.product.unit,
        )
        # Reduce stock
        if item.product.stock >= item.quantity:
            item.product.stock -= item.quantity
            item.product.save()

    # Initial tracking
    OrderTracking.objects.create(
        order=order,
        status='Order Placed',
        description='Your order has been placed successfully and is awaiting confirmation.',
    )

    # Clear cart and coupon
    cart_items.delete()
    if 'coupon_code' in request.session:
        del request.session['coupon_code']

    # Update customer profile
    profile = request.user.customer_profile if hasattr(request.user, 'customer_profile') else None
    if profile:
        profile.total_orders += 1
        profile.save()

    messages.success(request, f'Order #{order.order_number} placed successfully!')
    return redirect('orders:order_success', order_number=order.order_number)


@login_required
def order_success(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    return render(request, 'orders/order_success.html', {'order': order})


@login_required
def order_detail(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    tracking = order.tracking.all()
    return render(request, 'orders/order_detail.html', {'order': order, 'tracking': tracking})


@login_required
def cancel_order(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    if order.status in ['pending', 'confirmed']:
        order.status = 'cancelled'
        order.save()
        OrderTracking.objects.create(
            order=order,
            status='Cancelled',
            description='Order was cancelled by customer.',
        )
        # Restore stock
        for item in order.items.all():
            if item.product:
                item.product.stock += item.quantity
                item.product.save()
        messages.success(request, f'Order #{order_number} has been cancelled.')
    else:
        messages.error(request, 'This order cannot be cancelled.')
    return redirect('customer:orders')


@login_required
def create_razorpay_order(request):
    data = json.loads(request.body)
    amount = int(float(data.get('amount', 0)) * 100)  # Convert to paise

    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
    payment_data = {
        'amount': amount,
        'currency': 'INR',
        'receipt': f'order_{request.user.id}',
    }
    razorpay_order = client.order.create(data=payment_data)
    return JsonResponse({'order_id': razorpay_order['id'], 'amount': amount})


@login_required
def verify_payment(request):
    data = json.loads(request.body)
    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
    try:
        client.utility.verify_payment_signature(data)
        return JsonResponse({'success': True})
    except Exception:
        return JsonResponse({'success': False, 'error': 'Payment verification failed'})
