from products.models import Cart, Category


def cart_count(request):
    count = 0
    if request.user.is_authenticated:
        count = Cart.objects.filter(user=request.user).count()
    return {'cart_count': count}


def categories_list(request):
    categories = Category.objects.filter(is_active=True)
    return {'all_categories': categories}
