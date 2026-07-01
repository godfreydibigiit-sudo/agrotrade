"""
Forms for user authentication, registration, and profile management.
"""
import re
import uuid
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.core.exceptions import ValidationError
from django.db import transaction
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Field, Submit, Div, Row, Column, HTML

from apps.core.constants import UserRole
from apps.users.models import FarmerProfile, BusinessProfile
from apps.users.constants import BUSINESS_CATEGORIES, FARM_SIZE_UNITS

User = get_user_model()


# =============================================================================
# AUTHENTICATION FORM
# =============================================================================

class CustomAuthenticationForm(AuthenticationForm):
    """Custom login form with email field."""
    
    username = forms.EmailField(
        label='Email Address',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email address',
            'autocomplete': 'email',
            'autofocus': True,
        })
    )
    
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your password',
            'autocomplete': 'current-password',
        })
    )
    
    def clean_username(self):
        """Normalize email to lowercase."""
        return self.cleaned_data['username'].lower().strip()


# =============================================================================
# BASE REGISTRATION FORM
# =============================================================================

class BaseRegistrationForm(UserCreationForm):
    """
    Base registration form with common fields for all users.
    """
    
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'your.email@example.com',
        })
    )
    
    first_name = forms.CharField(
        required=True,
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your first name',
        })
    )
    
    last_name = forms.CharField(
        required=True,
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your last name',
        })
    )
    
    phone_number = forms.CharField(
        required=True,
        max_length=17,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '+255XXXXXXXXX',
        })
    )
    
    location = forms.CharField(
        required=True,
        max_length=255,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'City, Region, or District',
        })
    )
    
    password1 = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Create a strong password (min 8 characters)',
        })
    )
    
    password2 = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm your password',
        })
    )
    
    class Meta:
        model = User
        fields = [
            'email', 'first_name', 'last_name',
            'phone_number', 'location', 'password1', 'password2'
        ]
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_class = 'needs-validation'
    
    def clean_email(self):
        """Validate email uniqueness and format."""
        email = self.cleaned_data['email'].lower().strip()
        
        if User.objects.filter(email=email).exists():
            raise ValidationError('An account with this email already exists.')
        
        return email
    
    def clean_phone_number(self):
        """Validate phone number format and uniqueness."""
        phone = self.cleaned_data.get('phone_number', '').strip()
        
        if not phone:
            return phone
        
        # Remove formatting characters
        cleaned_phone = re.sub(r'[\s\-\(\)\.]', '', phone)
        
        # Check minimum length
        if len(cleaned_phone) < 9:
            raise ValidationError('Phone number is too short.')
        
        # Check it contains digits with optional leading +
        if not re.match(r'^[\+]?[0-9]+$', cleaned_phone):
            raise ValidationError('Enter a valid phone number.')
        
        return phone
    
    def _generate_unique_username(self, email, first_name='', last_name=''):
        """Generate a guaranteed unique username."""
        if email:
            base = email.split('@')[0].lower()
        elif first_name and last_name:
            base = f"{first_name}{last_name}".lower()
        elif first_name:
            base = first_name.lower()
        else:
            base = 'user'
        
        base = re.sub(r'[^a-z0-9]', '', base)
        
        if len(base) < 3:
            base = f"user{base}"
        
        base = base[:25]
        
        if not User.objects.filter(username=base).exists():
            return base
        
        counter = 1
        while counter < 1000:
            username = f"{base}{counter}"
            if not User.objects.filter(username=username).exists():
                return username
            counter += 1
        
        unique_suffix = uuid.uuid4().hex[:8]
        return f"{base}{unique_suffix}"
    
    def save(self, commit=True):
        """Save user with auto-generated username."""
        username = self._generate_unique_username(
            email=self.cleaned_data.get('email', ''),
            first_name=self.cleaned_data.get('first_name', ''),
            last_name=self.cleaned_data.get('last_name', ''),
        )
        
        user = super().save(commit=False)
        
        user.username = username
        user.email = self.cleaned_data['email'].lower()
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.phone_number = self.cleaned_data['phone_number']
        user.location = self.cleaned_data['location']
        
        if commit:
            user.save()
        
        return user


# =============================================================================
# FARMER REGISTRATION FORM
# =============================================================================

