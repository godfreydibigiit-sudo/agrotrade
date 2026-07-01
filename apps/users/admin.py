"""Admin configuration for Users app."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _

from apps.users.models import User, FarmerProfile, BusinessProfile


class FarmerProfileInline(admin.StackedInline):
    """Inline admin for FarmerProfile."""
    model = FarmerProfile
    can_delete = False
    verbose_name_plural = 'Farmer Profile'
    fk_name = 'user'
    extra = 0
    fieldsets = (
        (None, {
            'fields': (
                'farm_name', 'farm_size', 'farm_size_unit',
                'crops_grown', 'farming_experience_years',
                'is_organic_farmer', 'has_irrigation',
            )
        }),
        ('Contact', {
            'fields': ('address', 'profile_picture')
        }),
    )


class BusinessProfileInline(admin.StackedInline):
    """Inline admin for BusinessProfile."""
    model = BusinessProfile
    can_delete = False
    verbose_name_plural = 'Business Profile'
    fk_name = 'user'
    extra = 0
    fieldsets = (
        (None, {
            'fields': (
                'business_name', 'business_license_number',
                'business_type', 'business_address',
            )
        }),
        ('Verification', {
            'fields': ('is_verified', 'verified_at', 'verified_by', 'license_document')
        }),
        ('Additional Info', {
            'fields': ('tax_id', 'website', 'years_in_business', 'categories', 'profile_picture')
        }),
    )


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Custom User admin with role-based inlines."""
    
    list_display = [
        'email', 'username', 'get_full_name', 'role',
        'phone_number', 'is_active', 'is_verified_business',
        'date_joined',
    ]
    list_filter = ['role', 'is_active', 'is_staff', 'date_joined']
    search_fields = ['email', 'username', 'first_name', 'last_name', 'phone_number']
    ordering = ['-date_joined']
    readonly_fields = ['date_joined', 'last_login']
    
    fieldsets = (
        (None, {'fields': ('email', 'username', 'password')}),
        (_('Personal info'), {
            'fields': ('first_name', 'last_name', 'phone_number', 'location')
        }),
        (_('Role & Permissions'), {
            'fields': ('role', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        (_('Important dates'), {
            'fields': ('last_login', 'date_joined')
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
    
    def is_verified_business(self, obj):
        """Show verification status for business owners."""
        if obj.role == 'BUSINESS_OWNER' and hasattr(obj, 'business_profile'):
            return obj.business_profile.is_verified
        return '-'
    is_verified_business.boolean = True
    is_verified_business.short_description = 'Verified Business'
    
    def get_readonly_fields(self, request, obj=None):
        """Make role readonly after creation."""
        readonly = list(self.readonly_fields)
        if obj:  # Editing existing user
            readonly.append('role')
        return readonly


@admin.register(FarmerProfile)
class FarmerProfileAdmin(admin.ModelAdmin):
    """Admin for FarmerProfile."""
    list_display = ['user', 'farm_name', 'farm_size', 'farming_experience_years']
    search_fields = ['user__email', 'farm_name', 'crops_grown']
    list_filter = ['is_organic_farmer', 'has_irrigation', 'farm_size_unit']
    raw_id_fields = ['user']


@admin.register(BusinessProfile)
class BusinessProfileAdmin(admin.ModelAdmin):
    """Admin for BusinessProfile."""
    list_display = [
        'business_name', 'user', 'business_license_number',
        'is_verified', 'business_type', 'years_in_business'
    ]
    search_fields = ['business_name', 'business_license_number', 'user__email']
    list_filter = ['is_verified', 'business_type', 'years_in_business']
    raw_id_fields = ['user', 'verified_by']
    
    actions = ['verify_businesses', 'unverify_businesses']
    
    def verify_businesses(self, request, queryset):
        """Admin action to verify selected businesses."""
        count = 0
        for profile in queryset.filter(is_verified=False):
            profile.verify(request.user)
            count += 1
        self.message_user(request, f'{count} business(es) successfully verified.')
    verify_businesses.short_description = 'Verify selected businesses'
    
    def unverify_businesses(self, request, queryset):
        """Admin action to unverify selected businesses."""
        count = 0
        for profile in queryset.filter(is_verified=True):
            profile.unverify()
            count += 1
        self.message_user(request, f'{count} business(es) unverified.')
    unverify_businesses.short_description = 'Unverify selected businesses'