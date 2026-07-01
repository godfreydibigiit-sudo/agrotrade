"""
Views for Product and Harvest management.
"""
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q, Count
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy, reverse
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView,
)

from apps.core.mixins import (
    FarmerRequiredMixin,
    BusinessOwnerRequiredMixin,
    SuccessMessageMixin,
)
from apps.products.models import Product, Harvest, Category
from apps.products.forms import ProductForm, HarvestForm


# =============================================================================
# PRODUCT (INPUT) VIEWS
# =============================================================================

class ProductListView(ListView):
    """Public listing of all available agricultural inputs."""
    model = Product
    template_name = 'products/input_list.html'
    context_object_name = 'products'
    paginate_by = 12
    
    def get_queryset(self):
        """Get available products with optional filters."""
        queryset = Product.objects.filter(
            is_active=True
        ).select_related(
            'category', 'business_owner__business_profile'
        ).order_by('-created_at')
        
        # Search filter
        name = self.request.GET.get('name', '').strip()
        if name:
            queryset = queryset.filter(
                Q(name__icontains=name) |
                Q(description__icontains=name) |
                Q(brand__icontains=name)
            )
        
        # Category filter
        category_id = self.request.GET.get('category')
        if category_id:
            queryset = queryset.filter(category_id=category_id)
        
        # Price range filter
        min_price = self.request.GET.get('min_price')
        max_price = self.request.GET.get('max_price')
        if min_price:
            queryset = queryset.filter(price_per_unit__gte=min_price)
        if max_price:
            queryset = queryset.filter(price_per_unit__lte=max_price)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.filter(
            category_type='INPUT', is_active=True
        )
        context['page_title'] = 'Agricultural Inputs Marketplace'
        context['total_count'] = self.get_queryset().count()
        return context


class ProductDetailView(DetailView):
    """Detailed view of a single product."""
    model = Product
    template_name = 'products/input_detail.html'
    context_object_name = 'product'
    
    def get_queryset(self):
        return Product.objects.select_related(
            'category', 'business_owner__business_profile'
        ).all()
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Related products from same business
        context['related_products'] = Product.objects.filter(
            business_owner=self.object.business_owner,
            is_available=True,
            is_active=True
        ).exclude(pk=self.object.pk)[:4]
        context['page_title'] = self.object.name
        return context


class ProductCreateView(BusinessOwnerRequiredMixin, SuccessMessageMixin, CreateView):
    """Create a new agricultural input product."""
    model = Product
    form_class = ProductForm
    template_name = 'products/input_form.html'
    success_message = 'Product listed successfully!'
    
    def form_valid(self, form):
        form.instance.business_owner = self.request.user
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse('products:input_detail', kwargs={'slug': self.object.slug})


class ProductUpdateView(BusinessOwnerRequiredMixin, SuccessMessageMixin, UpdateView):
    """Update an existing product."""
    model = Product
    form_class = ProductForm
    template_name = 'products/input_form.html'
    success_message = 'Product updated successfully!'
    
    def get_queryset(self):
        return Product.objects.filter(business_owner=self.request.user)
    
    def get_success_url(self):
        return reverse('products:input_detail', kwargs={'slug': self.object.slug})


class ProductDeleteView(BusinessOwnerRequiredMixin, DeleteView):
    """Delete a product."""
    model = Product
    template_name = 'products/input_confirm_delete.html'
    success_url = reverse_lazy('products:my_inventory')
    
    def get_queryset(self):
        return Product.objects.filter(business_owner=self.request.user)
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Product deleted successfully!')
        return super().delete(request, *args, **kwargs)


