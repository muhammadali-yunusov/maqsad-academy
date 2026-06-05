import json
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from .models import Subject, Lesson, Question, Choice, QuizQuestion, QuizChoice, Achievement


# ─── Landing ───────────────────────────────────────────────────────────────────

def landing(request):
    return render(request, 'landing.html')


# ─── Diagnostic Test ──────────────────────────────────────────────────────────

def diagnostic(request):
    subjects = Subject.objects.prefetch_related('questions__choices').all()
    questions_data = []
    for subject in subjects:
        for q in subject.questions.filter(is_diagnostic=True).order_by('order'):
            questions_data.append({
                'id': q.id,
                'text': q.text,
                'subject_name': subject.name,
                'subject_icon': subject.icon,
                'subject_color': subject.color,
                'choices': [{'id': c.id, 'text': c.text} for c in q.choices.all()],
            })
    return render(request, 'diagnostic.html', {
        'questions': questions_data,
        'total': len(questions_data),
    })


def submit_diagnostic(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Invalid'}, status=400)

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Bad JSON'}, status=400)

    answers = data.get('answers', {})
    subjects = Subject.objects.prefetch_related('questions__choices').all()
    scores = {}

    for subject in subjects:
        qs = subject.questions.filter(is_diagnostic=True)
        correct = 0
        total = qs.count()
        for q in qs:
            chosen_id = answers.get(str(q.id))
            if chosen_id:
                try:
                    choice = q.choices.get(id=int(chosen_id))
                    if choice.is_correct:
                        correct += 1
                except (Choice.DoesNotExist, ValueError):
                    pass
        percent = round(correct / total * 100) if total else 0
        scores[str(subject.id)] = {
            'name': subject.name,
            'icon': subject.icon,
            'color': subject.color,
            'correct': correct,
            'total': total,
            'percent': percent,
            'is_mandatory': getattr(subject, 'is_mandatory', False),
        }

    request.session['diagnostic_scores'] = scores
    request.session['diagnostic_done'] = True
    request.session.modified = True

    _check_achievement(request, 'first_test')

    return JsonResponse({'success': True, 'redirect': '/results/'})


# ─── Results ──────────────────────────────────────────────────────────────────

def results(request):
    scores = request.session.get('diagnostic_scores')
    if not scores:
        return redirect('diagnostic')

    scores_list = list(scores.values())
    scores_list.sort(key=lambda x: x['percent'], reverse=True)

    strong = [s for s in scores_list if s['percent'] >= 70]
    average = [s for s in scores_list if 40 <= s['percent'] < 70]
    weak = [s for s in scores_list if s['percent'] < 40]

    total_percent = sum(s['percent'] for s in scores_list) / len(scores_list) if scores_list else 0
    # Compute DTM based only on mandatory (asosiy) subjects if available
    # Apply coefficient for mandatory subjects (1.1 per requirement) but cap at 100%
    COEFF = 1.1
    mandatory_list = [s for s in scores_list if s.get('is_mandatory')]
    if mandatory_list:
        mand_correct = sum(s.get('correct', 0) for s in mandatory_list)
        mand_total = sum(s.get('total', 0) for s in mandatory_list)
        mandatory_percent = round(mand_correct / mand_total * 100) if mand_total else 0
    else:
        mandatory_percent = round(total_percent)
    weighted_percent = min(100, round(mandatory_percent * COEFF))
    dtm_score = round(189 * weighted_percent / 100)

    weakest = min(scores_list, key=lambda x: x['percent']) if scores_list else None
    study_plan = _study_plan(weakest['name'] if weakest else 'Matematika')

    return render(request, 'results.html', {
        'scores': scores_list,
        'strong': strong,
        'average': average,
        'weak': weak,
        'dtm_score': dtm_score,
        'total_percent': round(total_percent),
        'weakest': weakest,
        'study_plan': study_plan,
    })


def _study_plan(subject_name):
    plans = {
        'Matematika': [
            "Algebraik ifodalar va tenglamalar", "Kvadrat tenglamalar",
            "Funksiyalar va grafiklari", "Trigonometriya asoslari",
            "Logarifm va ko'rsatkichli funksiyalar", "Geometriya: uchburchaklar",
            "Geometriya: to'rtburchaklar", "Koordinatalar va vektorlar",
            "Ehtimollik nazariyasi", "Kombinatorika", "Progressiyalar",
            "Arifmetik amallar va kasrlar", "Amaliy masalalar", "Yakuniy takrorlash",
        ],
        'Tarix': [
            "Qadimgi O'zbekiston davlatlari", "Arab bosqini va islom madaniyati",
            "Somoniylar davri", "Chingizxon va mo'g'ul bosqini",
            "Temuriylar davri va madaniyat", "Shayboniylar sulolasi",
            "Rossiya mustamlakachiligi", "Jadidchilik harakati",
            "Sovet davri", "Mustaqillik", "O'zbekiston Respublikasi",
            "Jahon tarixi: Qadimgi tsivilizatsiyalar", "Yangi va eng yangi davr", "Yakuniy takrorlash",
        ],
        "Ona Tili": [
            "Fonetika va imlo", "So'z tarkibi va yasalishi",
            "Ot va uning grammatik belgilari", "Sifat va uning turlari",
            "Fe'l va uning turlari", "Ravish, undov va modal so'zlar",
            "Ko'makchi va bog'lovchilar", "Gap bo'laklari",
            "Qo'shma gaplar", "Tinish belgilari",
            "Matn va uslub", "Adabiy me'yorlar",
            "Amaliy yozuv", "Yakuniy takrorlash",
        ],
    }
    topics = plans.get(subject_name, plans['Matematika'])
    return [{'day': i + 1, 'topic': topic} for i, topic in enumerate(topics)]


# ─── Lessons ──────────────────────────────────────────────────────────────────

def lessons(request):
    subject_id = request.GET.get('subject', '')
    subjects = Subject.objects.all()
    completed = request.session.get('completed_lessons', [])

    if subject_id:
        lessons_qs = Lesson.objects.filter(subject_id=subject_id).select_related('subject')
    else:
        lessons_qs = Lesson.objects.select_related('subject').all()

    lessons_list = [
        {'obj': lesson, 'is_completed': lesson.id in completed}
        for lesson in lessons_qs
    ]

    return render(request, 'lessons.html', {
        'lessons': lessons_list,
        'subjects': subjects,
        'subject_filter': subject_id,
    })


def lesson_detail(request, lesson_id):
    lesson = get_object_or_404(Lesson, id=lesson_id)
    completed = request.session.get('completed_lessons', [])
    if lesson_id not in completed:
        completed.append(lesson_id)
        request.session['completed_lessons'] = completed
        request.session.modified = True
        _check_achievement(request, 'first_lesson')

    return render(request, 'lesson_detail.html', {
        'lesson': lesson,
        'embed_url': lesson.get_youtube_embed(),
        'objectives': lesson.get_objectives_list(),
        'has_quiz': lesson.quiz_questions.exists(),
    })


# ─── Quiz ─────────────────────────────────────────────────────────────────────

def quiz(request, lesson_id):
    lesson = get_object_or_404(Lesson, id=lesson_id)
    questions = QuizQuestion.objects.filter(lesson=lesson).prefetch_related('choices')

    if request.method == 'POST':
        score = 0
        total = questions.count()
        results_data = []

        for q in questions:
            chosen_id = request.POST.get(f'q_{q.id}')
            correct = q.choices.filter(is_correct=True).first()
            selected = None
            if chosen_id:
                try:
                    selected = q.choices.get(id=int(chosen_id))
                except (QuizChoice.DoesNotExist, ValueError):
                    pass
            is_correct = bool(selected and selected.is_correct)
            if is_correct:
                score += 1
            results_data.append({
                'text': q.text,
                'selected': selected.text if selected else 'Javob berilmagan',
                'correct': correct.text if correct else '',
                'is_correct': is_correct,
                'all_choices': list(q.choices.values('id', 'text', 'is_correct')),
                'selected_id': int(chosen_id) if chosen_id else None,
            })

        quiz_scores = request.session.get('quiz_scores', {})
        quiz_scores[str(lesson_id)] = {'score': score, 'total': total}
        request.session['quiz_scores'] = quiz_scores
        request.session.modified = True

        _check_achievement(request, 'first_quiz')
        if score == total and total > 0:
            _check_achievement(request, 'quiz_master')

        percent = round(score / total * 100) if total else 0
        return render(request, 'quiz.html', {
            'lesson': lesson,
            'submitted': True,
            'score': score,
            'total': total,
            'percent': percent,
            'results': results_data,
        })

    return render(request, 'quiz.html', {
        'lesson': lesson,
        'questions': questions,
        'submitted': False,
    })


# ─── AI Mentor ────────────────────────────────────────────────────────────────

def mentor(request):
    chat_history = request.session.get('chat_history', [])

    if request.method == 'POST':
        message = request.POST.get('message', '').strip()
        if message:
            chat_history.append({'role': 'user', 'message': message})
            response = _mentor_response(message)
            chat_history.append({'role': 'mentor', 'message': response})
            request.session['chat_history'] = chat_history[-40:]
            request.session.modified = True

            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'response': response})

    return render(request, 'mentor.html', {'chat_history': chat_history})


