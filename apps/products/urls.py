"""URL configuration for Products app."""

from django.urls import path
from . import views

app_name = 'products'

urlpatterns = [
    # =========================================================================
    # INPUT PRODUCTS - Fixed paths FIRST, then slug patterns
    # =========================================================================
    
    # Create new input (MUST come before slug patterns)
    path('inputs/add/', views.ProductCreateView.as_view(), name='input_add'),
    
    # List all inputs
    path('inputs/', views.ProductListView.as_view(), name='input_list'),
    
    # Filter by category (MUST come before detail slug)
    path('inputs/category/<slug:slug>/', views.ProductListByCategoryView.as_view(), name='input_list_by_category'),
    
    # Input detail (slug pattern - keep LAST)
    path('inputs/<slug:slug>/', views.ProductDetailView.as_view(), name='input_detail'),
    
    # Input edit
    path('inputs/<slug:slug>/edit/', views.ProductUpdateView.as_view(), name='input_edit'),
    
    # Input delete
    path('inputs/<slug:slug>/delete/', views.ProductDeleteView.as_view(), name='input_delete'),
    
    # =========================================================================
    # INVENTORY MANAGEMENT
    # =========================================================================
    path('inventory/', views.MyInventoryView.as_view(), name='my_inventory'),
    
    # =========================================================================
    # OUTPUT HARVESTS - Fixed paths FIRST, then slug patterns
    # =========================================================================
    
    # Create new harvest (MUST come before slug patterns)
    path('outputs/add/', views.HarvestCreateView.as_view(), name='output_add'),
    
    # List all outputs
    path('outputs/', views.HarvestListView.as_view(), name='output_list'),
    
    # Filter by category (MUST come before detail slug)
    path('outputs/category/<slug:slug>/', views.HarvestListByCategoryView.as_view(), name='output_list_by_category'),
    
    # Output detail (slug pattern - keep LAST)
    path('outputs/<slug:slug>/', views.HarvestDetailView.as_view(), name='output_detail'),
    
    # Output edit
    path('outputs/<slug:slug>/edit/', views.HarvestUpdateView.as_view(), name='output_edit'),
    
    # Output delete
    path('outputs/<slug:slug>/delete/', views.HarvestDeleteView.as_view(), name='output_delete'),
    
    # =========================================================================
    # MY HARVESTS
    # =========================================================================
    path('my-harvests/', views.MyHarvestsView.as_view(), name='my_harvests'),
]