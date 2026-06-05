from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    LEVEL_CHOICES = [
        ('beginner', "Boshlang'ich"),
        ('intermediate', "O'rta"),
        ('advanced', 'Yuqori'),
    ]
    GRADE_CHOICES = [
        ('9', '9-sinf'),
        ('10', '10-sinf'),
        ('11', '11-sinf'),
        ('graduate', 'Bitiruvchi'),
        ('other', 'Boshqa'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    full_name = models.CharField(max_length=200, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    grade = models.CharField(max_length=20, choices=GRADE_CHOICES, default='11')
    target_university = models.CharField(max_length=200, blank=True)
    target_score = models.IntegerField(null=True, blank=True)
    bio = models.TextField(blank=True)
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default='beginner')
    current_streak = models.IntegerField(default=0)
    longest_streak = models.IntegerField(default=0)
    total_study_time = models.IntegerField(default=0, help_text='Minutes')
    last_activity = models.DateField(null=True, blank=True)
    diagnostic_done = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_display_name()}'s profile"

    def get_display_name(self):
        return self.full_name or self.user.username

    def get_initials(self):
        name = self.get_display_name()
        parts = name.split()
        if len(parts) >= 2:
            return f"{parts[0][0]}{parts[1][0]}".upper()
        return name[:2].upper()

    def get_level_display_uz(self):
        return dict(self.LEVEL_CHOICES).get(self.level, "Boshlang'ich")
