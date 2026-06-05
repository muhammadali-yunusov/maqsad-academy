from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


# ── Subjects ──────────────────────────────────────────────────────────────────

class Subject(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    icon = models.CharField(max_length=10, default='📚')
    color = models.CharField(max_length=20, default='indigo')
    description = models.TextField(blank=True)
    order = models.IntegerField(default=0)
    is_mandatory = models.BooleanField(default=False)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.name


# ── Course Hierarchy ──────────────────────────────────────────────────────────

class Course(models.Model):
    DIFFICULTY_CHOICES = [
        ('beginner', "Boshlang'ich"),
        ('intermediate', "O'rta"),
        ('advanced', 'Yuqori'),
    ]
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='courses')
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    thumbnail_emoji = models.CharField(max_length=10, default='📚')
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES, default='beginner')
    estimated_hours = models.IntegerField(default=10)
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['subject', 'order']

    def __str__(self):
        return self.title

    def get_total_lessons(self):
        return Lesson.objects.filter(module__course=self).count()

    def get_completion_for_user(self, user):
        if not user.is_authenticated:
            return 0
        total = self.get_total_lessons()
        if not total:
            return 0
        done = UserProgress.objects.filter(
            user=user, lesson__module__course=self, completed=True
        ).count()
        return round(done / total * 100)


class Module(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='modules')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['course', 'order']

    def __str__(self):
        return f"{self.course.title} — {self.title}"


class Lesson(models.Model):
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='lessons')
    title = models.CharField(max_length=200)
    description = models.TextField()
    youtube_url = models.CharField(max_length=300, blank=True)
    duration = models.IntegerField(default=30, help_text='Minutes')
    content = models.TextField(blank=True)
    objectives = models.TextField(blank=True, help_text='One per line')
    order = models.IntegerField(default=0)
    is_free = models.BooleanField(default=True)

    class Meta:
        ordering = ['module', 'order']

    def __str__(self):
        return self.title

    def get_embed_url(self):
        if not self.youtube_url:
            return ''
        url = self.youtube_url
        if 'youtu.be/' in url:
            vid = url.split('youtu.be/')[-1].split('?')[0]
        elif 'v=' in url:
            vid = url.split('v=')[-1].split('&')[0]
        else:
            vid = url
        return f'https://www.youtube.com/embed/{vid}'

    def get_objectives_list(self):
        return [o.strip() for o in self.objectives.split('\n') if o.strip()]

    def get_next(self):
        return Lesson.objects.filter(
            module=self.module, order__gt=self.order
        ).first() or Lesson.objects.filter(
            module__course=self.module.course,
            module__order__gt=self.module.order
        ).first()

    def get_prev(self):
        return Lesson.objects.filter(
            module=self.module, order__lt=self.order
        ).last()


# ── Quiz System ───────────────────────────────────────────────────────────────

class Quiz(models.Model):
    lesson = models.OneToOneField(Lesson, on_delete=models.CASCADE, related_name='quiz', null=True, blank=True)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    pass_score = models.IntegerField(default=60, help_text='Pass percentage')
    time_limit = models.IntegerField(null=True, blank=True, help_text='Minutes, null = no limit')

    def __str__(self):
        return self.title

    def get_question_count(self):
        return self.questions.count()


class Question(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()
    explanation = models.TextField(blank=True)
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.text[:60]


class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='choices')
    text = models.CharField(max_length=400)
    is_correct = models.BooleanField(default=False)
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order']


class QuizAttempt(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='quiz_attempts')
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='attempts')
    score = models.IntegerField(default=0)
    total = models.IntegerField(default=0)
    percent = models.IntegerField(default=0)
    passed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-completed_at']

    def __str__(self):
        return f"{self.user.username} — {self.quiz.title} — {self.percent}%"


