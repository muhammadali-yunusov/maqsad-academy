import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from main.models import (
    Subject, DiagnosticQuestion, DiagnosticChoice,
    DiagnosticResult, DiagnosticSubjectResult, LearningPath
)
from main.services.recommendation import generate_learning_path
from main.services.achievement import check_achievement


@login_required
def diagnostic_test(request):
    subjects = Subject.objects.prefetch_related('diag_questions__choices').all()
    questions_data = []
    for subject in subjects:
        for q in subject.diag_questions.order_by('order'):
            questions_data.append({
                'id': q.id,
                'text': q.text,
                'subject_name': subject.name,
                'subject_icon': subject.icon,
                'subject_color': subject.color,
                'subject_slug': subject.slug,
                'choices': [{'id': c.id, 'text': c.text} for c in q.choices.all()],
            })
    return render(request, 'diagnostic/test.html', {
        'questions': questions_data,
        'total': len(questions_data),
    })


@login_required
def submit_diagnostic(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

    answers = data.get('answers', {})
    subjects = Subject.objects.prefetch_related('diag_questions__choices').order_by('order').all()

    result = DiagnosticResult.objects.create(user=request.user, total_percent=0, dtm_score=0)
    subject_results = []
    total_correct = 0
    total_questions = 0
    mandatory_correct = 0
    mandatory_questions = 0

    # Also build per-question detail for session storage
    question_results = []

    for subject in subjects:
        qs = subject.diag_questions.order_by('order').prefetch_related('choices')
        correct_count = 0
        total = qs.count()

        for q in qs:
            chosen_id = answers.get(str(q.id))
            correct_choice = q.choices.filter(is_correct=True).first()
            chosen_choice = None
            if chosen_id:
                try:
                    chosen_choice = q.choices.get(id=int(chosen_id))
                except (DiagnosticChoice.DoesNotExist, ValueError):
                    pass

            is_correct = bool(chosen_choice and chosen_choice.is_correct)
            if is_correct:
                correct_count += 1

            # Build choice states for display
            choices_data = []
            for c in q.choices.order_by('order'):
                if c.is_correct:
                    state = 'correct'
                elif chosen_choice and c.id == chosen_choice.id:
                    state = 'wrong'
                else:
                    state = 'neutral'
                choices_data.append({'text': c.text, 'state': state})

            question_results.append({
                'text': q.text,
                'subject_name': subject.name,
                'subject_icon': subject.icon,
                'is_correct': is_correct,
                'choices': choices_data,
                'answered': chosen_choice is not None,
            })

        percent = round(correct_count / total * 100) if total else 0
        subject_results.append(DiagnosticSubjectResult(
            result=result, subject=subject,
            correct=correct_count, total=total, percent=percent,
        ))
        total_correct += correct_count
        total_questions += total
        if subject.is_mandatory:
            mandatory_correct += correct_count
            mandatory_questions += total

    DiagnosticSubjectResult.objects.bulk_create(subject_results)
    total_percent = round(total_correct / total_questions * 100) if total_questions else 0
    # DTM faqat majburiy fanlar (asosiy fanlar) bo'yicha hisoblanadi
    if mandatory_questions > 0:
        mandatory_percent = round(mandatory_correct / mandatory_questions * 100)
    else:
        mandatory_percent = total_percent  # majburiy fan belgilanmagan bo'lsa umumiy ishlatiladi
    # Apply coefficient for mandatory subjects (1.1 per requirement) and cap at 100%
    COEFF = 1.1
    weighted_percent = min(100, round(mandatory_percent * COEFF))
    dtm_score = round(189 * weighted_percent / 100)
    result.total_percent = total_percent
    result.dtm_score = dtm_score
    result.save()

    # Store per-question results in session for results page
    request.session[f'diag_qresults_{result.id}'] = question_results

    # Update profile
    profile = request.user.profile
    profile.diagnostic_done = True
    if total_percent >= 70:
        profile.level = 'advanced'
    elif total_percent >= 40:
        profile.level = 'intermediate'
    else:
        profile.level = 'beginner'
    profile.save()

    generate_learning_path(request.user, result)
    check_achievement(request.user, 'first_test')

    return JsonResponse({'success': True, 'redirect': f'/diagnostic/results/{result.id}/'})


@login_required
def diagnostic_results(request, result_id=None):
    if result_id:
        result = get_object_or_404(DiagnosticResult, id=result_id, user=request.user)
    else:
        result = DiagnosticResult.objects.filter(user=request.user).first()
        if not result:
            return redirect('diagnostic_test')

    subject_results = result.subject_results.select_related('subject').order_by('-percent')
    active_path = LearningPath.objects.filter(user=request.user, is_active=True).first()

    # Majburiy fanlar foizi (DTM progress bar uchun)
    mandatory_srs = [sr for sr in subject_results if sr.subject.is_mandatory]
    if mandatory_srs:
        mand_c = sum(sr.correct for sr in mandatory_srs)
        mand_t = sum(sr.total for sr in mandatory_srs)
        mandatory_percent = round(mand_c / mand_t * 100) if mand_t else 0
    else:
        mandatory_percent = result.total_percent

    study_topics = {
        'matematika': [
            "Algebraik ifodalar", "Kvadrat tenglamalar", "Funksiyalar",
            "Trigonometriya", "Logarifm", "Geometriya: uchburchaklar",
            "Geometriya: to'rtburchaklar", "Koordinatalar", "Ehtimollik",
            "Kombinatorika", "Progressiyalar", "Kasrlar", "Amaliy masalalar", "Takrorlash",
        ],
        'tarix': [
            "Qadimgi O'zbekiston", "Arab bosqini", "Somoniylar",
            "Mo'g'ul bosqini", "Temuriylar", "Shayboniylar",
            "Rossiya mustamlakachiligi", "Jadidchilik", "Sovet davri",
            "Mustaqillik", "O'zbekiston Respublikasi", "Jahon tarixi: Qadimgi",
            "Yangi davr", "Takrorlash",
        ],
        'ona-tili': [
            "Fonetika", "So'z tarkibi", "Ot", "Sifat", "Fe'l",
            "Ravish", "Ko'makchi", "Gap bo'laklari", "Qo'shma gaplar",
            "Tinish belgilari", "Matn uslubi", "Adabiy me'yor",
            "Amaliy yozuv", "Takrorlash",
        ],
    }

    weakest = result.subject_results.order_by('percent').first()
    topics = []
    if weakest:
        topics = study_topics.get(weakest.subject.slug, list(study_topics.values())[0])

    study_plan = [{'day': i + 1, 'topic': t} for i, t in enumerate(topics)]
    all_results = DiagnosticResult.objects.filter(user=request.user).order_by('-created_at')[:5]

    # Load per-question results from session (only available right after submission)
    question_results = request.session.get(f'diag_qresults_{result.id}', [])

    return render(request, 'diagnostic/results.html', {
        'result': result,
        'subject_results': subject_results,
        'study_plan': study_plan,
        'weakest': weakest,
        'active_path': active_path,
        'all_results': all_results,
        'question_results': question_results,
        'mandatory_percent': mandatory_percent,
    })
