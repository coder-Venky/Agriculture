from django import forms
from products.models import Product, Category


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'name', 'category', 'description', 'price', 'discount_price',
            'quantity', 'unit', 'stock', 'status', 'image',
            'is_featured', 'is_seasonal', 'is_organic'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'e.g., Fresh Tomatoes, Basmati Rice'}),
            'description': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Describe your product...'}),
            'price': forms.NumberInput(attrs={'placeholder': 'Price in ₹', 'min': '0'}),
            'discount_price': forms.NumberInput(attrs={'placeholder': 'Discounted price (optional)', 'min': '0'}),
            'quantity': forms.NumberInput(attrs={'placeholder': 'e.g., 1, 0.5', 'step': '0.01'}),
            'stock': forms.NumberInput(attrs={'placeholder': 'Available stock count', 'min': '0'}),
        }
        labels = {
            'price': 'Price (₹)',
            'discount_price': 'Discount Price (₹)',
        }

    def clean(self):
        cleaned_data = super().clean()
        price = cleaned_data.get('price')
        discount_price = cleaned_data.get('discount_price')
        if discount_price and price and discount_price >= price:
            raise forms.ValidationError('Discount price must be less than the original price.')
        return cleaned_data
