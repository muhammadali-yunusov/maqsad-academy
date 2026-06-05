from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from main.models import (
    Subject, Course, Module, Lesson, UserProgress, LearningPathStep
)
from main.services.achievement import check_lesson_achievements


@login_required
def course_list(request):
    subject_filter = request.GET.get('subject', '')
    subjects = Subject.objects.prefetch_related('courses').all()
    courses = Course.objects.filter(is_active=True).select_related('subject').prefetch_related('modules__lessons')

    if subject_filter:
        courses = courses.filter(subject__slug=subject_filter)

    courses_data = []
    for course in courses:
        courses_data.append({
            'course': course,
            'completion': course.get_completion_for_user(request.user),
            'total_lessons': course.get_total_lessons(),
        })

    return render(request, 'courses/list.html', {
        'courses_data': courses_data,
        'subjects': subjects,
        'subject_filter': subject_filter,
    })


@login_required
def course_detail(request, slug):
    course = get_object_or_404(Course, slug=slug, is_active=True)
    modules = course.modules.prefetch_related('lessons').all()
    completed_ids = set(
        UserProgress.objects.filter(user=request.user, completed=True)
        .values_list('lesson_id', flat=True)
    )

    modules_data = []
    for module in modules:
        lessons_data = []
        for lesson in module.lessons.all():
            lessons_data.append({
                'lesson': lesson,
                'is_completed': lesson.id in completed_ids,
            })
        module_done = all(l['is_completed'] for l in lessons_data)
        modules_data.append({
            'module': module,
            'lessons': lessons_data,
            'is_completed': module_done,
        })

    completion = course.get_completion_for_user(request.user)
    return render(request, 'courses/detail.html', {
        'course': course,
        'modules_data': modules_data,
        'completion': completion,
    })


@login_required
def lesson_detail(request, lesson_id):
    lesson = get_object_or_404(
        Lesson.objects.select_related('module__course__subject'),
        id=lesson_id
    )
    progress, created = UserProgress.objects.get_or_create(user=request.user, lesson=lesson)

    just_completed = False
    course_completed = False
    if request.method == 'POST' and request.POST.get('action') == 'complete':
        if not progress.completed:
            progress.completed = True
            progress.completed_at = timezone.now()
            progress.save()
            check_lesson_achievements(request.user)
            just_completed = True
            # Unlock next step in learning path
            step = LearningPathStep.objects.filter(
                path__user=request.user, path__is_active=True, lesson=lesson
            ).first()
            if step:
                step.is_completed = True
                step.completed_at = timezone.now()
                step.save()
                next_step = LearningPathStep.objects.filter(
                    path=step.path, order=step.order + 1
                ).first()
                if next_step:
                    next_step.is_locked = False
                    next_step.save()
            # Check if entire course is done
            course = lesson.module.course
            if course.get_completion_for_user(request.user) == 100:
                course_completed = True

    has_quiz = hasattr(lesson, 'quiz')
    return render(request, 'lessons/detail.html', {
        'lesson': lesson,
        'progress': progress,
        'embed_url': lesson.get_embed_url(),
        'objectives': lesson.get_objectives_list(),
        'next_lesson': lesson.get_next(),
        'prev_lesson': lesson.get_prev(),
        'has_quiz': has_quiz,
        'just_completed': just_completed,
        'course_completed': course_completed,
    })
