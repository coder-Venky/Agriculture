from django.contrib import admin
from .models import Product, Category, Review, Wishlist, Cart, Coupon, ProductImage


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'is_active']
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ['is_active']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'farmer', 'category', 'price', 'stock', 'status', 'is_featured', 'created_at']
    list_filter = ['status', 'category', 'is_featured', 'is_organic', 'is_seasonal']
    search_fields = ['name', 'farmer__username', 'category__name']
    list_editable = ['status', 'is_featured', 'stock']
    readonly_fields = ['views_count', 'rating', 'total_reviews']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['product', 'user', 'rating', 'is_approved', 'created_at']
    list_filter = ['rating', 'is_approved']
    list_editable = ['is_approved']


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ['code', 'discount_percent', 'discount_amount', 'is_active', 'valid_from', 'valid_to', 'used_count']
    list_editable = ['is_active']


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['user', 'product', 'quantity', 'added_at']


admin.site.register(Wishlist)
admin.site.register(ProductImage)
