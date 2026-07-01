"""
Forms for order creation and management.
"""

from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Field, Submit, Div, Row, Column, HTML

from apps.products.models import Product, Harvest
from apps.orders.models import Order


class OrderConfirmationForm(forms.Form):
    """Form for confirming or cancelling orders."""
    
    action = forms.ChoiceField(
        choices=[
            ('confirm', 'Confirm Order'),
            ('cancel', 'Cancel Order'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'})
    )
    
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Add any notes or cancellation reason...'
        })
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Field('action'),
            Field('notes'),
            Submit('submit', 'Submit', css_class='btn btn-primary'),
        )


class OrderCreateForm(forms.Form):
    """
    Form for creating a new order.
    Dynamically handles both input and output orders.
    """
    
    quantity = forms.IntegerField(
        min_value=1,
        initial=1,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'min': '1',
        })
    )
    
    buyer_notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Add any special instructions or notes for the seller...'
        })
    )
    
    def __init__(self, *args, **kwargs):
        self.product = kwargs.pop('product', None)
        self.harvest = kwargs.pop('harvest', None)
        super().__init__(*args, **kwargs)
        
        # Set max quantity
        if self.product:
            self.fields['quantity'].widget.attrs['max'] = self.product.stock_quantity
            self.fields['quantity'].help_text = f'Maximum available: {self.product.stock_quantity} {self.product.get_unit_display()}'
        
        elif self.harvest:
            self.fields['quantity'].widget.attrs['max'] = int(self.harvest.quantity_available)
            self.fields['quantity'].help_text = f'Maximum available: {int(self.harvest.quantity_available)} {self.harvest.get_unit_display()}'
        
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Field('quantity'),
            Field('buyer_notes'),
            Submit('submit', 'Place Order', css_class='btn btn-success w-100'),
        )
    
    def clean_quantity(self):
        """Validate quantity against available stock."""
        quantity = self.cleaned_data['quantity']
        
        if self.product and quantity > self.product.stock_quantity:
            raise forms.ValidationError(
                f'Requested quantity exceeds available stock ({self.product.stock_quantity}).'
            )
        
        if self.harvest and quantity > self.harvest.quantity_available:
            raise forms.ValidationError(
                f'Requested quantity exceeds available harvest ({self.harvest.quantity_available}).'
            )
        
        return quantity