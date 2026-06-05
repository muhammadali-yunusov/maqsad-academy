from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from main.models import FAQ, ContactMessage, Course, Lesson
from main import forms as main_forms


def landing(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    faqs = FAQ.objects.filter(is_active=True)[:6]
    return render(request, 'pages/landing.html', {'faqs': faqs})


def faq(request):
    faqs = FAQ.objects.filter(is_active=True)
    return render(request, 'pages/faq.html', {'faqs': faqs})


def contact(request):
    if request.method == 'POST':
        form = main_forms.ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Xabaringiz qabul qilindi! Tez orada javob beramiz.")
            return redirect('contact')
    else:
        form = main_forms.ContactForm()
    return render(request, 'pages/contact.html', {'form': form})


@login_required
def search(request):
    q = request.GET.get('q', '').strip()
    courses, lessons = [], []
    if q:
        courses = Course.objects.filter(
            Q(title__icontains=q) | Q(description__icontains=q),
            is_active=True
        ).select_related('subject')[:12]
        lessons = Lesson.objects.filter(
            Q(title__icontains=q) | Q(description__icontains=q)
        ).select_related('module__course__subject')[:12]
    return render(request, 'search.html', {
        'q': q,
        'courses': courses,
        'lessons': lessons,
        'total': len(courses) + len(lessons),
    })


def error_404(request, exception=None):
    return render(request, '404.html', status=404)


def error_500(request):
    return render(request, '500.html', status=500)
