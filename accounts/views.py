from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import RegisterForm, LoginForm, ProfileEditForm
from main.services.achievement import check_achievement


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        request.session.set_expiry(0)  # Expires when browser closes (register = not remembered)
        check_achievement(user, 'first_login')
        messages.success(request, "Xush kelibsiz! Diagnostik testni boshlaylik.")
        return redirect('diagnostic_test')
    return render(request, 'auth/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = LoginForm(request, request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        # Remember me
        if form.cleaned_data.get('remember_me'):
            request.session.set_expiry(60 * 60 * 24 * 30)  # 30 days
        else:
            request.session.set_expiry(0)  # Browser close
        next_url = request.GET.get('next') or 'dashboard'
        return redirect(next_url)
    return render(request, 'auth/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('landing')


@login_required
def profile_view(request):
    profile = request.user.profile
    form = ProfileEditForm(request.POST or None, instance=profile)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Profil muvaffaqiyatli yangilandi!")
        return redirect('profile')
    return render(request, 'profile/profile.html', {'form': form, 'profile': profile})


@login_required
def settings_view(request):
    profile = request.user.profile
    form = ProfileEditForm(request.POST or None, instance=profile)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Sozlamalar saqlandi!")
        return redirect('settings')
    return render(request, 'profile/settings.html', {'form': form})
