from django.urls import path
from . import views

app_name = 'farmer'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('products/', views.product_list, name='products'),
    path('products/add/', views.add_product, name='add_product'),
    path('products/edit/<int:pk>/', views.edit_product, name='edit_product'),
    path('products/delete/<int:pk>/', views.delete_product, name='delete_product'),
    path('orders/', views.orders_view, name='orders'),
    path('orders/update/<int:order_id>/', views.update_order_status, name='update_order'),
    path('revenue/', views.revenue_view, name='revenue'),
]
