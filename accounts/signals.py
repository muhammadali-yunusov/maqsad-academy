from django.db.models.signals import post_save
from django.contrib.auth.signals import user_logged_in
from django.contrib.auth.models import User
from django.dispatch import receiver
from django.utils import timezone
from .models import UserProfile


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance, full_name=instance.get_full_name())


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()


@receiver(user_logged_in)
def update_streak_on_login(sender, request, user, **kwargs):
    """Update daily streak when user logs in."""
    try:
        profile = user.profile
        today = timezone.now().date()

        if profile.last_activity:
            delta = (today - profile.last_activity).days
            if delta == 1:
                profile.current_streak += 1
                if profile.current_streak > profile.longest_streak:
                    profile.longest_streak = profile.current_streak
            elif delta > 1:
                profile.current_streak = 1
            # delta == 0: already logged in today, no change
        else:
            profile.current_streak = 1

        profile.last_activity = today
        profile.save(update_fields=['current_streak', 'longest_streak', 'last_activity'])

        # Check streak achievements
        from main.services.achievement import check_achievement
        if profile.current_streak >= 3:
            check_achievement(user, 'streak_3')
        if profile.current_streak >= 7:
            check_achievement(user, 'streak_7')

    except Exception:
        pass
