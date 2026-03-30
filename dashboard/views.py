from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.utils import timezone

from questions.models import QuestionImage


def home(request: HttpRequest) -> HttpResponse:
    if not request.user.is_authenticated:
        return render(request, "dashboard/landing.html")

    qs = QuestionImage.objects.filter(user=request.user)
    total = qs.count()

    cutoff = timezone.now() - timedelta(days=3)
    recommended = (
        qs.exclude(status=QuestionImage.STATUS_MASTERED)
        .filter(
            Q(last_reviewed_at__isnull=True) | Q(last_reviewed_at__lt=cutoff)
        )
        .order_by("last_reviewed_at")
        .select_related("user")
        .prefetch_related("tags")[:15]
    )

    by_tag = (
        qs.values("tags__id", "tags__name")
        .annotate(count=Count("id"))
        .filter(tags__id__isnull=False)
        .order_by("-count")[:10]
    )

    status_choices = dict(QuestionImage.STATUS_CHOICES)
    by_status = [
        {"status": row["status"], "label": status_choices.get(row["status"], row["status"]), "count": row["count"]}
        for row in qs.values("status").annotate(count=Count("id"))
    ]

    week_ago = timezone.now() - timedelta(days=7)
    reviewed_last_7 = qs.filter(last_reviewed_at__gte=week_ago).count()

    context = {
        "total_questions": total,
        "recommended_questions": recommended,
        "by_tag": by_tag,
        "by_status": by_status,
        "reviewed_last_7": reviewed_last_7,
    }
    return render(request, "dashboard/home.html", context)
