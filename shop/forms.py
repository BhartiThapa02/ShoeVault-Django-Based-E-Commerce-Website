import re

from django import forms

from .models import ContactMessage, Order


class StyledModelForm(forms.ModelForm):
    """Gives every field the shop's input style and links errors for screen readers."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs['class'] = 'field'
            if self.is_bound and name in self.errors:
                field.widget.attrs.update({'aria-invalid': 'true', 'aria-describedby': f'{name}-error'})


class CheckoutForm(StyledModelForm):
    class Meta:
        model = Order
        fields = ['customer_name', 'customer_email', 'customer_phone',
                  'address', 'city', 'state', 'pincode']
        labels = {
            'customer_name': 'Full name',
            'customer_email': 'Email',
            'customer_phone': 'Mobile number',
            'address': 'House number, street and area',
        }
        widgets = {
            'customer_name': forms.TextInput(attrs={'autocomplete': 'name'}),
            'customer_email': forms.EmailInput(attrs={'autocomplete': 'email'}),
            'customer_phone': forms.TextInput(attrs={'autocomplete': 'tel', 'type': 'tel', 'placeholder': '98765 43210'}),
            'address': forms.Textarea(attrs={'autocomplete': 'street-address', 'rows': 3}),
            'city': forms.TextInput(attrs={'autocomplete': 'address-level2'}),
            'state': forms.TextInput(attrs={'autocomplete': 'address-level1'}),
            'pincode': forms.TextInput(attrs={'autocomplete': 'postal-code', 'inputmode': 'numeric', 'placeholder': '400001'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Allow spaces and dashes while typing; clean_customer_phone stores digits only.
        self.fields['customer_phone'].max_length = None
        self.fields['customer_phone'].validators = []
        self.fields['customer_phone'].widget.attrs.pop('maxlength', None)

    def clean_customer_phone(self):
        digits = re.sub(r'[\s()-]', '', self.cleaned_data['customer_phone'])
        match = re.fullmatch(r'(?:\+?91|0)?([6-9][0-9]{9})', digits)
        if not match:
            raise forms.ValidationError('Enter a 10-digit Indian mobile number, for example 98765 43210.')
        return match.group(1)

    def clean_pincode(self):
        pincode = self.cleaned_data['pincode'].strip()
        if not re.fullmatch(r'[1-9][0-9]{5}', pincode):
            raise forms.ValidationError('Enter a 6-digit pincode, for example 400001.')
        return pincode


class ContactForm(StyledModelForm):
    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'subject', 'message']
        labels = {'subject': 'Subject (optional)'}
        widgets = {
            'name': forms.TextInput(attrs={'autocomplete': 'name'}),
            'email': forms.EmailInput(attrs={'autocomplete': 'email'}),
            'message': forms.Textarea(attrs={'rows': 6}),
        }