class QuizAnswer(models.Model):
    attempt = models.ForeignKey(QuizAttempt, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_choice = models.ForeignKey(Choice, on_delete=models.SET_NULL, null=True, blank=True)
    is_correct = models.BooleanField(default=False)


# ── Diagnostic System ─────────────────────────────────────────────────────────

class DiagnosticQuestion(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='diag_questions')
    text = models.TextField()
    topic = models.CharField(max_length=100, blank=True)
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['subject', 'order']

    def __str__(self):
        return self.text[:60]


class DiagnosticChoice(models.Model):
    question = models.ForeignKey(DiagnosticQuestion, on_delete=models.CASCADE, related_name='choices')
    text = models.CharField(max_length=400)
    is_correct = models.BooleanField(default=False)
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order']


class DiagnosticResult(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='diagnostic_results')
    total_percent = models.IntegerField(default=0)
    dtm_score = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} — {self.dtm_score}/189"

    def get_level(self):
        if self.total_percent >= 70:
            return 'advanced'
        elif self.total_percent >= 40:
            return 'intermediate'
        return 'beginner'


class DiagnosticSubjectResult(models.Model):
    result = models.ForeignKey(DiagnosticResult, on_delete=models.CASCADE, related_name='subject_results')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    correct = models.IntegerField(default=0)
    total = models.IntegerField(default=0)
    percent = models.IntegerField(default=0)

    def get_label(self):
        if self.percent >= 70:
            return ('Kuchli', 'success', '✅')
        elif self.percent >= 40:
            return ("O'rta", 'warning', '⚠️')
        return ('Zaif', 'danger', '❌')


# ── Learning Path ─────────────────────────────────────────────────────────────

class LearningPath(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='learning_paths')
    diagnostic_result = models.ForeignKey(DiagnosticResult, on_delete=models.CASCADE, null=True, blank=True)
    title = models.CharField(max_length=200, default="Shaxsiy O'quv Rejam")
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username}'s path"

    def get_progress(self):
        total = self.steps.count()
        if not total:
            return 0
        done = self.steps.filter(is_completed=True).count()
        return round(done / total * 100)

    def get_completed_count(self):
        return self.steps.filter(is_completed=True).count()

    def get_next_step(self):
        return self.steps.filter(is_completed=False, is_locked=False).order_by('order').first()


class LearningPathStep(models.Model):
    path = models.ForeignKey(LearningPath, on_delete=models.CASCADE, related_name='steps')
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE)
    day = models.IntegerField(default=1)
    order = models.IntegerField(default=0)
    is_completed = models.BooleanField(default=False)
    is_locked = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['order']

    def get_state(self):
        if self.is_completed:
            return 'completed'
        if self.is_locked:
            return 'locked'
        return 'active'


# ── User Progress ─────────────────────────────────────────────────────────────

class UserProgress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='progress')
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='progress')
    completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    watch_time = models.IntegerField(default=0, help_text='Seconds')

    class Meta:
        unique_together = ['user', 'lesson']

    def __str__(self):
        return f"{self.user.username} — {self.lesson.title}"


# ── Achievements ──────────────────────────────────────────────────────────────

class Achievement(models.Model):
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=200)
    icon = models.CharField(max_length=10, default='🏆')
    condition_key = models.CharField(max_length=50, unique=True)
    points = models.IntegerField(default=10)
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.name


class UserAchievement(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='earned_achievements')
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE)
    earned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'achievement']
        ordering = ['-earned_at']

    def __str__(self):
        return f"{self.user.username} — {self.achievement.name}"


# ── AI Mentor Chat ────────────────────────────────────────────────────────────

class ChatSession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chat_sessions')
    title = models.CharField(max_length=100, default='Yangi suhbat')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.user.username} — {self.title}"

    def get_last_message(self):
        return self.messages.last()


class ChatMessage(models.Model):
    ROLE_CHOICES = [('user', 'User'), ('mentor', 'Mentor')]
    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"[{self.role}] {self.content[:50]}"


# ── Notifications ─────────────────────────────────────────────────────────────

class Notification(models.Model):
    TYPE_CHOICES = [
        ('lesson', 'Dars'), ('quiz', 'Quiz'), ('achievement', 'Yutuq'),
        ('system', 'Tizim'), ('reminder', 'Eslatma'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='system')
    title = models.CharField(max_length=200)
    message = models.TextField()
    url = models.CharField(max_length=200, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} — {self.title}"


# ── Public Pages ──────────────────────────────────────────────────────────────

class FAQ(models.Model):
    question = models.CharField(max_length=300)
    answer = models.TextField()
    category = models.CharField(max_length=50, default='general')
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.question[:60]


class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    subject = models.CharField(max_length=200, blank=True)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} — {self.email}"
