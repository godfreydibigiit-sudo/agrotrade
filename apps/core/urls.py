"""
URL configuration for core app.

Contains URLs for:
- Home page
- Dashboards
- Static pages (About, Contact)
"""

from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    # Home & Static Pages
    path('', views.HomeView.as_view(), name='home'),
    path('about/', views.AboutView.as_view(), name='about'),
    path('contact/', views.ContactView.as_view(), name='contact'),
    
    # Dashboard Router (redirects based on role)
    path('dashboard/', views.dashboard_router, name='dashboard'),
    
    # Role-Specific Dashboards
    path('dashboard/farmer/', views.FarmerDashboardView.as_view(), name='farmer_dashboard'),
    path('dashboard/business/', views.BusinessDashboardView.as_view(), name='business_dashboard'),
]