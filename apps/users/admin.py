"""Admin configuration for Users app."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html

from apps.users.models import User, FarmerProfile, BusinessProfile


class FarmerProfileInline(admin.StackedInline):
    """Inline admin for FarmerProfile."""
    model = FarmerProfile
    can_delete = False
    verbose_name_plural = 'Farmer Profile'
    fk_name = 'user'
    extra = 0
    max_num = 1
    fieldsets = (
        ('Farm Details', {
            'fields': (
                ('farm_name', 'farm_size', 'farm_size_unit'),
                'crops_grown',
                'farming_experience_years',
            )
        }),
        ('Additional Info', {
            'fields': (
                ('is_organic_farmer', 'has_irrigation'),
                'address',
                'profile_picture',
            ),
            'classes': ('collapse',),
        }),
    )


class BusinessProfileInline(admin.StackedInline):
    """Inline admin for BusinessProfile."""
    model = BusinessProfile
    can_delete = False
    verbose_name_plural = 'Business Profile'
    fk_name = 'user'
    extra = 0
    max_num = 1
    fieldsets = (
        ('Business Details', {
            'fields': (
                'business_name',
                'business_license_number',
                ('business_type', 'years_in_business'),
                'business_address',
            )
        }),
        ('Verification', {
            'fields': (
                ('is_verified', 'verified_at', 'verified_by'),
                'license_document',
            )
        }),
        ('Additional Info', {
            'fields': (
                'tax_id',
                'website',
                'categories',
                'profile_picture',
            ),
            'classes': ('collapse',),
        }),
    )


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Custom User admin with role-based inlines and improved display."""
    
    list_display = [
        'email', 'get_full_name', 'role_badge', 'phone_number',
        'is_active', 'date_joined',
    ]
    list_filter = ['role', 'is_active', 'is_staff', 'date_joined']
    search_fields = ['email', 'username', 'first_name', 'last_name', 'phone_number']
    ordering = ['-date_joined']
    readonly_fields = ['date_joined', 'last_login']
    list_per_page = 25
    
    fieldsets = (
        ('Account Information', {
            'fields': ('email', 'username', 'password')
        }),
        ('Personal Information', {
            'fields': (
                ('first_name', 'last_name'),
                ('phone_number', 'location'),
            )
        }),
        ('Role & Permissions', {
            'fields': (
                'role',
                ('is_active', 'is_staff', 'is_superuser'),
                'groups', 'user_permissions',
            ),
        }),
        ('Important Dates', {
            'fields': ('last_login', 'date_joined'),
            'classes': ('collapse',),
        }),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'email', 'username', 'first_name', 'last_name',
                'phone_number', 'role', 'password1', 'password2'
            ),
        }),
    )
    
    def get_inlines(self, request, obj=None):
        """Show appropriate profile inline based on user role."""
        if obj:
            if obj.role == 'FARMER':
                return [FarmerProfileInline]
            elif obj.role == 'BUSINESS_OWNER':
                return [BusinessProfileInline]
        return []
    
    def role_badge(self, obj):
        """Display role as colored badge."""
        colors = {
            'FARMER': ('#D1FAE5', '#065F46', '🌾 Farmer'),
            'BUSINESS_OWNER': ('#EEF2FF', '#4338CA', '🏢 Business'),
            'ADMIN': ('#FEF3C7', '#92400E', '👑 Admin'),
        }
        bg, color, label = colors.get(obj.role, ('#F1F5F9', '#475569', obj.role))
        return format_html(
            '<span style="background: {}; color: {}; padding: 4px 10px; border-radius: 20px; font-size: 0.75rem; font-weight: 500;">{}</span>',
            bg, color, label
        )
    role_badge.short_description = 'Role'
    
    def get_readonly_fields(self, request, obj=None):
        """Make role readonly after creation."""
        readonly = list(self.readonly_fields)
        if obj:
            readonly.append('role')
        return readonly


@admin.register(FarmerProfile)
class FarmerProfileAdmin(admin.ModelAdmin):
    """Admin for FarmerProfile."""
    list_display = ['user', 'farm_name', 'farm_size', 'farming_experience_years', 'is_organic_farmer']
    search_fields = ['user__email', 'farm_name', 'crops_grown']
    list_filter = ['is_organic_farmer', 'has_irrigation', 'farm_size_unit']
    raw_id_fields = ['user']
    list_per_page = 25


@admin.register(BusinessProfile)
class BusinessProfileAdmin(admin.ModelAdmin):
    """Admin for BusinessProfile."""
    list_display = [
        'business_name', 'user_email', 'business_license_number',
        'is_verified', 'business_type', 'years_in_business'
    ]
    search_fields = ['business_name', 'business_license_number', 'user__email']
    list_filter = ['is_verified', 'business_type', 'years_in_business']
    raw_id_fields = ['user', 'verified_by']
    list_per_page = 25
    
    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = 'Email'
    user_email.admin_order_field = 'user__email'
    
    actions = ['verify_businesses', 'unverify_businesses']
    
    @admin.action(description='✅ Verify selected businesses')
    def verify_businesses(self, request, queryset):
        count = 0
        for profile in queryset.filter(is_verified=False):
            profile.verify(request.user)
            count += 1
        self.message_user(request, f'{count} business(es) successfully verified.')
    
    @admin.action(description='❌ Unverify selected businesses')
    def unverify_businesses(self, request, queryset):
        count = 0
        for profile in queryset.filter(is_verified=True):
            profile.unverify()
            count += 1
        self.message_user(request, f'{count} business(es) unverified.')