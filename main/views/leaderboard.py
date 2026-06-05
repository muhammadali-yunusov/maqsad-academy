from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from main.models import UserProgress, QuizAttempt, UserAchievement, DiagnosticResult


@login_required
def leaderboard(request):
    users = User.objects.filter(
        is_active=True, is_staff=False
    ).select_related('profile')

    rankings = []
    for user in users:
        if not hasattr(user, 'profile'):
            continue

        lessons       = UserProgress.objects.filter(user=user, completed=True).count()
        passed_quizzes = QuizAttempt.objects.filter(user=user, passed=True).count()
        total_quizzes  = QuizAttempt.objects.filter(user=user).count()
        achievements   = UserAchievement.objects.filter(user=user).count()
        streak         = user.profile.current_streak

        last_result = DiagnosticResult.objects.filter(user=user).order_by('-created_at').first()
        dtm = last_result.dtm_score if last_result else 0

        score = (
            lessons        * 10 +
            passed_quizzes * 8  +
            achievements   * 15 +
            streak         * 3  +
            dtm            // 5
        )

        rankings.append({
            'user':          user,
            'profile':       user.profile,
            'score':         score,
            'lessons':       lessons,
            'quizzes':       total_quizzes,
            'passed_quizzes': passed_quizzes,
            'achievements':  achievements,
            'streak':        streak,
            'dtm':           dtm,
            'is_me':         user == request.user,
        })

    rankings.sort(key=lambda x: x['score'], reverse=True)
    for i, r in enumerate(rankings):
        r['rank'] = i + 1

    my_rank = next((r for r in rankings if r['is_me']), None)

    return render(request, 'leaderboard/index.html', {
        'rankings': rankings[:50],
        'my_rank':  my_rank,
        'total_users': len(rankings),
    })
