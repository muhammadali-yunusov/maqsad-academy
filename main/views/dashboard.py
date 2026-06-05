from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from main.models import (
    DiagnosticResult, LearningPath, UserProgress, Notification,
    Lesson, Course, UserAchievement
)
from main.services.recommendation import get_recommended_lessons, get_dashboard_stats


@login_required
def dashboard(request):
    user = request.user
    profile = user.profile
    stats = get_dashboard_stats(user)

    last_result = DiagnosticResult.objects.filter(user=user).first()
    active_path = LearningPath.objects.filter(user=user, is_active=True).prefetch_related(
        'steps__lesson__module__course__subject'
    ).first()

    recent_lessons = UserProgress.objects.filter(
        user=user, completed=True
    ).select_related('lesson__module__course__subject').order_by('-completed_at')[:5]

    recommended = get_recommended_lessons(user, limit=3)
    notifications = Notification.objects.filter(user=user, is_read=False)[:5]
    recent_achievements = UserAchievement.objects.filter(user=user).select_related('achievement')[:4]

    # Weekly progress: last 7 days
    from django.utils import timezone
    from datetime import timedelta
    weekly = []
    today = timezone.now().date()
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        count = UserProgress.objects.filter(
            user=user, completed=True, completed_at__date=day
        ).count()
        weekly.append({'day': day.strftime('%a'), 'count': count})

    return render(request, 'dashboard/index.html', {
        'profile': profile,
        'stats': stats,
        'last_result': last_result,
        'active_path': active_path,
        'recent_lessons': recent_lessons,
        'recommended': recommended,
        'notifications': notifications,
        'recent_achievements': recent_achievements,
        'weekly': weekly,
        'diagnostic_done': profile.diagnostic_done,
    })
