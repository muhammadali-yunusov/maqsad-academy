from django.urls import path
from main.views.pages import landing, faq, contact, search
from main.views.dashboard import dashboard
from main.views.courses import course_list, course_detail, lesson_detail
from main.views.diagnostic import diagnostic_test, submit_diagnostic, diagnostic_results
from main.views.quiz import quiz_view, learning_path_view
from main.views.mentor import mentor_view, new_session, achievements_view, notifications_view
from main.views.leaderboard import leaderboard

urlpatterns = [
    path('', landing, name='landing'),
    path('faq/', faq, name='faq'),
    path('contact/', contact, name='contact'),
    path('search/', search, name='search'),

    path('dashboard/', dashboard, name='dashboard'),
    path('leaderboard/', leaderboard, name='leaderboard'),

    path('courses/', course_list, name='course_list'),
    path('courses/<slug:slug>/', course_detail, name='course_detail'),
    path('lessons/<int:lesson_id>/', lesson_detail, name='lesson_detail'),

    path('diagnostic/', diagnostic_test, name='diagnostic_test'),
    path('diagnostic/submit/', submit_diagnostic, name='submit_diagnostic'),
    path('diagnostic/results/', diagnostic_results, name='diagnostic_results'),
    path('diagnostic/results/<int:result_id>/', diagnostic_results, name='diagnostic_results_detail'),

    path('quiz/<int:quiz_id>/', quiz_view, name='quiz'),
    path('learning-path/', learning_path_view, name='learning_path'),

    path('mentor/', mentor_view, name='mentor'),
    path('mentor/new/', new_session, name='new_session'),
    path('achievements/', achievements_view, name='achievements'),
    path('notifications/', notifications_view, name='notifications'),
]
