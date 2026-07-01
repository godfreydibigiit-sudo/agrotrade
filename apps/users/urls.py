"""URL configuration for Users app."""

from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'users'

urlpatterns = [
    # Authentication
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', views.CustomLogoutView.as_view(), name='logout'),
    
    # Registration
    path('register/', views.RegistrationChoiceView.as_view(), name='register_choice'),
    path('register/farmer/', views.FarmerRegistrationView.as_view(), name='register_farmer'),
    path('register/business/', views.BusinessRegistrationView.as_view(), name='register_business'),
    
    # Profile
    path('profile/', views.ProfileRedirectView.as_view(), name='profile'),
    path('profile/farmer/<int:pk>/', views.FarmerProfileView.as_view(), name='farmer_profile'),
    path('profile/business/<int:pk>/', views.BusinessProfileView.as_view(), name='business_profile'),
    path('profile/farmer/edit/', views.FarmerProfileUpdateView.as_view(), name='farmer_profile_edit'),
    path('profile/business/edit/', views.BusinessProfileUpdateView.as_view(), name='business_profile_edit'),
    
    # Password Management
    path('password/change/', views.CustomPasswordChangeView.as_view(), name='password_change'),
    path('password/change/done/', auth_views.PasswordChangeDoneView.as_view(
        template_name='registration/password_change_done.html'
    ), name='password_change_done'),
    path('password/reset/', auth_views.PasswordResetView.as_view(
        template_name='registration/password_reset.html',
        email_template_name='registration/password_reset_email.html',
        subject_template_name='registration/password_reset_subject.txt',
    ), name='password_reset'),
    path('password/reset/done/', auth_views.PasswordResetDoneView.as_view(
        template_name='registration/password_reset_done.html'
    ), name='password_reset_done'),
    path('password/reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='registration/password_reset_confirm.html'
    ), name='password_reset_confirm'),
    path('password/reset/complete/', auth_views.PasswordResetCompleteView.as_view(
        template_name='registration/password_reset_complete.html'
    ), name='password_reset_complete'),
]