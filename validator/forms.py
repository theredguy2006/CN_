"""
Django form for address input.
Simple form with a single text field for IP/MAC address input.
"""

from django import forms

class AddressValidationForm(forms.Form):
    """
    Form for IP/MAC address validation.
    Contains a single text input field for address entry.
    """
    address = forms.CharField(
        label='IP or MAC Address',
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Enter IPv4, IPv6, or MAC address...',
            'autofocus': True,
        }),
        help_text='Examples: 192.168.1.1, 2001:0db8:85a3::, AA:BB:CC:DD:EE:FF'
    )