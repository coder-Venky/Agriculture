from django.contrib import admin
from .models import User, FarmerProfile, CustomerProfile, Address


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['username', 'email', 'role', 'is_approved', 'date_joined']
    list_filter = ['role', 'is_approved', 'is_active']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    list_editable = ['is_approved']
    actions = ['approve_farmers', 'reject_farmers']

    def approve_farmers(self, request, queryset):
        queryset.filter(role='farmer').update(is_approved=True)
        self.message_user(request, 'Selected farmers approved successfully.')
    approve_farmers.short_description = 'Approve selected farmers'

    def reject_farmers(self, request, queryset):
        queryset.filter(role='farmer').update(is_approved=False)
        self.message_user(request, 'Selected farmers rejected.')
    reject_farmers.short_description = 'Reject selected farmers'


@admin.register(FarmerProfile)
class FarmerProfileAdmin(admin.ModelAdmin):
    list_display = ['farm_name', 'user', 'farm_location', 'is_verified', 'rating']
    list_filter = ['is_verified']
    search_fields = ['farm_name', 'user__username']
    list_editable = ['is_verified']


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'loyalty_points', 'total_orders', 'created_at']
    search_fields = ['user__username', 'user__email']


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ['user', 'name', 'city', 'state', 'is_default']
    list_filter = ['state', 'address_type']
    search_fields = ['user__username', 'city', 'state']
