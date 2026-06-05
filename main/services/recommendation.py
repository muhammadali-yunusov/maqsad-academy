from main.models import (
    DiagnosticResult, LearningPath, LearningPathStep, Lesson, Subject
)


def generate_learning_path(user, diagnostic_result: DiagnosticResult) -> LearningPath:
    """Generate a personalized 14-day learning path based on diagnostic results."""
    # Deactivate old paths
    LearningPath.objects.filter(user=user, is_active=True).update(is_active=False)

    path = LearningPath.objects.create(
        user=user,
        diagnostic_result=diagnostic_result,
        title="Shaxsiy 14 Kunlik O'quv Rejam",
        is_active=True,
    )

    subject_results = diagnostic_result.subject_results.select_related('subject').order_by('percent')

    all_steps = []
    order = 1

    for sr in subject_results:
        # Weak subjects get more lessons
        if sr.percent < 40:
            limit = 5
        elif sr.percent < 70:
            limit = 3
        else:
            limit = 1

        lessons = Lesson.objects.filter(
            module__course__subject=sr.subject
        ).order_by('module__course__order', 'module__order', 'order')[:limit]

        for i, lesson in enumerate(lessons):
            all_steps.append(LearningPathStep(
                path=path,
                lesson=lesson,
                day=order,
                order=order,
                is_completed=False,
                is_locked=(order > 1),
            ))
            order += 1

    if all_steps:
        all_steps[0].is_locked = False
        LearningPathStep.objects.bulk_create(all_steps)

    return path


def get_recommended_lessons(user, limit=3):
    """Get recommended lessons for user based on weak subjects."""
    from main.models import UserProgress
    completed_ids = UserProgress.objects.filter(user=user, completed=True).values_list('lesson_id', flat=True)

    results = DiagnosticResult.objects.filter(user=user).first()
    if results:
        weak_subjects = results.subject_results.filter(percent__lt=60).values_list('subject_id', flat=True)
        lessons = Lesson.objects.filter(
            module__course__subject__in=weak_subjects
        ).exclude(id__in=completed_ids).select_related('module__course__subject')[:limit]
        if lessons.exists():
            return lessons

    return Lesson.objects.exclude(id__in=completed_ids).select_related('module__course__subject')[:limit]


def get_dashboard_stats(user):
    from main.models import UserProgress, QuizAttempt, UserAchievement
    completed_lessons = UserProgress.objects.filter(user=user, completed=True).count()
    quiz_attempts = QuizAttempt.objects.filter(user=user).count()
    quiz_pass_rate = 0
    if quiz_attempts:
        passed = QuizAttempt.objects.filter(user=user, passed=True).count()
        quiz_pass_rate = round(passed / quiz_attempts * 100)
    achievements = UserAchievement.objects.filter(user=user).count()

    last_result = DiagnosticResult.objects.filter(user=user).first()
    dtm_score = last_result.dtm_score if last_result else 0

    return {
        'completed_lessons': completed_lessons,
        'quiz_attempts': quiz_attempts,
        'quiz_pass_rate': quiz_pass_rate,
        'achievements': achievements,
        'dtm_score': dtm_score,
        'streak': getattr(user.profile, 'current_streak', 0),
    }
