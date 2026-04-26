from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import IntegrityError
from .forms import CustomerRegistrationForm, FarmerRegistrationForm, LoginForm, ProfileUpdateForm, FarmerProfileUpdateForm, AddressForm
from .models import User, Address, FarmerProfile, CustomerProfile


def register_customer(request):
    if request.user.is_authenticated:
        return redirect('products:home')
    if request.method == 'POST':
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, f'Welcome {user.first_name}! Your account has been created.')
            return redirect('customer:dashboard')
    else:
        form = CustomerRegistrationForm()
    return render(request, 'accounts/register_customer.html', {'form': form})


def register_farmer(request):
    if request.user.is_authenticated:
        return redirect('products:home')
    if request.method == 'POST':
        form = FarmerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Farmer registration submitted! Please wait for admin approval.')
            return redirect('accounts:login')
    else:
        form = FarmerRegistrationForm()
    return render(request, 'accounts/register_farmer.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect_by_role(request.user)
    if request.method == 'POST':
        form = LoginForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if user.role == 'farmer' and not user.is_approved:
                messages.error(request, 'Your farmer account is pending admin approval.')
                return redirect('accounts:login')
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            next_url = request.GET.get('next', '')
            if next_url:
                return redirect(next_url)
            return redirect_by_role(user)
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('products:home')


def redirect_by_role(user):
    if user.is_superuser or user.role == 'admin':
        from django.shortcuts import redirect
        return redirect('admin:index')
    elif user.role == 'farmer':
        from django.shortcuts import redirect
        return redirect('farmer:dashboard')
    else:
        from django.shortcuts import redirect
        return redirect('customer:dashboard')


@login_required
def profile_view(request):
    user = request.user
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('accounts:profile')
    else:
        form = ProfileUpdateForm(instance=user)

    farmer_form = None
    if user.is_farmer():
        profile, _ = FarmerProfile.objects.get_or_create(user=user)
        if request.method == 'POST' and 'farm_name' in request.POST:
            farmer_form = FarmerProfileUpdateForm(request.POST, instance=profile)
            if farmer_form.is_valid():
                farmer_form.save()
        else:
            farmer_form = FarmerProfileUpdateForm(instance=profile)

    return render(request, 'accounts/profile.html', {
        'form': form,
        'farmer_form': farmer_form,
    })


@login_required
def address_list(request):
    addresses = Address.objects.filter(user=request.user)
    return render(request, 'accounts/addresses.html', {'addresses': addresses})


@login_required
def add_address(request):
    if request.method == 'POST':
        form = AddressForm(request.POST)
        if form.is_valid():
            address = form.save(commit=False)
            address.user = request.user
            if address.is_default:
                Address.objects.filter(user=request.user).update(is_default=False)
            address.save()
            messages.success(request, 'Address added successfully!')
            next_url = request.GET.get('next', 'accounts:addresses')
            return redirect(next_url)
    else:
        form = AddressForm()
    return render(request, 'accounts/address_form.html', {'form': form, 'action': 'Add'})


@login_required
def edit_address(request, pk):
    address = get_object_or_404(Address, pk=pk, user=request.user)
    if request.method == 'POST':
        form = AddressForm(request.POST, instance=address)
        if form.is_valid():
            if form.cleaned_data.get('is_default'):
                Address.objects.filter(user=request.user).exclude(pk=pk).update(is_default=False)
            form.save()
            messages.success(request, 'Address updated successfully!')
            return redirect('accounts:addresses')
    else:
        form = AddressForm(instance=address)
    return render(request, 'accounts/address_form.html', {'form': form, 'action': 'Edit'})


@login_required
def delete_address(request, pk):
    address = get_object_or_404(Address, pk=pk, user=request.user)
    address.delete()
    messages.success(request, 'Address deleted successfully!')
    return redirect('accounts:addresses')


@login_required
def set_default_address(request, pk):
    Address.objects.filter(user=request.user).update(is_default=False)
    address = get_object_or_404(Address, pk=pk, user=request.user)
    address.is_default = True
    address.save()
    messages.success(request, 'Default address updated!')
    return redirect('accounts:addresses')
