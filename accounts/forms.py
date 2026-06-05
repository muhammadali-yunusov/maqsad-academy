from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm
from .models import UserProfile


class RegisterForm(forms.Form):
    full_name = forms.CharField(
        max_length=200, label="To'liq ism",
        widget=forms.TextInput(attrs={
            'placeholder': "Ism va familiya",
            'class': 'form-control form-control-lg',
            'autocomplete': 'name',
        })
    )
    username = forms.CharField(
        max_length=150, label="Foydalanuvchi nomi",
        widget=forms.TextInput(attrs={
            'placeholder': "username",
            'class': 'form-control form-control-lg',
            'autocomplete': 'username',
        })
    )
    email = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(attrs={
            'placeholder': "email@example.com",
            'class': 'form-control form-control-lg',
            'autocomplete': 'email',
        })
    )
    password = forms.CharField(
        label="Parol",
        widget=forms.PasswordInput(attrs={
            'placeholder': "Parol (min 8 belgi)",
            'class': 'form-control form-control-lg',
            'id': 'id_password',
            'autocomplete': 'new-password',
        })
    )
    password2 = forms.CharField(
        label="Parolni tasdiqlang",
        widget=forms.PasswordInput(attrs={
            'placeholder': "Parolni takrorlang",
            'class': 'form-control form-control-lg',
            'id': 'id_password2',
            'autocomplete': 'new-password',
        })
    )

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Bu foydalanuvchi nomi band. Boshqasini tanlang.")
        return username

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Bu email allaqachon ro'yxatdan o'tgan.")
        return email

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('password')
        p2 = cleaned.get('password2')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError("Parollar mos kelmadi.")
        if p1 and len(p1) < 8:
            raise forms.ValidationError("Parol kamida 8 ta belgi bo'lishi kerak.")
        return cleaned

    def save(self):
        data = self.cleaned_data
        names = data['full_name'].split(' ', 1)
        user = User.objects.create_user(
            username=data['username'],
            email=data['email'],
            password=data['password'],
            first_name=names[0],
            last_name=names[1] if len(names) > 1 else '',
        )
        user.profile.full_name = data['full_name']
        user.profile.save()
        return user


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Foydalanuvchi nomi",
        widget=forms.TextInput(attrs={
            'placeholder': "username",
            'class': 'form-control form-control-lg',
            'autofocus': True,
            'autocomplete': 'username',
        })
    )
    password = forms.CharField(
        label="Parol",
        widget=forms.PasswordInput(attrs={
            'placeholder': "Parol",
            'class': 'form-control form-control-lg',
            'id': 'id_login_password',
            'autocomplete': 'current-password',
        })
    )
    remember_me = forms.BooleanField(
        required=False,
        label="Meni eslab qol (30 kun)",
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input', 'id': 'id_remember'})
    )


class ProfileEditForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['full_name', 'phone', 'grade', 'target_university', 'target_score', 'bio']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': "To'liq ism"}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': "+998 XX XXX XX XX"}),
            'grade': forms.Select(attrs={'class': 'form-select'}),
            'target_university': forms.TextInput(attrs={'class': 'form-control', 'placeholder': "Maqsad universitetingiz"}),
            'target_score': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': "0-189", 'min': 0, 'max': 189}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': "O'zingiz haqingizda..."}),
        }
        labels = {
            'full_name': "To'liq ism",
            'phone': "Telefon",
            'grade': "Sinf",
            'target_university': "Maqsad universitet",
            'target_score': "Maqsad ball (189 dan)",
            'bio': "Qisqa ma'lumot",
        }
