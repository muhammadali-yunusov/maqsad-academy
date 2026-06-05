from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from main.models import (
    Subject, Course, Module, Lesson, Quiz, Question, Choice,
    DiagnosticQuestion, DiagnosticChoice, DiagnosticResult, DiagnosticSubjectResult,
    Achievement, FAQ, UserProgress, QuizAttempt, UserAchievement,
    LearningPath, LearningPathStep, ChatSession, ChatMessage,
)


class Command(BaseCommand):
    help = "Maqsad Academy namunali ma'lumotlarini yuklaydi"

    def handle(self, *args, **kwargs):
        self.stdout.write("Eski ma'lumotlar o'chirilmoqda...")
        self._clean()
        self.stdout.write("Achievements...")
        self._achievements()
        self.stdout.write("FAQs...")
        self._faqs()
        self.stdout.write("Subjects, Courses, Modules, Lessons...")
        self._subjects_and_courses()
        self.stdout.write("Admin user...")
        self._admin()
        self.stdout.write("Demo user with pre-filled data...")
        self._demo_user()
        self.stdout.write(self.style.SUCCESS("OK - Barcha ma'lumotlar muvaffaqiyatli yuklandi!"))

    def _clean(self):
        for M in [FAQ, Achievement, Choice, Question, Quiz, Lesson, Module, Course,
                  DiagnosticChoice, DiagnosticQuestion, Subject]:
            M.objects.all().delete()

    def _achievements(self):
        data = [
            ("first_login",   "Birinchi kirish",   "👋", "Platformaga birinchi marta kirdingiz!",      5,  1),
            ("first_test",    "Birinchi test",     "🏆", "Diagnostik testni muvaffaqiyatli yechdingiz!", 20, 2),
            ("first_lesson",  "Birinchi dars",     "📖", "Birinchi darsni yakunladingiz!",             15, 3),
            ("first_quiz",    "Birinchi quiz",     "✅", "Birinchi quizni yechdingiz!",               15, 4),
            ("perfect_score", "Mukammal ball",     "🌟", "Quizda 100% to'pladingiz!",                 30, 5),
            ("quiz_master",   "Quiz Ustasi",       "🎯", "Quizda mukammal natija qo'lga kirtildi!",   30, 6),
            ("lessons_5",     "5 Dars",            "📚", "5 ta darsni yakunladingiz!",               25, 7),
            ("lessons_10",    "10 Dars",           "🔥", "10 ta darsni yakunladingiz!",              50, 8),
            ("streak_3",      "3 Kun Seriyasi",    "⚡", "3 kun ketma-ket o'qidingiz!",             20, 9),
            ("streak_7",      "7 Kun Seriyasi",    "💎", "7 kun ketma-ket o'qidingiz!",             50, 10),
        ]
        for key, name, icon, desc, pts, order in data:
            Achievement.objects.create(
                condition_key=key, name=name, icon=icon, description=desc, points=pts, order=order,
            )

    def _faqs(self):
        faqs = [
            ("Maqsad Academy nima?", "Maqsad Academy — AI yordamida DTM va universitetga kirish imtihonlariga tayyorlaydigan interaktiv o'quv platformasi.", "general", 1),
            ("Platformadan foydalanish pullikmi?", "Asosiy imkoniyatlar bepul! Barcha kurslar, diagnostik test, AI mentor va quizlar bepul taqdim etiladi.", "pricing", 2),
            ("Diagnostik test nima?", "Diagnostik test 15 ta savoldan iborat bo'lib, sizning bilim darajangizni aniqlab beradi va zaif tomonlaringizni ko'rsatadi.", "features", 3),
            ("AI Mentor qanday ishlaydi?", "AI Mentor sizning savollaringizga darhol javob beradi. Matematika, Tarix yoki Ona tili bo'yicha istalgan savolni berishingiz mumkin.", "features", 4),
            ("O'quv rejasi qanday tuziladi?", "Diagnostik test natijangizga asosan AI avtomatik ravishda 14 kunlik shaxsiy o'quv rejasini tuzadi.", "features", 5),
            ("DTM ball taxminini qanday hisoblaydi?", "Diagnostik testdagi natijangizga asoslanib, 189 ballik shkala bo'yicha taxminiy ball hisoblanadi.", "general", 6),
        ]
        for q, a, cat, o in faqs:
            FAQ.objects.create(question=q, answer=a, category=cat, order=o)

    def _subjects_and_courses(self):
        math = Subject.objects.create(name="Matematika", slug="matematika", icon="📐", color="indigo", description="Algebra, Geometriya, Trigonometriya va boshqalar", order=1, is_mandatory=True)
        hist = Subject.objects.create(name="Tarix",      slug="tarix",      icon="📜", color="orange", description="O'zbekiston va jahon tarixi",                  order=2, is_mandatory=False)
        lang = Subject.objects.create(name="Ona Tili",   slug="ona-tili",   icon="📝", color="green",  description="O'zbek tili grammatikasi va imlo",            order=3, is_mandatory=True)

        self._diag_math(math)
        self._diag_hist(hist)
        self._diag_lang(lang)

        self._math_courses(math)
        self._hist_courses(hist)
        self._lang_courses(lang)

    # ── Diagnostic Questions ──────────────────────────────────────────────────

    def _diag_math(self, subj):
        qs = [
            ("2² + 3² = ?",               [("13", True), ("9", False), ("25", False), ("4", False)]),
            ("3x + 6 = 15 → x = ?",       [("3", True),  ("2", False), ("4", False),  ("5", False)]),
            ("Asosi 8, balandlik 5 → yuza?", [("20", True), ("40", False), ("13", False), ("10", False)]),
            ("200 ning 15% ini toping.",   [("30", True), ("15", False), ("40", False), ("20", False)]),
            ("a=4, b=3 → a²−b² = ?",      [("7", True),  ("1", False), ("25", False), ("12", False)]),
        ]
        self._bulk_diag(subj, qs)

    def _diag_hist(self, subj):
        qs = [
            ("Amir Temur Samarqandni qaysi yilda poytaxt qildi?",        [("1370", True), ("1380", False), ("1360", False), ("1405", False)]),
            ("Somoniylar sulolasining poytaxti?",                         [("Buxoro", True), ("Samarqand", False), ("Xiva", False), ("Toshkent", False)]),
            ("O'zbekiston mustaqillikni qaysi yil qo'lga kiritdi?",       [("1991", True), ("1990", False), ("1992", False), ("1989", False)]),
            ("Ulug'bek kim edi?",                                         [("Olim va shoh", True), ("Shoir", False), ("Sarkarda", False), ("Savdogar", False)]),
            ("Jadidchilik harakatining asosiy maqsadi?",                  [("Ma'rifat va ta'lim", True), ("Harbiy kuch", False), ("Savdo", False), ("Din", False)]),
        ]
        self._bulk_diag(subj, qs)

    def _diag_lang(self, subj):
        qs = [
            ("'Kitob' qaysi so'z turkumi?",              [("Ot", True), ("Sifat", False), ("Fe'l", False), ("Ravish", False)]),
            ("'Katta' qaysi turkum?",                    [("Sifat", True), ("Ot", False), ("Fe'l", False), ("Ko'makchi", False)]),
            ("'Bordi' fe'lining zamoni?",                [("O'tgan", True), ("Hozirgi", False), ("Kelasi", False), ("Noma'lum", False)]),
            ("'Talaba kitob o'qidi' — ega nima?",        [("Talaba", True), ("Kitob", False), ("O'qidi", False), ("Gap", False)]),
            ("'Chiroyli' so'zining ma'nodoshi?",         [("Go'zal", True), ("Xunuk", False), ("Kichik", False), ("Tez", False)]),
        ]
        self._bulk_diag(subj, qs)

    def _bulk_diag(self, subj, qs):
        for i, (text, choices) in enumerate(qs):
            q = DiagnosticQuestion.objects.create(subject=subj, text=text, order=i + 1)
            for j, (ct, is_c) in enumerate(choices):
                DiagnosticChoice.objects.create(question=q, text=ct, is_correct=is_c, order=j + 1)

    # ── Courses ───────────────────────────────────────────────────────────────

    def _math_courses(self, subj):
        c1 = Course.objects.create(subject=subj, title="Algebra va Tenglamalar", slug="algebra", thumbnail_emoji="📐", difficulty="beginner", estimated_hours=8, order=1, description="Algebraik ifodalar, tenglamalar va noma'lum miqdorlar bilan ishlash.")
        m1 = Module.objects.create(course=c1, title="Algebraik ifodalar", order=1)
        l1 = Lesson.objects.create(module=m1, title="Algebraik ifoda nima?", description="Algebraik ifodalar, o'zgaruvchilar va asosiy amallarni o'rganamiz.", youtube_url="https://www.youtube.com/watch?v=9lFCWS5HJaE", duration=35, order=1, objectives="Algebraik ifodalarni tushunish\nTenglamalarni yechish\nO'zgaruvchilar bilan ishlash")
        l2 = Lesson.objects.create(module=m1, title="Chiziqli tenglamalar", description="Bitta noma'lumli chiziqli tenglamalar va ularni yechish usullari.", youtube_url="https://www.youtube.com/watch?v=9lFCWS5HJaE", duration=40, order=2, objectives="Chiziqli tenglamalarni yechish\nMisol va masalalar")
        m2 = Module.objects.create(course=c1, title="Kvadrat tenglamalar", order=2)
        l3 = Lesson.objects.create(module=m2, title="Kvadrat tenglamalar", description="Diskriminant usuli va Viet teoremasi bilan kvadrat tenglamalarni yechish.", youtube_url="https://www.youtube.com/watch?v=2ZzuZvz33X0", duration=50, order=1, objectives="Diskriminant formulasi\nViet teoremasi\nYechimlarni topish")

        c2 = Course.objects.create(subject=subj, title="Geometriya Asoslari", slug="geometriya", thumbnail_emoji="📏", difficulty="intermediate", estimated_hours=10, order=2, description="Uchburchak, to'rtburchak, doira va Pitagor teoremasi.")
        m3 = Module.objects.create(course=c2, title="Tekislik Geometriyasi", order=1)
        l4 = Lesson.objects.create(module=m3, title="Uchburchak xossalari", description="Uchburchak turlari, perimetr va yuza formulalari.", youtube_url="https://www.youtube.com/watch?v=302eJ3TzJQU", duration=45, order=1, objectives="Uchburchak turlari\nYuza formulasi\nPitagor teoremasi")
        l5 = Lesson.objects.create(module=m3, title="To'rtburchak va doira", description="To'g'ri to'rtburchak, kvadrat va doira formulalari.", youtube_url="https://www.youtube.com/watch?v=302eJ3TzJQU", duration=40, order=2, objectives="To'rtburchak yuzasi\nDoira yuzasi\nAmaliy masalalar")

        c3 = Course.objects.create(subject=subj, title="Trigonometriya", slug="trigonometriya", thumbnail_emoji="📊", difficulty="advanced", estimated_hours=12, order=3, description="Sinus, kosinus, tangens va ularning xossalari.")
        m4 = Module.objects.create(course=c3, title="Asosiy Formulalar", order=1)
        l6 = Lesson.objects.create(module=m4, title="Trigonometrik funksiyalar", description="sin, cos, tan va ularning qiymatlari.", youtube_url="https://www.youtube.com/watch?v=9lFCWS5HJaE", duration=55, order=1, objectives="sin va cos ta'riflari\nAsosiy qiymatlar jadval\nIdentliklar")

        self._add_quizzes([l1, l2, l3, l4, l5, l6])

    def _hist_courses(self, subj):
        c1 = Course.objects.create(subject=subj, title="Temuriylar Davri", slug="temuriylar", thumbnail_emoji="🏰", difficulty="beginner", estimated_hours=6, order=1, description="Amir Temur, uning imperiyasi va madaniy yutuqlari.")
        m1 = Module.objects.create(course=c1, title="Temur va Imperiya", order=1)
        l1 = Lesson.objects.create(module=m1, title="Amir Temur kimdir?", description="Amir Temurning hayoti, davlat qurilishi va harbiy yurishlari.", youtube_url="https://www.youtube.com/watch?v=Qe8MH_j3sNo", duration=40, order=1, objectives="Temurning hayoti\nImperiya hududlari\nSamarqand poytaxt")
        l2 = Lesson.objects.create(module=m1, title="Temuriylar madaniyati", description="Me'morchilik, san'at va ilm-fan Temuriylar davrida.", youtube_url="https://www.youtube.com/watch?v=Qe8MH_j3sNo", duration=35, order=2, objectives="Me'moriy obidalar\nNavoiy va Ulug'bek\nMadaniy meros")
        m2 = Module.objects.create(course=c1, title="Jadidchilik", order=2)
        l3 = Lesson.objects.create(module=m2, title="Jadidlar harakati", description="XIX-XX asr boshlarida O'rta Osiyodagi ma'rifatparvarlik harakati.", youtube_url="https://www.youtube.com/watch?v=tbnFj33pSn0", duration=35, order=1, objectives="Jadidchilik tarixi\nBehbudiy va Avloniy\nUsuli jadid maktablar")

        c2 = Course.objects.create(subject=subj, title="Mustaqillik Davri", slug="mustaqillik", thumbnail_emoji="🇺🇿", difficulty="beginner", estimated_hours=5, order=2, description="O'zbekiston mustaqilligi va yangi davlat qurilishi.")
        m3 = Module.objects.create(course=c2, title="Mustaqillik", order=1)
        l4 = Lesson.objects.create(module=m3, title="Mustaqillik e'lon qilinishi", description="1991-yil 31-avgust va O'zbekiston mustaqilligi.", youtube_url="https://www.youtube.com/watch?v=YBtKFJOoFbA", duration=30, order=1, objectives="Mustaqillik sanasi\nBirinchi prezident\nKonstitutsiya")

        c3 = Course.objects.create(subject=subj, title="Qadimgi O'zbekiston", slug="qadimgi-ozbekiston", thumbnail_emoji="🏛️", difficulty="intermediate", estimated_hours=8, order=3, description="Somoniylar, Mo'g'ul bosqini va o'rta asrlar tarixi.")
        m4 = Module.objects.create(course=c3, title="Somoniylar va Mo'g'ullar", order=1)
        l5 = Lesson.objects.create(module=m4, title="Somoniylar davlati", description="O'rta Osiyodagi birinchi mustaqil o'zbek davlati.", youtube_url="https://www.youtube.com/watch?v=tbnFj33pSn0", duration=38, order=1, objectives="Somoniylar poytaxti\nIbn Sino va Beruniy\nMadaniy rivojlanish")
        l6 = Lesson.objects.create(module=m4, title="Mo'g'ul bosqini", description="Chingizxon va O'rta Osiyoning mo'g'ul bosqini.", youtube_url="https://www.youtube.com/watch?v=tbnFj33pSn0", duration=35, order=2, objectives="Chingizxon imperiyasi\nBosqin natijalar\nO'rta Osiyoda mo'g'ul hukmronligi")

        self._add_quizzes([l1, l2, l3, l4, l5, l6])

    def _lang_courses(self, subj):
        c1 = Course.objects.create(subject=subj, title="So'z Turkumlari", slug="soz-turkumlari", thumbnail_emoji="📚", difficulty="beginner", estimated_hours=6, order=1, description="Ot, sifat, fe'l, ravish va boshqa so'z turkumlari.")
        m1 = Module.objects.create(course=c1, title="Asosiy turkumlar", order=1)
        l1 = Lesson.objects.create(module=m1, title="Ot va sifat", description="Ot va sifatning belgilari, savollari va misollar.", youtube_url="https://www.youtube.com/watch?v=dGQvPGKKPLk", duration=40, order=1, objectives="Ot ta'rifi va savollari\nSifat turlari\nMisollar")
        l2 = Lesson.objects.create(module=m1, title="Fe'l va ravish", description="Fe'lning zamonlari va ravish turlari.", youtube_url="https://www.youtube.com/watch?v=dGQvPGKKPLk", duration=42, order=2, objectives="Fe'l zamonlari\nRavish savollari\nAmaliy mashqlar")
        m2 = Module.objects.create(course=c1, title="Gap bo'laklari", order=2)
        l3 = Lesson.objects.create(module=m2, title="Ega va kesim", description="Gapning bosh bo'laklari va ularni aniqlash usullari.", youtube_url="https://www.youtube.com/watch?v=LkATKyWOLXQ", duration=45, order=1, objectives="Ega savollari\nKesim turlari\nBosh bo'laklar")

        c2 = Course.objects.create(subject=subj, title="Imlo va Tinish Belgilari", slug="imlo", thumbnail_emoji="📌", difficulty="intermediate", estimated_hours=7, order=2, description="O'zbek tili imlo qoidalari va tinish belgilari.")
        m3 = Module.objects.create(course=c2, title="Imlo qoidalari", order=1)
        l4 = Lesson.objects.create(module=m3, title="Katta harf qoidalari", description="Katta harf qachon ishlatiladi va misollar.", youtube_url="https://www.youtube.com/watch?v=NybHckSEQBI", duration=35, order=1, objectives="Katta harf hollari\nJoy nomlari\nAmaliy mashqlar")
        l5 = Lesson.objects.create(module=m3, title="Tinish belgilari", description="Vergul, nuqta, so'roq va undov belgilarining qoidalari.", youtube_url="https://www.youtube.com/watch?v=NybHckSEQBI", duration=40, order=2, objectives="Vergul qoidalari\nQo'shma gaplarda tinish\nAmaliy misollar")

        c3 = Course.objects.create(subject=subj, title="Matn va Uslub", slug="matn-uslub", thumbnail_emoji="✍️", difficulty="advanced", estimated_hours=8, order=3, description="Matn turlari, uslub va amaliy yozuv.")
        m4 = Module.objects.create(course=c3, title="Matn ishlash", order=1)
        l6 = Lesson.objects.create(module=m4, title="Matn turlari", description="Badiiy, ilmiy, publitsistik va rasmiy uslublar.", youtube_url="https://www.youtube.com/watch?v=LkATKyWOLXQ", duration=45, order=1, objectives="Matn turlari\nUslub belgilari\nAmaliy yozuv")

        self._add_quizzes([l1, l2, l3, l4, l5, l6])

    def _add_quizzes(self, lessons):
        quiz_data = {
            0: [
                ("Algebraik ifoda nima?", [("Harflar va sonlardan iborat ifoda", True), ("Faqat raqamlar", False), ("Bo'sh ifoda", False), ("Faqat harflar", False)]),
                ("2x + 3 = 11 → x = ?", [("4", True), ("3", False), ("5", False), ("2", False)]),
                ("5(x − 2) = 15 → x = ?", [("5", True), ("3", False), ("7", False), ("4", False)]),
                ("x/4 = 3 → x = ?", [("12", True), ("7", False), ("1", False), ("3", False)]),
                ("3x = 21 → x = ?", [("7", True), ("6", False), ("8", False), ("5", False)]),
            ],
            1: [
                ("Chiziqli tenglama nechinchi darajali?", [("Birinchi", True), ("Ikkinchi", False), ("Nolchi", False), ("Uchinchi", False)]),
                ("4x − 8 = 0 → x = ?", [("2", True), ("4", False), ("8", False), ("1", False)]),
                ("x + 15 = 30 → x = ?", [("15", True), ("45", False), ("30", False), ("10", False)]),
                ("2x + 4 = 10 → x = ?", [("3", True), ("2", False), ("5", False), ("7", False)]),
                ("Tenglamani yechish nima?", [("Noma'lumni topish", True), ("Hisoblash", False), ("Grafik chizish", False), ("Ko'paytirish", False)]),
            ],
            2: [
                ("Diskriminant formulasi?", [("D = b² − 4ac", True), ("D = b + 4ac", False), ("D = 2b − ac", False), ("D = b² + ac", False)]),
                ("x² − 5x + 6 = 0 yechimlari?", [("x=2, x=3", True), ("x=1, x=6", False), ("x=−2, x=−3", False), ("x=5", False)]),
                ("D < 0 bo'lsa nechta yechim?", [("Yechim yo'q", True), ("Bitta", False), ("Ikkita", False), ("Cheksiz", False)]),
                ("x² = 9 yeching.", [("x=±3", True), ("x=9", False), ("x=3", False), ("x=81", False)]),
                ("Viet teoremasi: x₁+x₂=?", [("−b/a", True), ("b/a", False), ("c/a", False), ("−c/a", False)]),
            ],
            3: [
                ("Doira yuzasi formulasi?", [("πr²", True), ("2πr", False), ("πd", False), ("r²", False)]),
                ("Kvadrat perimetri?", [("4a", True), ("a²", False), ("2a", False), ("a+4", False)]),
                ("Pitagor: a²+b²=?", [("c²", True), ("c", False), ("2c", False), ("a+b", False)]),
                ("Uchburchak yuzasi?", [("(asos×balandlik)/2", True), ("asos×balandlik", False), ("a+b+c", False), ("a²", False)]),
                ("To'g'ri burchakli uchb. (3,4,?)", [("5", True), ("6", False), ("7", False), ("8", False)]),
            ],
            4: [
                ("To'g'ri to'rtburchak yuzasi?", [("a×b", True), ("2(a+b)", False), ("a+b", False), ("a²", False)]),
                ("Doira aylanasining uzunligi?", [("2πr", True), ("πr²", False), ("πr", False), ("r²", False)]),
                ("Kvadrat yuzasi: a=5 → ?", [("25", True), ("20", False), ("10", False), ("50", False)]),
                ("To'g'ri to'rtburchak perimetri?", [("2(a+b)", True), ("a×b", False), ("a+b", False), ("4a", False)]),
                ("Doira diametri = 2r yoki?", [("2r", True), ("r/2", False), ("r²", False), ("πr", False)]),
            ],
            5: [
                ("sin(90°) = ?", [("1", True), ("0", False), ("0.5", False), ("√2/2", False)]),
                ("cos(0°) = ?", [("1", True), ("0", False), ("−1", False), ("0.5", False)]),
                ("sin²α + cos²α = ?", [("1", True), ("0", False), ("2", False), ("sinα×cosα", False)]),
                ("tan α = ?", [("sin α / cos α", True), ("cos α / sin α", False), ("1/sin α", False), ("sin α × cos α", False)]),
                ("sin(30°) = ?", [("1/2", True), ("√3/2", False), ("1", False), ("√2/2", False)]),
            ],
        }

        for i, lesson in enumerate(lessons):
            data = quiz_data.get(i, quiz_data[0])
            quiz = Quiz.objects.create(lesson=lesson, title=f"{lesson.title} — Quiz", pass_score=60)
            for j, (qt, choices) in enumerate(data):
                q = Question.objects.create(quiz=quiz, text=qt, order=j + 1)
                for k, (ct, is_c) in enumerate(choices):
                    Choice.objects.create(question=q, text=ct, is_correct=is_c, order=k + 1)

    def _admin(self):
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@maqsad.uz', 'admin123')
            self.stdout.write("Admin: admin / admin123")

    def _demo_user(self):
        # Create or get demo user
        demo, created = User.objects.get_or_create(
            username='demo',
            defaults={'email': 'demo@maqsad.uz', 'first_name': 'Demo', 'last_name': 'Talaba'}
        )
        if created:
            demo.set_password('demo12345')
            demo.save()

        profile = demo.profile
        profile.full_name = "Demo Talaba"
        profile.grade = '11'
        profile.target_university = "Toshkent Davlat Texnika Universiteti"
        profile.target_score = 150
        profile.level = 'intermediate'
        profile.current_streak = 5
        profile.longest_streak = 7
        profile.diagnostic_done = True
        profile.last_activity = timezone.now().date()
        profile.total_study_time = 240
        profile.save()

        # Diagnostic result
        subjects = Subject.objects.all()
        diag = DiagnosticResult.objects.create(user=demo, total_percent=65, dtm_score=123)
        percents = {'matematika': 58, 'tarix': 42, 'ona-tili': 80}
        for subj in subjects:
            p = percents.get(subj.slug, 60)
            DiagnosticSubjectResult.objects.create(
                result=diag, subject=subj,
                correct=round(5 * p / 100), total=5, percent=p,
            )

        # Complete first 6 lessons
        lessons = list(Lesson.objects.all()[:6])
        now = timezone.now()
        for i, lesson in enumerate(lessons):
            UserProgress.objects.get_or_create(
                user=demo, lesson=lesson,
                defaults={'completed': True, 'completed_at': now - timedelta(days=6 - i)}
            )

        # Quiz attempts
        quizzes = Quiz.objects.all()[:4]
        scores = [4, 3, 5, 4]
        for i, quiz in enumerate(quizzes):
            total = quiz.get_question_count()
            score = min(scores[i], total)
            pct = round(score / total * 100) if total else 0
            QuizAttempt.objects.get_or_create(
                user=demo, quiz=quiz,
                defaults={
                    'score': score, 'total': total,
                    'percent': pct, 'passed': pct >= quiz.pass_score,
                    'completed_at': now - timedelta(days=4 - i),
                }
            )

        # Achievements
        ach_keys = ['first_login', 'first_test', 'first_lesson', 'first_quiz', 'streak_3']
        for key in ach_keys:
            try:
                ach = Achievement.objects.get(condition_key=key)
                UserAchievement.objects.get_or_create(user=demo, achievement=ach)
            except Achievement.DoesNotExist:
                pass

        # Learning path
        path = LearningPath.objects.filter(user=demo, is_active=True).first()
        if not path:
            from main.services.recommendation import generate_learning_path
            generate_learning_path(demo, diag)

        # Chat history
        session, _ = ChatSession.objects.get_or_create(
            user=demo, defaults={'title': 'Kasrlar haqida savol'}
        )
        if not session.messages.exists():
            ChatMessage.objects.create(session=session, role='user', content='Kasrlarni tushuntirib bering')
            ChatMessage.objects.create(session=session, role='mentor',
                content="Kasr — butunning bir qismini ifodalovchi son. Masalan, 1/2 yarimni, 1/4 to'rtdan birni anglatadi. "
                        "Kasrlarni qo'shishda maxrajlarni tenglashtiramiz: 1/3 + 1/6 = 2/6 + 1/6 = 3/6 = 1/2. "
                        "Qaysi qism tushunarsiz?"
            )
            ChatMessage.objects.create(session=session, role='user', content='DTMga qanday tayyorlanish kerak?')
            ChatMessage.objects.create(session=session, role='mentor',
                content="DTM tayyorgarlik: har kuni 4 soat o'qing, zaif fanlaringizga ko'proq vaqt ajrating, "
                        "o'tgan yilgi testlarni yeching, xatolarni tahlil qiling! Muvaffaqiyatlar!"
            )

        self.stdout.write("Demo user: demo / demo12345")