def _mentor_response(msg):
    m = msg.lower()

    pairs = [
        (['kasr', 'fraksiya'],
         "Kasr — butunning bir qismini ifodalovchi son. Masalan, 1/2 yarimni, 1/4 to'rtdan birni anglatadi. "
         "Kasrlarni qo'shishda maxrajlarni tenglashtiramiz: 1/3 + 1/6 = 2/6 + 1/6 = 3/6 = 1/2. "
         "Qaysi qism tushunarsiz bo'ldi?"),
        (['algebra', 'tenglama', "noma'lum"],
         "Algebra — noma'lum miqdorlarni harflar bilan ifodalash usuli. "
         "Tenglama yechish: 2x + 5 = 15 → ikki tomondan 5 ayiramiz → 2x = 10 → x = 5. "
         "Murakkabrok misol kerakmi?"),
        (['kvadrat'],
         "Kvadrat tenglama: ax² + bx + c = 0. "
         "Diskriminant: D = b² - 4ac. D > 0 → ikki yechim; D = 0 → bir yechim; D < 0 → yechim yo'q. "
         "x = (-b ± √D) / 2a. Misol: x² - 5x + 6 = 0 → D = 1 → x = 3 yoki x = 2."),
        (['geometriya', 'uchburchak', 'doira', 'yuza', 'perimetr'],
         "Geometriya formulalar: "
         "Uchburchak yuzasi = (asos × balandlik)/2. "
         "Kvadrat: yuza = a², perimetr = 4a. "
         "To'g'ri to'rtburchak: yuza = a×b, perimetr = 2(a+b). "
         "Doira: yuza = πr², uzunlik = 2πr."),
        (['temuriy', 'amir temur', 'timur'],
         "Amir Temur (1336–1405) — buyuk sarkarda. 1370-yilda Movarounnahr taxtini egalladi, "
         "Samarqandni poytaxt qildi. Uning davrida Bibixonim, Go'ri Amir, Shoh-i Zinda qurildi. "
         "Ulug'bek uning nabirasi bo'lgan."),
        (['somoniy'],
         "Somoniylar (819–999) — O'rta Osiyodagi birinchi mustaqil o'zbek davlati, Buxoro poytaxt. "
         "Bu davrda Ibn Sino, Abu Rayxon Beruniy, Rudakiy yashagan."),
        (['jadid', 'behbudiy'],
         "Jadidchilik — XIX asr oxirida paydo bo'lgan ma'rifatparvarlik harakati. "
         "Behbudiy, Avloniy, Munavvar Qori yangi usuldagi maktablar ochganlar."),
        (['mustaqillik', '1991'],
         "O'zbekiston 1991-yil 31-avgustda mustaqillikka erishdi. "
         "Islom Karimov birinchi prezident. 1992-yilda Konstitutsiya qabul qilindi."),
        (['ot', 'sifat', "fe'l", 'ravish', 'turkum'],
         "So'z turkumlari: Ot (kitob, uy) — narsa nomi; Sifat (katta, qizil) — belgi; "
         "Fe'l (bormoq, o'qimoq) — harakat; Ravish (tez, yaxshi) — harakat belgisi."),
        (['imlo', 'grammatika', 'tinish'],
         "Imlo qoidalari: katta harf — gap boshi, ism, joy nomi. "
         "Tinish: nuqta (.), vergul (,), so'roq (?), undov (!). "
         "Bo'g'inga ko'chirish — bo'g'in chegarasidan."),
        (['dtm', 'imtihon', 'tayyorgarlik'],
         "DTM tayyorgarlik: har kuni 3–4 soat o'qing, zaif fanlaringizga ko'proq vaqt ajrating, "
         "o'tgan yilgi testlarni yeching, xatolarni tahlil qiling. Qaysi fan qiyin?"),
        (['salom', 'assalom'],
         "Assalomu alaykum! Men Maqsad Academy AI Mentoriman. "
         "Matematika, Tarix yoki Ona tili bo'yicha savol bering — yordam beraman!"),
        (['rahmat', 'tashakkur', 'tushundim'],
         "Marhamat! Boshqa savollaringiz bo'lsa, bemalol so'rang. Muvaffaqiyatlar!"),
        (['qiyin', 'tushunmad', 'tushuntirib'],
         "Albatta tushuntiraman! Qaysi mavzu, nimasi qiyin — aniq ayting, sodda misol bilan qadam-baqadam aytaman."),
    ]

    for keywords, response in pairs:
        if any(kw in m for kw in keywords):
            return response

    fallbacks = [
        f"Savol uchun rahmat! Matematika, Tarix yoki Ona tili bo'yicha aniqroq mavzu ayting.",
        "Keling, bu mavzuni birga o'rganamiz! Qaysi fandan boshlaymiz?",
        "Ajoyib savol! Aniq mavzu nomini ayting va men qadam-baqadam tushuntiraman.",
    ]
    return fallbacks[hash(msg) % len(fallbacks)]


