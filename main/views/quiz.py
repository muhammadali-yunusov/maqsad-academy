from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from main.models import Quiz, QuizAttempt, QuizAnswer, Choice
from main.services.achievement import check_quiz_achievements


@login_required
def quiz_view(request, quiz_id):
    quiz = get_object_or_404(Quiz.objects.prefetch_related('questions__choices'), id=quiz_id)
    questions = quiz.questions.all()
    past_attempts = QuizAttempt.objects.filter(user=request.user, quiz=quiz).order_by('-completed_at')[:3]

    if request.method == 'POST':
        score = 0
        total = questions.count()
        answers_data = []

        attempt = QuizAttempt.objects.create(
            user=request.user, quiz=quiz,
            score=0, total=total, percent=0, passed=False,
        )

        for q in questions:
            chosen_id = request.POST.get(f'q_{q.id}')
            correct_choice = q.choices.filter(is_correct=True).first()
            selected = None
            if chosen_id:
                try:
                    selected = q.choices.get(id=int(chosen_id))
                except Choice.DoesNotExist:
                    pass
            is_correct = bool(selected and selected.is_correct)
            if is_correct:
                score += 1

            QuizAnswer.objects.create(
                attempt=attempt, question=q,
                selected_choice=selected, is_correct=is_correct,
            )

            # Pass ALL choices so template can color each one
            choices_data = []
            for c in q.choices.order_by('order'):
                state = 'neutral'
                if c.is_correct:
                    state = 'correct'
                elif selected and c.id == selected.id:
                    state = 'wrong'   # selected but incorrect
                choices_data.append({
                    'text': c.text,
                    'state': state,   # 'correct' | 'wrong' | 'neutral'
                })

            answers_data.append({
                'text': q.text,
                'explanation': q.explanation,
                'choices': choices_data,
                'is_correct': is_correct,
                'selected_text': selected.text if selected else None,
            })

        percent = round(score / total * 100) if total else 0
        passed = percent >= quiz.pass_score
        attempt.score = score
        attempt.percent = percent
        attempt.passed = passed
        attempt.save()

        check_quiz_achievements(request.user, percent)

        return render(request, 'quiz/result.html', {
            'quiz': quiz,
            'attempt': attempt,
            'answers': answers_data,
            'score': score,
            'total': total,
            'percent': percent,
            'passed': passed,
        })

    return render(request, 'quiz/quiz.html', {
        'quiz': quiz,
        'questions': questions,
        'past_attempts': past_attempts,
    })


@login_required
def learning_path_view(request):
    from main.models import LearningPath
    path = LearningPath.objects.filter(
        user=request.user, is_active=True
    ).prefetch_related('steps__lesson__module__course__subject').first()

    if not path:
        return redirect('diagnostic_test')

    steps = path.steps.all()
    return render(request, 'learning_path/path.html', {'path': path, 'steps': steps})
