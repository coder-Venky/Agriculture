from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count, Avg, Q
from django.utils import timezone
from datetime import timedelta
from products.models import Product, Category
from orders.models import Order, OrderItem
from accounts.models import FarmerProfile
from .forms import ProductForm


def farmer_required(view_func):
    """Decorator to ensure user is a farmer."""
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:login')
        if request.user.role != 'farmer':
            messages.error(request, 'Access denied. Farmer account required.')
            return redirect('products:home')
        if not request.user.is_approved:
            messages.warning(request, 'Your account is pending approval.')
            return redirect('products:home')
        return view_func(request, *args, **kwargs)
    return wrapper


@farmer_required
def dashboard(request):
    farmer = request.user
    products = Product.objects.filter(farmer=farmer)
    
    # Stats
    total_products = products.count()
    active_products = products.filter(status='available').count()
    out_of_stock = products.filter(status='out_of_stock').count()
    
    # Orders containing farmer's products
    order_items = OrderItem.objects.filter(farmer=farmer).select_related('order')
    total_orders = order_items.values('order').distinct().count()
    
    # Revenue
    total_revenue = order_items.filter(
        order__payment_status='paid'
    ).aggregate(total=Sum('total'))['total'] or 0
    
    # Monthly revenue
    last_30_days = timezone.now() - timedelta(days=30)
    monthly_revenue = order_items.filter(
        order__ordered_at__gte=last_30_days,
        order__payment_status='paid'
    ).aggregate(total=Sum('total'))['total'] or 0
    
    # Recent orders
    recent_orders = Order.objects.filter(
        items__farmer=farmer
    ).distinct().order_by('-ordered_at')[:5]
    
    # Revenue by month (last 6 months)
    monthly_data = []
    for i in range(5, -1, -1):
        month_start = (timezone.now() - timedelta(days=30*i)).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        month_end = (month_start + timedelta(days=32)).replace(day=1)
        rev = order_items.filter(
            order__ordered_at__gte=month_start,
            order__ordered_at__lt=month_end,
            order__payment_status='paid'
        ).aggregate(total=Sum('total'))['total'] or 0
        monthly_data.append({
            'month': month_start.strftime('%b %Y'),
            'revenue': float(rev)
        })
    
    # Top products
    top_products = products.annotate(
        total_sold=Sum('orderitem__quantity')
    ).order_by('-total_sold')[:5]
    
    context = {
        'total_products': total_products,
        'active_products': active_products,
        'out_of_stock': out_of_stock,
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'monthly_revenue': monthly_revenue,
        'recent_orders': recent_orders,
        'monthly_data': monthly_data,
        'top_products': top_products,
        'low_stock_products': products.filter(stock__lte=10, stock__gt=0),
    }
    return render(request, 'farmer/dashboard.html', context)


@farmer_required
def product_list(request):
    products = Product.objects.filter(farmer=request.user).select_related('category').order_by('-created_at')
    
    search = request.GET.get('q', '')
    status = request.GET.get('status', '')
    if search:
        products = products.filter(Q(name__icontains=search) | Q(category__name__icontains=search))
    if status:
        products = products.filter(status=status)
    
    return render(request, 'farmer/products.html', {
        'products': products,
        'search': search,
        'status_filter': status,
    })


@farmer_required
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.farmer = request.user
            product.save()
            messages.success(request, f'Product "{product.name}" added successfully!')
            return redirect('farmer:products')
    else:
        form = ProductForm()
    return render(request, 'farmer/product_form.html', {'form': form, 'action': 'Add'})


@farmer_required
def edit_product(request, pk):
    product = get_object_or_404(Product, pk=pk, farmer=request.user)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, f'Product "{product.name}" updated successfully!')
            return redirect('farmer:products')
    else:
        form = ProductForm(instance=product)
    return render(request, 'farmer/product_form.html', {'form': form, 'action': 'Edit', 'product': product})


@farmer_required
def delete_product(request, pk):
    product = get_object_or_404(Product, pk=pk, farmer=request.user)
    if request.method == 'POST':
        name = product.name
        product.delete()
        messages.success(request, f'Product "{name}" deleted successfully!')
        return redirect('farmer:products')
    return render(request, 'farmer/confirm_delete.html', {'product': product})


@farmer_required
def orders_view(request):
    order_items = OrderItem.objects.filter(
        farmer=request.user
    ).select_related('order', 'order__user').order_by('-order__ordered_at')
    
    status_filter = request.GET.get('status', '')
    if status_filter:
        order_items = order_items.filter(order__status=status_filter)
    
    # Unique orders
    orders = Order.objects.filter(items__farmer=request.user).distinct().order_by('-ordered_at')
    if status_filter:
        orders = orders.filter(status=status_filter)
    
    return render(request, 'farmer/orders.html', {
        'orders': orders,
        'order_items': order_items,
        'status_filter': status_filter,
    })


@farmer_required
def update_order_status(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    # Verify farmer has items in this order
    if not order.items.filter(farmer=request.user).exists():
        messages.error(request, 'Access denied.')
        return redirect('farmer:orders')
    
    new_status = request.POST.get('status')
    if new_status in dict(Order.STATUS_CHOICES):
        order.status = new_status
        order.save()
        from orders.models import OrderTracking
        OrderTracking.objects.create(
            order=order,
            status=new_status.replace('_', ' ').title(),
            description=f'Order status updated to {new_status.replace("_", " ").title()} by farmer.',
        )
        messages.success(request, f'Order status updated to {new_status}.')
    return redirect('farmer:orders')


@farmer_required
def revenue_view(request):
    farmer = request.user
    order_items = OrderItem.objects.filter(farmer=farmer, order__payment_status='paid')
    
    # Category-wise revenue
    category_revenue = order_items.values('product__category__name').annotate(
        total=Sum('total'),
        count=Count('id')
    ).order_by('-total')
    
    # Monthly data for last 12 months
    monthly_data = []
    for i in range(11, -1, -1):
        month_start = (timezone.now() - timedelta(days=30*i)).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        month_end = (month_start + timedelta(days=32)).replace(day=1)
        rev = order_items.filter(
            order__ordered_at__gte=month_start,
            order__ordered_at__lt=month_end,
        ).aggregate(total=Sum('total'))['total'] or 0
        monthly_data.append({
            'month': month_start.strftime('%b'),
            'revenue': float(rev)
        })
    
    total_revenue = order_items.aggregate(total=Sum('total'))['total'] or 0
    
    context = {
        'total_revenue': total_revenue,
        'category_revenue': category_revenue,
        'monthly_data': monthly_data,
    }
    return render(request, 'farmer/revenue.html', context)
