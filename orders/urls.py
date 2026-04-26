from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('checkout/', views.checkout, name='checkout'),
    path('apply-coupon/', views.apply_coupon, name='apply_coupon'),
    path('place/', views.place_order, name='place_order'),
    path('success/<str:order_number>/', views.order_success, name='order_success'),
    path('detail/<str:order_number>/', views.order_detail, name='order_detail'),
    path('cancel/<str:order_number>/', views.cancel_order, name='cancel_order'),
    path('razorpay/create/', views.create_razorpay_order, name='razorpay_create'),
    path('razorpay/verify/', views.verify_payment, name='razorpay_verify'),
]
