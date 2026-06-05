from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import UserProfile


class ProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'
    fields = ['full_name', 'phone', 'grade', 'target_university', 'target_score', 'level', 'current_streak', 'diagnostic_done']


class CustomUserAdmin(UserAdmin):
    inlines = [ProfileInline]
    list_display = ['username', 'email', 'get_full_name', 'is_staff', 'date_joined']


admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'full_name', 'grade', 'level', 'current_streak', 'diagnostic_done', 'created_at']
    list_filter = ['grade', 'level', 'diagnostic_done']
    search_fields = ['user__username', 'full_name', 'email']
