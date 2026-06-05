from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.conf import settings
from main.models import ChatSession, ChatMessage
from main.services.mentor import get_response


@login_required
def mentor_view(request):
    session_id = request.GET.get('session')
    sessions = ChatSession.objects.filter(user=request.user)

    if session_id:
        session = get_object_or_404(ChatSession, id=session_id, user=request.user)
    else:
        session = sessions.first()
        if not session:
            session = ChatSession.objects.create(user=request.user)

    messages_qs = session.messages.all()

    if request.method == 'POST':
        if not settings.GEMINI_API_KEY:
            return JsonResponse({
                'error': "AI Mentor uchun GEMINI_API_KEY sozlanmagan."
            }, status=503)

        message = request.POST.get('message', '').strip()
        if not message:
            return JsonResponse({'error': "Xabar bo'sh bo'lmasligi kerak."}, status=400)
        if len(message) > 500:
            return JsonResponse({'error': "Xabar 500 belgidan oshmasligi kerak."}, status=400)

        if message:
            user_message = ChatMessage.objects.create(session=session, role='user', content=message)
            history = list(
                session.messages.exclude(id=user_message.id).order_by('created_at')
                .values_list('role', 'content')
            )
            response = get_response(message, history=history)
            ChatMessage.objects.create(session=session, role='mentor', content=response)

            # Update session title from first message
            if session.messages.count() == 2:
                session.title = message[:50]
                session.save()

            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'response': response})

    return render(request, 'mentor/chat.html', {
        'session': session,
        'sessions': sessions[:10],
        'chat_messages': messages_qs,
        'ai_available': bool(settings.GEMINI_API_KEY),
    })


@login_required
def new_session(request):
    session = ChatSession.objects.create(user=request.user)
    return JsonResponse({'session_id': session.id})


@login_required
def achievements_view(request):
    from main.models import Achievement, UserAchievement
    all_achievements = Achievement.objects.all()
    earned = UserAchievement.objects.filter(user=request.user).select_related('achievement')
    earned_ids = set(earned.values_list('achievement_id', flat=True))
    total_points = sum(ua.achievement.points for ua in earned)

    return render(request, 'achievements/list.html', {
        'all_achievements': all_achievements,
        'earned': earned,
        'earned_ids': earned_ids,
        'total_points': total_points,
    })


@login_required
def notifications_view(request):
    from main.models import Notification
    notifs = request.user.notifications.all()
    notifs.filter(is_read=False).update(is_read=True)
    return render(request, 'profile/notifications.html', {'notifications': notifs})
