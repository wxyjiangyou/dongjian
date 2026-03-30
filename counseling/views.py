from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import render
from django.utils import timezone

from .models import CounselingSession, Message
from .services import generate_reply


def _get_or_create_today_session(user):
    today = timezone.now().date()
    session = (
        CounselingSession.objects.filter(user=user, started_at__date=today)
        .order_by("-started_at")
        .first()
    )
    if session is None:
        session = CounselingSession.objects.create(user=user)
    return session


@login_required
def chat_view(request: HttpRequest) -> HttpResponse:
    session = _get_or_create_today_session(request.user)

    if request.method == "POST":
        content = (request.POST.get("content") or "").strip()
        if not content:
            if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                return JsonResponse({"reply": "请先输入一些内容再发送哦。"}, status=400)
            messages = list(session.messages.all().order_by("created_at"))
            return render(request, "counseling/chat.html", {"session": session, "messages": messages})

        Message.objects.create(session=session, sender=Message.SENDER_USER, content=content)
        reply_text, mood_label = generate_reply(request.user, content)
        if mood_label and not session.mood_label:
            session.mood_label = mood_label
            session.save(update_fields=["mood_label"])
        Message.objects.create(
            session=session,
            sender=Message.SENDER_ASSISTANT,
            content=reply_text,
        )

        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return JsonResponse({"reply": reply_text})
        messages = list(session.messages.all().order_by("created_at"))
        return render(request, "counseling/chat.html", {"session": session, "messages": messages})

    messages = list(session.messages.all().order_by("created_at"))
    return render(request, "counseling/chat.html", {"session": session, "messages": messages})
