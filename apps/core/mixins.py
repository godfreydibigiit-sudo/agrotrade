"""
View mixins for AgroTrade application.

These mixins provide reusable view-level functionality for:
- Authentication checks
- Role-based access control
- Context data injection
- Success message handling
"""

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.contrib.auth.views import redirect_to_login


class RoleRequiredMixin(UserPassesTestMixin):
    """
    Mixin to restrict access based on user role.
    
    Usage:
        class FarmerOnlyView(RoleRequiredMixin, View):
            allowed_roles = ['FARMER']
    """
    
    allowed_roles = []
    raise_exception = True  # Raise 403 instead of redirecting
    
    def test_func(self):
        """Test if user has the required role."""
        user = self.request.user
        if not user.is_authenticated:
            return False
        return user.role in self.allowed_roles
    
    def handle_no_permission(self):
        """Handle unauthorized access."""
        if self.raise_exception:
            raise PermissionDenied("You don't have permission to access this page.")
        
        messages.error(
            self.request,
            'You do not have permission to access that page.'
        )
        return redirect('core:home')


class FarmerRequiredMixin(RoleRequiredMixin):
    """Access restricted to Farmer role only."""
    allowed_roles = ['FARMER']


class BusinessOwnerRequiredMixin(RoleRequiredMixin):
    """Access restricted to Business Owner role only."""
    allowed_roles = ['BUSINESS_OWNER']


class ActiveUserRequiredMixin(LoginRequiredMixin):
    """
    Ensures user is logged in AND their account is active.
    Redirects to a custom page if account is inactive.
    """
    
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(
                self.request.get_full_path(),
                self.get_login_url(),
                self.get_redirect_field_name()
            )
        
        if not request.user.is_active:
            messages.warning(
                request,
                'Your account has been deactivated. Please contact support.'
            )
            return redirect('core:home')
        
        return super().dispatch(request, *args, **kwargs)


class SuccessMessageMixin:
    """
    Adds a success message on successful form submission.
    
    Usage:
        class MyCreateView(SuccessMessageMixin, CreateView):
            success_message = "Record created successfully!"
    """
    
    success_message = ''
    
    def form_valid(self, form):
        """Add success message when form is valid."""
        response = super().form_valid(form)
        if self.success_message:
            messages.success(self.request, self.success_message)
        return response


class UserContextMixin:
    """
    Adds common user-related context data to views.
    """
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.is_authenticated:
            context['user_role'] = self.request.user.role
            context['is_farmer'] = self.request.user.role == 'FARMER'
            context['is_business_owner'] = self.request.user.role == 'BUSINESS_OWNER'
        return context


class BaseAppMixin(LoginRequiredMixin, UserContextMixin):
    """
    Base mixin that combines common functionality for all app views.
    
    All authenticated views should inherit from this.
    """
    
    login_url = reverse_lazy('users:login')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['current_app'] = self.request.resolver_match.namespace
        return context