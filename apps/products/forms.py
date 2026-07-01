"""
Forms for Product and Harvest management.
"""

from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Field, Submit, Div, Row, Column, HTML

from apps.products.models import Product, Harvest, Category


class ProductForm(forms.ModelForm):
    """Form for business owners to list agricultural inputs."""
    
    class Meta:
        model = Product
        fields = [
            'category', 'name', 'description', 'brand',
            'price_per_unit', 'unit', 'stock_quantity',
            'min_order_quantity', 'max_order_quantity',
            'expiry_date', 'manufacturer', 'weight',
            'image', 'is_available',
        ]
        widgets = {
            'category': forms.Select(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Product name'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'brand': forms.TextInput(attrs={'class': 'form-control'}),
            'price_per_unit': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'unit': forms.Select(attrs={'class': 'form-control'}),
            'stock_quantity': forms.NumberInput(attrs={'class': 'form-control'}),
            'min_order_quantity': forms.NumberInput(attrs={'class': 'form-control'}),
            'max_order_quantity': forms.NumberInput(attrs={'class': 'form-control'}),
            'expiry_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'manufacturer': forms.TextInput(attrs={'class': 'form-control'}),
            'weight': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'is_available': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only show INPUT categories
        self.fields['category'].queryset = Category.objects.filter(
            category_type='INPUT', is_active=True
        )
        
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_enctype = 'multipart/form-data'
        self.helper.layout = Layout(
            Row(
                Column(Field('category'), css_class='col-md-6'),
                Column(Field('brand'), css_class='col-md-6'),
            ),
            Field('name'),
            Field('description'),
            HTML('<h5 class="mt-3">Pricing & Quantity</h5><hr>'),
            Row(
                Column(Field('price_per_unit'), css_class='col-md-4'),
                Column(Field('unit'), css_class='col-md-4'),
                Column(Field('stock_quantity'), css_class='col-md-4'),
            ),
            Row(
                Column(Field('min_order_quantity'), css_class='col-md-6'),
                Column(Field('max_order_quantity'), css_class='col-md-6'),
            ),
            HTML('<h5 class="mt-3">Additional Information</h5><hr>'),
            Row(
                Column(Field('manufacturer'), css_class='col-md-6'),
                Column(Field('weight'), css_class='col-md-6'),
            ),
            Field('expiry_date'),
            Field('image'),
            Div(
                Field('is_available'),
                css_class='form-check mb-3'
            ),
            Submit('submit', 'Save Product', css_class='btn btn-primary'),
        )


class HarvestForm(forms.ModelForm):
    """Form for farmers to list agricultural outputs."""
    
    class Meta:
        model = Harvest
        fields = [
            'category', 'crop_name', 'variety', 'description',
            'quantity_available', 'unit', 'price_per_unit',
            'quality_grade', 'moisture_content',
            'harvest_date', 'pickup_location',
            'is_negotiable', 'image', 'is_available',
        ]
        widgets = {
            'category': forms.Select(attrs={'class': 'form-control'}),
            'crop_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Crop name'}),
            'variety': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'quantity_available': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'unit': forms.Select(attrs={'class': 'form-control'}),
            'price_per_unit': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'quality_grade': forms.Select(attrs={'class': 'form-control'}),
            'moisture_content': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'harvest_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'pickup_location': forms.TextInput(attrs={'class': 'form-control'}),
            'is_negotiable': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'is_available': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].queryset = Category.objects.filter(
            category_type='OUTPUT', is_active=True
        )
        
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_enctype = 'multipart/form-data'
        self.helper.layout = Layout(
            Row(
                Column(Field('category'), css_class='col-md-6'),
                Column(Field('quality_grade'), css_class='col-md-6'),
            ),
            Field('crop_name'),
            Field('variety'),
            Field('description'),
            HTML('<h5 class="mt-3">Quantity & Pricing</h5><hr>'),
            Row(
                Column(Field('quantity_available'), css_class='col-md-4'),
                Column(Field('unit'), css_class='col-md-4'),
                Column(Field('price_per_unit'), css_class='col-md-4'),
            ),
            Div(
                Field('is_negotiable'),
                css_class='form-check mb-3'
            ),
            HTML('<h5 class="mt-3">Additional Information</h5><hr>'),
            Row(
                Column(Field('harvest_date'), css_class='col-md-6'),
                Column(Field('moisture_content'), css_class='col-md-6'),
            ),
            Field('pickup_location'),
            Field('image'),
            Div(
                Field('is_available'),
                css_class='form-check mb-3'
            ),
            Submit('submit', 'Save Harvest', css_class='btn btn-success'),
        )