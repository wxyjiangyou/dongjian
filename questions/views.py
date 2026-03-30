from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import F, Q
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from datetime import timedelta

from .forms import QuestionFilterForm, QuestionImageForm
from .models import QuestionImage
from .scheduling import update_question_for_review

@login_required
def question_list(request: HttpRequest) -> HttpResponse:
    qs = QuestionImage.objects.filter(user=request.user)
    form = QuestionFilterForm(request.GET or None)
    if form.is_valid():
        tag = form.cleaned_data.get("tag")
        status = form.cleaned_data.get("status")
        keyword = form.cleaned_data.get("q")
        if tag:
            qs = qs.filter(tags=tag)
        if status:
            qs = qs.filter(status=status)
        if keyword:
            qs = qs.filter(
                Q(description__icontains=keyword)
                | Q(analysis__icontains=keyword)
            )
    context = {
        "questions": qs.select_related("user").prefetch_related("tags"),
        "filter_form": form,
    }
    return render(request, "questions/list.html", context)


@login_required
def question_upload(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        form = QuestionImageForm(request.POST, request.FILES)
        if form.is_valid():
            question = form.save(commit=False)
            question.user = request.user
            question.save()
            form.save_m2m()
            messages.success(request, "错题已上传。")
            return redirect("questions:detail", pk=question.pk)
    else:
        form = QuestionImageForm()
    return render(request, "questions/upload.html", {"form": form})


@login_required
def question_detail(request: HttpRequest, pk: int) -> HttpResponse:
    question = get_object_or_404(
        QuestionImage.objects.select_related("user").prefetch_related("tags"),
        pk=pk,
        user=request.user,
    )
    if request.method == "POST":
        form = QuestionImageForm(request.POST, request.FILES, instance=question)
        if form.is_valid():
            old_status = question.status
            form.save()
            question.refresh_from_db()
            if question.status in (
                    QuestionImage.STATUS_LEARNING,
                    QuestionImage.STATUS_MASTERED,
            ) and old_status != question.status:
                update_question_for_review(question)
            messages.success(request, "错题信息已更新。")
            return redirect("questions:detail", pk=question.pk)
    else:
        form = QuestionImageForm(instance=question)
    return render(
        request,
        "questions/detail.html",
        {
            "question": question,
            "form": form,
        },
    )

@login_required
def question_delete(request: HttpRequest, pk: int) -> HttpResponse:
    question = get_object_or_404(QuestionImage, pk=pk, user=request.user)
    if request.method == "POST":
        question.delete()
        messages.success(request, "错题已删除。")
        return redirect("questions:list")
    return render(request, "questions/delete.html", {"question": question})

@login_required
def due_review_list(request):
    """显示今天需要复习的错题"""
    today = timezone.now()
    questions = QuestionImage.objects.filter(
        user=request.user,
        next_review_at__lte=today,
        status__in=[QuestionImage.STATUS_LEARNING, QuestionImage.STATUS_MASTERED]
    ).order_by('next_review_at')
    return render(request, "questions/due_list.html", {"questions": questions})