from main.models import Achievement, UserAchievement, Notification


ACHIEVEMENT_KEYS = {
    'first_login': "Birinchi kirish",
    'first_lesson': "Birinchi dars",
    'first_quiz': "Birinchi quiz",
    'first_test': "Birinchi test",
    'quiz_master': "Quiz ustasi",
    'streak_3': "3 kunlik seriya",
    'streak_7': "7 kunlik seriya",
    'lessons_5': "5 dars",
    'lessons_10': "10 dars",
    'perfect_score': "Mukammal ball",
}


def check_achievement(user, key):
    """Award achievement if not already earned. Returns True if newly earned."""
    try:
        ach = Achievement.objects.get(condition_key=key)
    except Achievement.DoesNotExist:
        return False

    _, created = UserAchievement.objects.get_or_create(user=user, achievement=ach)
    if created:
        Notification.objects.create(
            user=user,
            type='achievement',
            title=f"Yangi yutuq: {ach.name}!",
            message=ach.description,
            url='/achievements/',
        )
    return created


def check_lesson_achievements(user):
    from main.models import UserProgress
    count = UserProgress.objects.filter(user=user, completed=True).count()
    check_achievement(user, 'first_lesson')
    if count >= 5:
        check_achievement(user, 'lessons_5')
    if count >= 10:
        check_achievement(user, 'lessons_10')


def check_quiz_achievements(user, percent):
    check_achievement(user, 'first_quiz')
    if percent == 100:
        check_achievement(user, 'perfect_score')
        check_achievement(user, 'quiz_master')
