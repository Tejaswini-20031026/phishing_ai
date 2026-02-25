"""
Forms for URL submission and prediction.
"""

from django import forms
import re
from urllib.parse import urlparse


class URLValidationForm(forms.Form):
    """Form for URL input with validation."""
    
    url = forms.URLField(
        label='Enter URL to Check',
        max_length=2048,
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'https://example.com',
            'id': 'urlInput'
        }),
        error_messages={
            'invalid': 'Please enter a valid URL (must start with http:// or https://)',
            'required': 'URL is required',
        }
    )
    
    def clean_url(self):
        """Additional URL validation."""
        url = self.cleaned_data['url']
        
        # Remove whitespace
        url = url.strip()
        
        # Check minimum length
        if len(url) < 8:
            raise forms.ValidationError('URL is too short')
        
        # Check maximum length
        if len(url) > 2048:
            raise forms.ValidationError('URL is too long')
        
        # Validate URL format
        try:
            parsed = urlparse(url)
            if not parsed.scheme or not parsed.netloc:
                raise forms.ValidationError('Invalid URL format')
        except Exception:
            raise forms.ValidationError('Invalid URL format')
        
        return url
