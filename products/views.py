from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Avg
from django.http import JsonResponse
from django.core.paginator import Paginator
from .models import Product, Category, Review, Wishlist, Cart, Coupon
from .forms import ReviewForm, CartForm


def home(request):
    featured_products = Product.objects.filter(is_featured=True, status='available').select_related('farmer', 'category')[:8]
    latest_products = Product.objects.filter(status='available').select_related('farmer', 'category')[:12]
    categories = Category.objects.filter(is_active=True)[:8]
    seasonal_products = Product.objects.filter(is_seasonal=True, status='available')[:4]
    organic_products = Product.objects.filter(is_organic=True, status='available')[:4]

    context = {
        'featured_products': featured_products,
        'latest_products': latest_products,
        'categories': categories,
        'seasonal_products': seasonal_products,
        'organic_products': organic_products,
    }
    return render(request, 'home/index.html', context)


def product_list(request):
    products = Product.objects.filter(status='available').select_related('farmer', 'category')
    categories = Category.objects.filter(is_active=True)

    # Filters
    category_slug = request.GET.get('category', '')
    search_query = request.GET.get('q', '')
    min_price = request.GET.get('min_price', '')
    max_price = request.GET.get('max_price', '')
    is_organic = request.GET.get('organic', '')
    sort_by = request.GET.get('sort', 'latest')

    if category_slug:
        products = products.filter(category__slug=category_slug)
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(category__name__icontains=search_query)
        )
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)
    if is_organic:
        products = products.filter(is_organic=True)

    # Sorting
    sort_options = {
        'latest': '-created_at',
        'price_low': 'price',
        'price_high': '-price',
        'rating': '-rating',
        'popular': '-views_count',
    }
    products = products.order_by(sort_options.get(sort_by, '-created_at'))

    paginator = Paginator(products, 12)
    page = request.GET.get('page', 1)
    products = paginator.get_page(page)

    context = {
        'products': products,
        'categories': categories,
        'selected_category': category_slug,
        'search_query': search_query,
        'min_price': min_price,
        'max_price': max_price,
        'sort_by': sort_by,
    }
    return render(request, 'products/product_list.html', context)


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    product.views_count += 1
    product.save()

    reviews = Review.objects.filter(product=product, is_approved=True).select_related('user')[:10]
    related_products = Product.objects.filter(
        category=product.category, status='available'
    ).exclude(id=product.id)[:4]

    in_wishlist = False
    in_cart = False
    if request.user.is_authenticated:
        in_wishlist = Wishlist.objects.filter(user=request.user, product=product).exists()
        in_cart = Cart.objects.filter(user=request.user, product=product).exists()

    review_form = ReviewForm()

    if request.method == 'POST' and request.user.is_authenticated:
        review_form = ReviewForm(request.POST)
        if review_form.is_valid():
            existing = Review.objects.filter(product=product, user=request.user).first()
            if existing:
                messages.warning(request, 'You have already reviewed this product.')
            else:
                review = review_form.save(commit=False)
                review.product = product
                review.user = request.user
                review.save()
                messages.success(request, 'Review submitted successfully!')
                return redirect('products:detail', slug=slug)

    context = {
        'product': product,
        'reviews': reviews,
        'related_products': related_products,
        'in_wishlist': in_wishlist,
        'in_cart': in_cart,
        'review_form': review_form,
    }
    return render(request, 'products/product_detail.html', context)


@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    quantity = int(request.POST.get('quantity', 1))

    if not product.is_in_stock():
        messages.error(request, 'Product is out of stock!')
        return redirect('products:detail', slug=product.slug)

    cart_item, created = Cart.objects.get_or_create(user=request.user, product=product)
    if not created:
        cart_item.quantity += quantity
    else:
        cart_item.quantity = quantity
    cart_item.save()

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        cart_count = Cart.objects.filter(user=request.user).count()
        return JsonResponse({'success': True, 'cart_count': cart_count, 'message': 'Added to cart!'})

    messages.success(request, f'{product.name} added to cart!')
    return redirect(request.META.get('HTTP_REFERER', 'products:list'))


@login_required
def remove_from_cart(request, cart_id):
    cart_item = get_object_or_404(Cart, id=cart_id, user=request.user)
    cart_item.delete()
    messages.success(request, 'Item removed from cart.')
    return redirect('customer:cart')


@login_required
def update_cart(request, cart_id):
    cart_item = get_object_or_404(Cart, id=cart_id, user=request.user)
    quantity = int(request.POST.get('quantity', 1))
    if quantity > 0:
        cart_item.quantity = quantity
        cart_item.save()
    else:
        cart_item.delete()
    return redirect('customer:cart')


@login_required
def toggle_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    wishlist_item = Wishlist.objects.filter(user=request.user, product=product).first()

    if wishlist_item:
        wishlist_item.delete()
        added = False
        msg = f'{product.name} removed from wishlist.'
    else:
        Wishlist.objects.create(user=request.user, product=product)
        added = True
        msg = f'{product.name} added to wishlist!'

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': True, 'added': added, 'message': msg})

    messages.success(request, msg)
    return redirect(request.META.get('HTTP_REFERER', 'products:list'))


def about(request):
    return render(request, 'home/about.html')


def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        message = request.POST.get('message')
        messages.success(request, 'Your message has been sent! We will get back to you soon.')
        return redirect('contact')
    return render(request, 'home/contact.html')
