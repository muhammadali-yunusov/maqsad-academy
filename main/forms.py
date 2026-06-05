from django import forms
from .models import ContactMessage


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'phone', 'subject', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': "Ismingiz"}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': "Email"}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': "+998 XX XXX XX XX"}),
            'subject': forms.TextInput(attrs={'class': 'form-control', 'placeholder': "Mavzu"}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': "Xabaringiz..."}),
        }
        labels = {
            'name': "Ism",
            'email': "Email",
            'phone': "Telefon (ixtiyoriy)",
            'subject': "Mavzu",
            'message': "Xabar",
        }
