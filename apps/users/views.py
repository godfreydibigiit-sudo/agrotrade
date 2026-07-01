"""
Views for user authentication, registration, and profile management.

Includes:
- Custom login/logout views
- Farmer and Business registration
- Profile views and updates
- Password management
"""

from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import (
    LoginView,
    LogoutView,
    PasswordChangeView,
    PasswordResetView,
    PasswordResetConfirmView,
)
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy, reverse
from django.views.generic import (
    CreateView,
    UpdateView,
    DetailView,
    TemplateView,
    FormView,
    View,
)
from django.utils.decorators import method_decorator
from django.db import transaction
from django.http import Http404

from apps.core.mixins import (
    FarmerRequiredMixin,
    BusinessOwnerRequiredMixin,
    SuccessMessageMixin,
)
from apps.core.constants import UserRole
from apps.users.forms import (
    CustomAuthenticationForm,
    FarmerRegistrationForm,
    BusinessRegistrationForm,
    FarmerProfileUpdateForm,
    BusinessProfileUpdateForm,
)
from apps.users.models import User, FarmerProfile, BusinessProfile


# =============================================================================
# AUTHENTICATION VIEWS
# =============================================================================

class CustomLoginView(SuccessMessageMixin, LoginView):
    """
    Custom login view with email authentication.
    Redirects authenticated users to their dashboard.
    """
    template_name = 'registration/login.html'
    form_class = CustomAuthenticationForm
    redirect_authenticated_user = True
    
    def get_success_url(self):
        """Redirect to role-based dashboard after login."""
        user = self.request.user
        if user.role == UserRole.FARMER:
            return reverse('core:farmer_dashboard')
        elif user.role == UserRole.BUSINESS_OWNER:
            return reverse('core:business_dashboard')
        elif user.role == UserRole.ADMIN:
            return reverse('admin:index')
        return reverse('core:home')
    
    def form_valid(self, form):
        """Handle remember me functionality."""
        remember_me = form.cleaned_data.get('remember_me', False)
        
        if not remember_me:
            self.request.session.set_expiry(0)
        
        messages.success(self.request, f'Welcome back, {form.get_user().get_full_name()}!')
        return super().form_valid(form)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Sign In'
        return context


class CustomLogoutView(LogoutView):
    """Custom logout view with success message."""
    next_page = reverse_lazy('core:home')
    
    def dispatch(self, request, *args, **kwargs):
        messages.info(request, 'You have been successfully logged out.')
        return super().dispatch(request, *args, **kwargs)


# =============================================================================
# REGISTRATION VIEWS
# =============================================================================

class FarmerRegistrationView(SuccessMessageMixin, CreateView):
    """
    Registration view for farmers.
    Creates user account with Farmer role and FarmerProfile.
    """
    template_name = 'registration/register_farmer.html'
    form_class = FarmerRegistrationForm
    success_message = 'Registration successful! Welcome to AgroTrade.'
    
    def get_success_url(self):
        return reverse('core:farmer_dashboard')
    
    def dispatch(self, request, *args, **kwargs):
        """Redirect authenticated users to dashboard."""
        if request.user.is_authenticated:
            return redirect('core:dashboard')
        return super().dispatch(request, *args, **kwargs)
    
    def form_valid(self, form):
        """Save user and log them in automatically."""
        with transaction.atomic():
            user = form.save()
            login(self.request, user)
        
        return redirect(self.get_success_url())
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Register as Farmer'
        return context