class MyInventoryView(BusinessOwnerRequiredMixin, ListView):
    """Business owner's inventory management."""
    model = Product
    template_name = 'products/inventory_list.html'
    context_object_name = 'products'
    paginate_by = 20
    
    def get_queryset(self):
        return Product.objects.filter(
            business_owner=self.request.user, is_active=True
        ).select_related('category').order_by('-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        products = self.get_queryset()
        context['total_products'] = products.count()
        context['out_of_stock'] = products.filter(stock_quantity=0).count()
        context['low_stock'] = products.filter(stock_quantity__gt=0, stock_quantity__lte=10).count()
        return context


class ProductListByCategoryView(ListView):
    """List products filtered by category."""
    model = Product
    template_name = 'products/input_list.html'
    context_object_name = 'products'
    paginate_by = 12
    
    def get_queryset(self):
        self.category = get_object_or_404(Category, slug=self.kwargs['slug'], category_type='INPUT')
        return Product.objects.filter(
            category=self.category, is_active=True
        ).select_related('category', 'business_owner__business_profile').order_by('-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['category'] = self.category
        context['categories'] = Category.objects.filter(category_type='INPUT', is_active=True)
        context['page_title'] = f'{self.category.name} - Agricultural Inputs'
        return context


# =============================================================================
# HARVEST (OUTPUT) VIEWS
# =============================================================================

class HarvestListView(ListView):
    """Public listing of all available agricultural outputs."""
    model = Harvest
    template_name = 'products/harvest_list.html'
    context_object_name = 'harvests'
    paginate_by = 12
    
    def get_queryset(self):
        """Get available harvests with optional filters."""
        queryset = Harvest.objects.filter(
            is_active=True
        ).select_related(
            'category', 'farmer__farmer_profile'
        ).order_by('-created_at')
        
        # Search filter
        crop_name = self.request.GET.get('crop_name', '').strip()
        if crop_name:
            queryset = queryset.filter(
                Q(crop_name__icontains=crop_name) |
                Q(description__icontains=crop_name) |
                Q(variety__icontains=crop_name)
            )
        
        # Category filter
        category_id = self.request.GET.get('category')
        if category_id:
            queryset = queryset.filter(category_id=category_id)
        
        # Quality filter
        quality_grade = self.request.GET.get('quality_grade')
        if quality_grade:
            queryset = queryset.filter(quality_grade=quality_grade)
        
        # Price range filter
        min_price = self.request.GET.get('min_price')
        max_price = self.request.GET.get('max_price')
        if min_price:
            queryset = queryset.filter(price_per_unit__gte=min_price)
        if max_price:
            queryset = queryset.filter(price_per_unit__lte=max_price)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.filter(
            category_type='OUTPUT', is_active=True
        )
        context['page_title'] = 'Agricultural Outputs Marketplace'
        context['total_count'] = self.get_queryset().count()
        return context


class HarvestDetailView(DetailView):
    """Detailed view of a single harvest."""
    model = Harvest
    template_name = 'products/harvest_detail.html'
    context_object_name = 'harvest'
    
    def get_queryset(self):
        return Harvest.objects.select_related(
            'category', 'farmer__farmer_profile'
        ).all()
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = self.object.crop_name
        return context


class HarvestCreateView(FarmerRequiredMixin, SuccessMessageMixin, CreateView):
    """List a new harvest for sale."""
    model = Harvest
    form_class = HarvestForm
    template_name = 'products/harvest_form.html'
    success_message = 'Harvest listed successfully!'
    
    def form_valid(self, form):
        form.instance.farmer = self.request.user
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse('products:output_detail', kwargs={'slug': self.object.slug})


class HarvestUpdateView(FarmerRequiredMixin, SuccessMessageMixin, UpdateView):
    """Update an existing harvest listing."""
    model = Harvest
    form_class = HarvestForm
    template_name = 'products/harvest_form.html'
    success_message = 'Harvest updated successfully!'
    
    def get_queryset(self):
        return Harvest.objects.filter(farmer=self.request.user)
    
    def get_success_url(self):
        return reverse('products:output_detail', kwargs={'slug': self.object.slug})


class HarvestDeleteView(FarmerRequiredMixin, DeleteView):
    """Delete a harvest listing."""
    model = Harvest
    template_name = 'products/harvest_confirm_delete.html'
    success_url = reverse_lazy('core:farmer_dashboard')
    
    def get_queryset(self):
        return Harvest.objects.filter(farmer=self.request.user)
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Harvest listing removed!')
        return super().delete(request, *args, **kwargs)


class MyHarvestsView(FarmerRequiredMixin, ListView):
    """Farmer's harvest listings."""
    model = Harvest
    template_name = 'products/my_harvests.html'
    context_object_name = 'harvests'
    paginate_by = 20
    
    def get_queryset(self):
        return Harvest.objects.filter(
            farmer=self.request.user, is_active=True
        ).select_related('category').order_by('-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'My Harvests'
        return context


class HarvestListByCategoryView(ListView):
    """List harvests filtered by category."""
    model = Harvest
    template_name = 'products/harvest_list.html'
    context_object_name = 'harvests'
    paginate_by = 12
    
    def get_queryset(self):
        self.category = get_object_or_404(Category, slug=self.kwargs['slug'], category_type='OUTPUT')
        return Harvest.objects.filter(
            category=self.category, is_active=True
        ).select_related('category', 'farmer__farmer_profile').order_by('-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['category'] = self.category
        context['categories'] = Category.objects.filter(category_type='OUTPUT', is_active=True)
        context['page_title'] = f'{self.category.name} - Agricultural Outputs'
        return context