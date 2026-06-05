from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Subject, Course, Module, Lesson, Quiz, Question, Choice,
    QuizAttempt, DiagnosticQuestion, DiagnosticChoice, DiagnosticResult,
    DiagnosticSubjectResult, LearningPath, LearningPathStep, UserProgress,
    Achievement, UserAchievement, ChatSession, ChatMessage,
    Notification, FAQ, ContactMessage,
)

admin.site.site_header = "Maqsad Academy Admin"
admin.site.site_title = "Maqsad Academy"
admin.site.index_title = "Boshqaruv Paneli"


# ── Subject & Course ──────────────────────────────────────────────────────────

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon', 'slug', 'order']
    prepopulated_fields = {'slug': ('name',)}


class ModuleInline(admin.TabularInline):
    model = Module
    extra = 1
    fields = ['title', 'order']


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['title', 'subject', 'difficulty', 'estimated_hours', 'is_active', 'order']
    list_filter = ['subject', 'difficulty', 'is_active']
    search_fields = ['title']
    prepopulated_fields = {'slug': ('title',)}
    inlines = [ModuleInline]


class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 1
    fields = ['title', 'duration', 'order']


@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ['title', 'course', 'order']
    list_filter = ['course__subject']
    inlines = [LessonInline]


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ['title', 'get_subject', 'get_course', 'duration', 'order']
    list_filter = ['module__course__subject', 'module__course']
    search_fields = ['title']

    def get_subject(self, obj):
        return obj.module.course.subject.name
    get_subject.short_description = 'Fan'

    def get_course(self, obj):
        return obj.module.course.title
    get_course.short_description = 'Kurs'


# ── Quiz ──────────────────────────────────────────────────────────────────────

class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 4


class QuestionInline(admin.StackedInline):
    model = Question
    extra = 1


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ['title', 'get_lesson', 'pass_score', 'get_question_count']
    inlines = [QuestionInline]

    def get_lesson(self, obj):
        return obj.lesson.title if obj.lesson else '—'
    get_lesson.short_description = 'Dars'


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['text', 'quiz', 'order']
    inlines = [ChoiceInline]


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ['user', 'quiz', 'score', 'total', 'percent', 'passed', 'completed_at']
    list_filter = ['passed', 'quiz']
    search_fields = ['user__username']


# ── Diagnostic ────────────────────────────────────────────────────────────────

class DiagChoiceInline(admin.TabularInline):
    model = DiagnosticChoice
    extra = 4


@admin.register(DiagnosticQuestion)
class DiagnosticQuestionAdmin(admin.ModelAdmin):
    list_display = ['text', 'subject', 'order']
    list_filter = ['subject']
    inlines = [DiagChoiceInline]


@admin.register(DiagnosticResult)
class DiagnosticResultAdmin(admin.ModelAdmin):
    list_display = ['user', 'total_percent', 'dtm_score', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username']


# ── Learning Path ─────────────────────────────────────────────────────────────

class StepInline(admin.TabularInline):
    model = LearningPathStep
    extra = 0
    fields = ['lesson', 'day', 'order', 'is_completed', 'is_locked']


@admin.register(LearningPath)
class LearningPathAdmin(admin.ModelAdmin):
    list_display = ['user', 'title', 'get_progress', 'is_active', 'created_at']
    inlines = [StepInline]

    def get_progress(self, obj):
        return f"{obj.get_progress()}%"
    get_progress.short_description = 'Progress'


# ── Achievements ──────────────────────────────────────────────────────────────

@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = ['icon', 'name', 'condition_key', 'points', 'order']


@admin.register(UserAchievement)
class UserAchievementAdmin(admin.ModelAdmin):
    list_display = ['user', 'achievement', 'earned_at']
    list_filter = ['achievement']


# ── Notifications ─────────────────────────────────────────────────────────────

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'title', 'type', 'is_read', 'created_at']
    list_filter = ['type', 'is_read']
    actions = ['mark_as_read']

    def mark_as_read(self, request, queryset):
        queryset.update(is_read=True)
    mark_as_read.short_description = "O'qilgan deb belgilash"


# ── FAQ & Contact ─────────────────────────────────────────────────────────────

@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ['question', 'category', 'order', 'is_active']
    list_filter = ['category', 'is_active']


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'subject', 'is_read', 'created_at']
    list_filter = ['is_read']
    readonly_fields = ['name', 'email', 'phone', 'subject', 'message', 'created_at']

    def save_model(self, request, obj, form, change):
        obj.is_read = True
        super().save_model(request, obj, form, change)


# ── Chat ──────────────────────────────────────────────────────────────────────

@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    list_display = ['user', 'title', 'updated_at']
