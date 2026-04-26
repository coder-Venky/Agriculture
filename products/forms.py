from django import forms
from .models import Review, Product


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.Select(choices=[(i, f'{i} Star{"s" if i > 1 else ""}') for i in range(1, 6)]),
            'comment': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Share your experience with this product...'}),
        }


class CartForm(forms.Form):
    quantity = forms.IntegerField(min_value=1, max_value=100, initial=1)


class ProductSearchForm(forms.Form):
    q = forms.CharField(required=False, label='Search', widget=forms.TextInput(
        attrs={'placeholder': 'Search for vegetables, fruits, grains...', 'class': 'form-control'}
    ))
    category = forms.CharField(required=False)
    min_price = forms.DecimalField(required=False, label='Min Price (₹)')
    max_price = forms.DecimalField(required=False, label='Max Price (₹)')