class FarmerRegistrationForm(BaseRegistrationForm):
    """Registration form for farmers."""
    
    farm_name = forms.CharField(
        required=False,
        max_length=255,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Your farm name (optional)',
        })
    )
    
    farm_size = forms.DecimalField(
        required=False,
        max_digits=10,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Farm size',
        })
    )
    
    farm_size_unit = forms.ChoiceField(
        choices=FARM_SIZE_UNITS,
        initial='ACRES',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    crops_grown = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'List crops you grow (e.g., Maize, Rice, Beans)',
        })
    )
    
    terms_agreement = forms.BooleanField(
        required=True,
        label='I agree to the Terms of Service and Privacy Policy',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    class Meta(BaseRegistrationForm.Meta):
        fields = BaseRegistrationForm.Meta.fields + [
            'farm_name', 'farm_size', 'farm_size_unit', 'crops_grown'
        ]
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper.layout = Layout(
            Row(
                Column(Field('first_name'), css_class='col-md-6'),
                Column(Field('last_name'), css_class='col-md-6'),
            ),
            Field('email'),
            Field('phone_number'),
            Field('location'),
            HTML('<h5 class="mt-4" style="color: #1E293B;">Farm Information</h5><hr>'),
            Field('farm_name'),
            Row(
                Column(Field('farm_size'), css_class='col-md-8'),
                Column(Field('farm_size_unit'), css_class='col-md-4'),
            ),
            Field('crops_grown'),
            HTML('<hr>'),
            Field('password1'),
            Field('password2'),
            Div(
                Field('terms_agreement'),
                css_class='form-check mb-3'
            ),
            Submit('submit', 'Register as Farmer', css_class='btn btn-success w-100'),
        )
    
    @transaction.atomic
    def save(self, commit=True):
        """Save user with FARMER role and update farmer profile."""
        user = super().save(commit=False)
        
        # 🔑 CRITICAL: Set role to FARMER
        user.role = UserRole.FARMER
        
        if commit:
            user.save()
            
            # Update farmer profile
            profile, created = FarmerProfile.objects.get_or_create(user=user)
            profile.farm_name = self.cleaned_data.get('farm_name', '')
            profile.farm_size = self.cleaned_data.get('farm_size')
            profile.farm_size_unit = self.cleaned_data.get('farm_size_unit', 'ACRES')
            profile.crops_grown = self.cleaned_data.get('crops_grown', '')
            profile.save()
        
        return user


# =============================================================================
# BUSINESS REGISTRATION FORM (FIXED)
# =============================================================================

class BusinessRegistrationForm(BaseRegistrationForm):
    """Registration form for business owners."""
    
    business_name = forms.CharField(
        required=True,
        max_length=255,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Registered business name',
        })
    )
    
    business_license_number = forms.CharField(
        required=True,
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'BLA-XXXX-YYYY or TIN-XXXXXXXXX',
        })
    )
    
    business_address = forms.CharField(
        required=True,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Physical business address',
        })
    )
    
    business_type = forms.ChoiceField(
        choices=[('', 'Select business type...')] + BUSINESS_CATEGORIES,
        required=True,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    license_document = forms.FileField(
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': '.pdf,.jpg,.jpeg,.png',
        }),
        help_text='Upload business license (PDF, JPG, PNG - Max 5MB)'
    )
    
    tax_id = forms.CharField(
        required=False,
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Tax Identification Number (optional)',
        })
    )
    
    terms_agreement = forms.BooleanField(
        required=True,
        label='I confirm that the information provided is accurate and agree to the Terms of Service',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    class Meta(BaseRegistrationForm.Meta):
        fields = BaseRegistrationForm.Meta.fields + [
            'business_name', 'business_license_number',
            'business_address', 'business_type', 'license_document', 'tax_id'
        ]
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper.layout = Layout(
            Row(
                Column(Field('first_name'), css_class='col-md-6'),
                Column(Field('last_name'), css_class='col-md-6'),
            ),
            Field('email'),
            Field('phone_number'),
            Field('location'),
            HTML('<h5 class="mt-4" style="color: #1E293B;">Business Information</h5><hr>'),
            Field('business_name'),
            Field('business_license_number'),
            Field('business_address'),
            Field('business_type'),
            Field('tax_id'),
            Field('license_document'),
            HTML('<hr>'),
            Field('password1'),
            Field('password2'),
            Div(
                Field('terms_agreement'),
                css_class='form-check mb-3'
            ),
            Submit('submit', 'Register as Business Owner', css_class='btn btn-primary w-100'),
        )
    
    # 🔑 FIX: This method is now INSIDE the class (properly indented)
    def clean_business_license_number(self):
        """Validate business license uniqueness and format."""
        license_number = self.cleaned_data.get('business_license_number', '').strip().upper()
        
        if not license_number:
            raise ValidationError('Business license number is required.')
        
        # Basic validation
        if len(license_number) < 3:
            raise ValidationError('Business license number must be at least 3 characters.')
        
        # Check uniqueness
        if BusinessProfile.objects.filter(
            business_license_number=license_number
        ).exists():
            raise ValidationError('A business with this license number is already registered.')
        
        return license_number
    
    @transaction.atomic
    def save(self, commit=True):
        """Save user with BUSINESS_OWNER role and update business profile."""
        user = super().save(commit=False)
        
        # 🔑 CRITICAL: Set role to BUSINESS_OWNER
        user.role = UserRole.BUSINESS_OWNER
        
        if commit:
            user.save()
            
            # Get or create business profile
            profile, created = BusinessProfile.objects.get_or_create(
                user=user,
                defaults={
                    'business_name': self.cleaned_data.get('business_name', ''),
                    'business_license_number': self.cleaned_data.get('business_license_number', ''),
                    'business_address': self.cleaned_data.get('business_address', ''),
                    'business_type': self.cleaned_data.get('business_type', ''),
                }
            )
            
            # Update profile fields
            profile.business_name = self.cleaned_data.get('business_name', profile.business_name)
            profile.business_license_number = self.cleaned_data.get('business_license_number', profile.business_license_number)
            profile.business_address = self.cleaned_data.get('business_address', profile.business_address)
            profile.business_type = self.cleaned_data.get('business_type', profile.business_type)
            profile.tax_id = self.cleaned_data.get('tax_id', '')
            
            if self.cleaned_data.get('license_document'):
                profile.license_document = self.cleaned_data['license_document']
            
            profile.save()
        
        return user


# =============================================================================
# PROFILE UPDATE FORMS
# =============================================================================

class FarmerProfileUpdateForm(forms.ModelForm):
    """Form for updating farmer profile information."""
    
    first_name = forms.CharField(max_length=150, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    last_name = forms.CharField(max_length=150, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    phone_number = forms.CharField(max_length=17, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    location = forms.CharField(max_length=255, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    
    class Meta:
        model = FarmerProfile
        fields = [
            'farm_name', 'farm_size', 'farm_size_unit',
            'crops_grown', 'farming_experience_years',
            'address', 'is_organic_farmer', 'has_irrigation',
            'profile_picture',
        ]
        widgets = {
            'farm_name': forms.TextInput(attrs={'class': 'form-control'}),
            'farm_size': forms.NumberInput(attrs={'class': 'form-control'}),
            'farm_size_unit': forms.Select(attrs={'class': 'form-control'}),
            'crops_grown': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'farming_experience_years': forms.NumberInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'is_organic_farmer': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'has_irrigation': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'profile_picture': forms.FileInput(attrs={'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if self.user:
            self.fields['first_name'].initial = self.user.first_name
            self.fields['last_name'].initial = self.user.last_name
            self.fields['phone_number'].initial = self.user.phone_number
            self.fields['location'].initial = self.user.location
    
    def save(self, commit=True):
        profile = super().save(commit=commit)
        if self.user:
            self.user.first_name = self.cleaned_data['first_name']
            self.user.last_name = self.cleaned_data['last_name']
            self.user.phone_number = self.cleaned_data['phone_number']
            self.user.location = self.cleaned_data['location']
            self.user.save()
        return profile


class BusinessProfileUpdateForm(forms.ModelForm):
    """Form for updating business profile information."""
    
    first_name = forms.CharField(max_length=150, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    last_name = forms.CharField(max_length=150, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    phone_number = forms.CharField(max_length=17, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    location = forms.CharField(max_length=255, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    
    class Meta:
        model = BusinessProfile
        fields = [
            'business_name', 'business_address', 'business_type',
            'categories', 'website', 'tax_id',
            'years_in_business', 'profile_picture',
        ]
        widgets = {
            'business_name': forms.TextInput(attrs={'class': 'form-control'}),
            'business_address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'business_type': forms.TextInput(attrs={'class': 'form-control'}),
            'categories': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'website': forms.URLInput(attrs={'class': 'form-control'}),
            'tax_id': forms.TextInput(attrs={'class': 'form-control'}),
            'years_in_business': forms.NumberInput(attrs={'class': 'form-control'}),
            'profile_picture': forms.FileInput(attrs={'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if self.user:
            self.fields['first_name'].initial = self.user.first_name
            self.fields['last_name'].initial = self.user.last_name
            self.fields['phone_number'].initial = self.user.phone_number
            self.fields['location'].initial = self.user.location
    
    def save(self, commit=True):
        profile = super().save(commit=commit)
        if self.user:
            self.user.first_name = self.cleaned_data['first_name']
            self.user.last_name = self.cleaned_data['last_name']
            self.user.phone_number = self.cleaned_data['phone_number']
            self.user.location = self.cleaned_data['location']
            self.user.save()
        return profile