class BusinessRegistrationView(SuccessMessageMixin, CreateView):
    """
    Registration view for business owners.
    Creates user account with Business Owner role and BusinessProfile.
    """
    template_name = 'registration/register_business.html'
    form_class = BusinessRegistrationForm
    success_message = 'Registration successful! Please complete your business profile.'
    
    def get_success_url(self):
        return reverse('core:business_dashboard')
    
    def dispatch(self, request, *args, **kwargs):
        """Redirect authenticated users to dashboard."""
        if request.user.is_authenticated:
            return redirect('core:dashboard')
        return super().dispatch(request, *args, **kwargs)
    
    def form_valid(self, form):
        """Save user and log them in automatically."""
        with transaction.atomic():
            # FIX: Save the form to get the user object
            user = form.save()
            # FIX: login() takes (request, user) - NOT self.request.user
            login(self.request, user)
        
        return redirect(self.get_success_url())
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Register as Business Owner'
        return context

# =============================================================================
# REGISTRATION TYPE SELECTION
# =============================================================================

class RegistrationChoiceView(TemplateView):
    """View for users to choose their registration type."""
    template_name = 'registration/register_choice.html'
    
    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('core:dashboard')
        return super().dispatch(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Choose Registration Type'
        return context


# =============================================================================
# PROFILE VIEWS (FIXED)
# =============================================================================

class ProfileRedirectView(LoginRequiredMixin, View):
    """
    Redirect to the appropriate profile page based on user role.
    This is the main profile entry point: /users/profile/
    
    FIX: Uses View instead of TemplateView since it always redirects.
    """
    
    def get(self, request, *args, **kwargs):
        user = request.user
        
        if user.role == UserRole.FARMER:
            return redirect('users:farmer_profile', pk=user.pk)
        elif user.role == UserRole.BUSINESS_OWNER:
            return redirect('users:business_profile', pk=user.pk)
        else:
            messages.warning(request, 'Profile not available for your account type.')
            return redirect('core:home')


class FarmerProfileView(LoginRequiredMixin, DetailView):
    """
    View for displaying farmer profile.
    
    FIX: Checks user role BEFORE trying to find FarmerProfile.
    Only allows access if the requested user is actually a farmer.
    """
    model = FarmerProfile
    template_name = 'users/farmer_profile.html'
    context_object_name = 'profile'
    
    def get_object(self, queryset=None):
        """
        Get the farmer profile with role validation.
        
        Steps:
        1. Get the user by pk from URL
        2. Check if user's role is FARMER
        3. If yes, return their FarmerProfile
        4. If no, raise 404
        """
        pk = self.kwargs.get('pk')
        
        # Step 1: Get user (or 404 if user doesn't exist)
        user = get_object_or_404(User, pk=pk)
        
        # Step 2: Check if user is a farmer
        if user.role != UserRole.FARMER:
            # User exists but is NOT a farmer (e.g., business owner)
            # Return proper 404 instead of error
            raise Http404("No Farmer Profile found matching the query")
        
        # Step 3: Get or create farmer profile
        # Using get_or_create to handle edge case where profile is missing
        profile, created = FarmerProfile.objects.get_or_create(user=user)
        
        return profile
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.object.user
        
        # Add recent activity
        try:
            from apps.products.models import Harvest
            from apps.orders.models import Order
            
            context['active_harvests'] = Harvest.objects.filter(
                farmer=user, is_available=True, is_active=True
            ).order_by('-created_at')[:5]
            
            context['recent_sales'] = Order.objects.filter(
                seller=user
            ).select_related('buyer').order_by('-created_at')[:5]
            
            context['recent_purchases'] = Order.objects.filter(
                buyer=user
            ).select_related('seller').order_by('-created_at')[:5]
            
        except Exception:
            context['active_harvests'] = []
            context['recent_sales'] = []
            context['recent_purchases'] = []
        
        return context


class BusinessProfileView(LoginRequiredMixin, DetailView):
    """
    View for displaying business owner profile.
    
    FIX: Checks user role BEFORE trying to find BusinessProfile.
    Only allows access if the requested user is actually a business owner.
    """
    model = BusinessProfile
    template_name = 'users/business_profile.html'
    context_object_name = 'profile'
    
    def get_object(self, queryset=None):
        """
        Get the business profile with role validation.
        
        Steps:
        1. Get the user by pk from URL
        2. Check if user's role is BUSINESS_OWNER
        3. If yes, return their BusinessProfile
        4. If no, raise 404
        """
        pk = self.kwargs.get('pk')
        
        # Step 1: Get user (or 404 if user doesn't exist)
        user = get_object_or_404(User, pk=pk)
        
        # Step 2: Check if user is a business owner
        if user.role != UserRole.BUSINESS_OWNER:
            # User exists but is NOT a business owner (e.g., farmer)
            # Return proper 404 instead of error
            raise Http404("No Business Profile found matching the query")
        
        # Step 3: Get or create business profile
        profile, created = BusinessProfile.objects.get_or_create(
            user=user,
            defaults={
                'business_name': user.get_full_name() or 'New Business',
                'business_license_number': f"PENDING-{user.pk}",
                'business_address': 'To be updated',
                'business_type': 'To be specified',
            }
        )
        
        return profile
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.object.user
        
        try:
            from apps.products.models import Product
            from apps.orders.models import Order
            
            context['active_products'] = Product.objects.filter(
                business_owner=user, is_available=True, is_active=True
            ).order_by('-created_at')[:5]
            
            context['recent_sales'] = Order.objects.filter(
                seller=user
            ).select_related('buyer').order_by('-created_at')[:5]
            
            context['recent_purchases'] = Order.objects.filter(
                buyer=user
            ).select_related('seller').order_by('-created_at')[:5]
            
            context['low_stock_products'] = Product.objects.filter(
                business_owner=user, is_active=True, stock_quantity__lte=10
            )[:5]
            
        except Exception:
            context['active_products'] = []
            context['recent_sales'] = []
            context['recent_purchases'] = []
            context['low_stock_products'] = []
        
        return context


# =============================================================================
# PROFILE UPDATE VIEWS
# =============================================================================

class FarmerProfileUpdateView(FarmerRequiredMixin, SuccessMessageMixin, UpdateView):
    """View for farmers to update their profile."""
    model = FarmerProfile
    form_class = FarmerProfileUpdateForm
    template_name = 'users/farmer_profile_form.html'
    success_message = 'Profile updated successfully!'
    
    def get_object(self, queryset=None):
        """Return the current user's farmer profile."""
        profile, created = FarmerProfile.objects.get_or_create(user=self.request.user)
        return profile
    
    def get_form_kwargs(self):
        """Pass the user instance to the form."""
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs
    
    def get_success_url(self):
        return reverse('users:farmer_profile', kwargs={'pk': self.request.user.pk})


class BusinessProfileUpdateView(BusinessOwnerRequiredMixin, SuccessMessageMixin, UpdateView):
    """View for business owners to update their profile."""
    model = BusinessProfile
    form_class = BusinessProfileUpdateForm
    template_name = 'users/business_profile_form.html'
    success_message = 'Business profile updated successfully!'
    
    def get_object(self, queryset=None):
        """Return the current user's business profile."""
        profile, created = BusinessProfile.objects.get_or_create(
            user=self.request.user,
            defaults={
                'business_name': self.request.user.get_full_name() or 'New Business',
                'business_license_number': f"PENDING-{self.request.user.pk}",
                'business_address': 'To be updated',
                'business_type': 'To be specified',
            }
        )
        return profile
    
    def get_form_kwargs(self):
        """Pass the user instance to the form."""
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs
    
    def get_success_url(self):
        return reverse('users:business_profile', kwargs={'pk': self.request.user.pk})


# =============================================================================
# PASSWORD MANAGEMENT
# =============================================================================

class CustomPasswordChangeView(LoginRequiredMixin, SuccessMessageMixin, PasswordChangeView):
    """Custom password change view."""
    template_name = 'registration/password_change.html'
    success_url = reverse_lazy('users:profile')
    success_message = 'Your password was successfully changed!'