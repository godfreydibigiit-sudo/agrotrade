"""
Custom filters for product and harvest search.
"""

import django_filters
from django import forms
from apps.products.models import Product, Harvest, Category


class ProductFilter(django_filters.FilterSet):
    """Filter for agricultural input products."""
    
    name = django_filters.CharFilter(
        lookup_expr='icontains',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Search products...'})
    )
    
    category = django_filters.ModelChoiceFilter(
        queryset=Category.objects.filter(category_type='INPUT', is_active=True),
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    min_price = django_filters.NumberFilter(
        field_name='price_per_unit',
        lookup_expr='gte',
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Min price'})
    )
    
    max_price = django_filters.NumberFilter(
        field_name='price_per_unit',
        lookup_expr='lte',
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Max price'})
    )
    
    class Meta:
        model = Product
        fields = ['name', 'category']


class HarvestFilter(django_filters.FilterSet):
    """Filter for agricultural output harvests."""
    
    crop_name = django_filters.CharFilter(
        lookup_expr='icontains',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Search harvests...'})
    )
    
    category = django_filters.ModelChoiceFilter(
        queryset=Category.objects.filter(category_type='OUTPUT', is_active=True),
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    quality_grade = django_filters.ChoiceFilter(
        choices=[('', 'All Qualities')] + list(Harvest._meta.get_field('quality_grade').choices),
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    min_price = django_filters.NumberFilter(
        field_name='price_per_unit',
        lookup_expr='gte',
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Min price'})
    )
    
    max_price = django_filters.NumberFilter(
        field_name='price_per_unit',
        lookup_expr='lte',
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Max price'})
    )
    
    class Meta:
        model = Harvest
        fields = ['crop_name', 'category', 'quality_grade']