# ─── Profile ──────────────────────────────────────────────────────────────────

def profile(request):
    completed_lessons = request.session.get('completed_lessons', [])
    quiz_scores = request.session.get('quiz_scores', {})
    achievements_keys = request.session.get('achievements', [])
    diagnostic_scores = request.session.get('diagnostic_scores', {})

    avg_quiz = 0
    if quiz_scores:
        avg_quiz = round(sum(v['score'] / v['total'] * 100 for v in quiz_scores.values()) / len(quiz_scores))

    total_percent = 0
    dtm_score = 0
    level = "Boshlang'ich"
    if diagnostic_scores:
        sl = list(diagnostic_scores.values())
        total_percent = round(sum(s['percent'] for s in sl) / len(sl))
        dtm_score = round(189 * total_percent / 100)
        if total_percent >= 70:
            level = "Yuqori"
        elif total_percent >= 40:
            level = "O'rta"

    all_achievements = Achievement.objects.all()

    return render(request, 'profile.html', {
        'stats': {
            'completed_lessons': len(completed_lessons),
            'completed_quizzes': len(quiz_scores),
            'avg_quiz': avg_quiz,
            'dtm_score': dtm_score,
            'level': level,
            'total_percent': total_percent,
        },
        'all_achievements': all_achievements,
        'earned_keys': achievements_keys,
    })


def reset_session(request):
    request.session.flush()
    return redirect('landing')


# ─── Helper ───────────────────────────────────────────────────────────────────

def _check_achievement(request, key):
    achievements = request.session.get('achievements', [])
    if key not in achievements:
        achievements.append(key)
        request.session['achievements'] = achievements
        request.session.modified = True
