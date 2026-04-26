from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User, FarmerProfile, CustomerProfile, Address


class CustomerRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(required=True)
    last_name = forms.CharField(required=True)
    phone = forms.CharField(max_length=15, required=False)

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'phone', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'customer'
        user.email = self.cleaned_data['email']
        user.phone = self.cleaned_data.get('phone', '')
        if commit:
            user.save()
            CustomerProfile.objects.create(user=user)
        return user


class FarmerRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(required=True)
    last_name = forms.CharField(required=True)
    phone = forms.CharField(max_length=15)
    farm_name = forms.CharField(max_length=200)
    farm_location = forms.CharField(max_length=300)
    farm_size = forms.CharField(max_length=100, required=False)
    description = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), required=False)

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'phone', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'farmer'
        user.email = self.cleaned_data['email']
        user.phone = self.cleaned_data['phone']
        user.is_approved = False  # Needs admin approval
        if commit:
            user.save()
            FarmerProfile.objects.create(
                user=user,
                farm_name=self.cleaned_data['farm_name'],
                farm_location=self.cleaned_data['farm_location'],
                farm_size=self.cleaned_data.get('farm_size', ''),
                description=self.cleaned_data.get('description', ''),
            )
        return user


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'placeholder': 'Username or Email', 'class': 'form-control'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Password', 'class': 'form-control'})
    )


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'phone', 'profile_picture', 'date_of_birth']
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
        }


class FarmerProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = FarmerProfile
        fields = ['farm_name', 'farm_location', 'farm_size', 'description', 'gst_number', 'bank_account', 'ifsc_code']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }


class AddressForm(forms.ModelForm):
    class Meta:
        model = Address
        fields = ['name', 'phone', 'address_line1', 'address_line2', 'city', 'state', 'pincode', 'address_type', 'is_default']
        widgets = {
            'address_line1': forms.TextInput(attrs={'placeholder': 'House/Flat No, Street Name'}),
            'address_line2': forms.TextInput(attrs={'placeholder': 'Area, Landmark (Optional)'}),
        }
