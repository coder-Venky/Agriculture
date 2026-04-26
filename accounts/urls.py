from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('register/', views.register_customer, name='register'),
    path('register/farmer/', views.register_farmer, name='register_farmer'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('addresses/', views.address_list, name='addresses'),
    path('addresses/add/', views.add_address, name='add_address'),
    path('addresses/edit/<int:pk>/', views.edit_address, name='edit_address'),
    path('addresses/delete/<int:pk>/', views.delete_address, name='delete_address'),
    path('addresses/set-default/<int:pk>/', views.set_default_address, name='set_default_address'),
]
