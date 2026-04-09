import csv
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Feedback
from tasks.models import ScheduledTask


POSITIVE_KEYWORDS = {"good", "great", "excellent", "positive", "awesome", "love", "amazing"}
ISSUE_KEYWORDS = {"bad", "poor", "negative", "issue", "bug", "error", "problem", "failed"}


def _feedback_category(text: str) -> str:
    normalized = (text or "").strip().lower()
    if any(word in normalized for word in POSITIVE_KEYWORDS):
        return "positive"
    if any(word in normalized for word in ISSUE_KEYWORDS):
        return "issue"
    return "suggestion"


@login_required
def submit_feedback(request):
    # ✅ Allow feedback only if user has at least one task
    has_task = ScheduledTask.objects.filter(user=request.user).exists()

    if not has_task:
        messages.error(request, "You must create a task before submitting feedback.")
        return redirect("tasks:task_list")

    if request.method == "POST":
        feedback_text = request.POST.get("feedback", "").strip()
        description = request.POST.get("description", "").strip()

        if not feedback_text:
            messages.error(request, "Feedback cannot be empty.")
            return redirect("feedback:submit_feedback")

        Feedback.objects.create(
            user=request.user,
            feedback=feedback_text,
            description=description
        )

        messages.success(request, "Thank you for your feedback!")
        return redirect("feedback:feedback_list")

    return render(request, "feedback/submit_feedback.html", {"has_task": has_task})



@login_required
def feedback_list(request):
    feedback_type = request.GET.get("type", "").strip().lower()
    search_query = request.GET.get("q", "").strip().lower()

    feedbacks_all = list(Feedback.objects.select_related("user").order_by("-created_at"))
    for feedback in feedbacks_all:
        feedback.category = _feedback_category(feedback.feedback)

    filtered_feedbacks = feedbacks_all
    if feedback_type in {"positive", "issue", "suggestion"}:
        filtered_feedbacks = [fb for fb in filtered_feedbacks if fb.category == feedback_type]
    if search_query:
        filtered_feedbacks = [
            fb
            for fb in filtered_feedbacks
            if search_query in (fb.feedback or "").lower()
            or search_query in (fb.description or "").lower()
            or search_query in ((fb.user.username if fb.user else "")).lower()
        ]

    now = timezone.now()
    this_month_count = sum(
        1
        for fb in feedbacks_all
        if fb.created_at.year == now.year and fb.created_at.month == now.month
    )
    this_week_count = sum(
        1
        for fb in feedbacks_all
        if fb.created_at.isocalendar()[1] == now.isocalendar()[1]
        and fb.created_at.isocalendar()[0] == now.isocalendar()[0]
    )

    stats = {
        "total": len(feedbacks_all),
        "this_month": this_month_count,
        "this_week": this_week_count,
        "active_users": len({fb.user_id for fb in feedbacks_all if fb.user_id}),
        "positive": sum(1 for fb in feedbacks_all if fb.category == "positive"),
        "issue": sum(1 for fb in feedbacks_all if fb.category == "issue"),
        "suggestion": sum(1 for fb in feedbacks_all if fb.category == "suggestion"),
    }

    has_task = ScheduledTask.objects.filter(user=request.user).exists()

    return render(
        request,
        "feedback/feedback_list.html",
        {
            "feedbacks": filtered_feedbacks,
            "recent_feedbacks": feedbacks_all[:3],
            "stats": stats,
            "has_task": has_task,
            "selected_type": feedback_type,
            "search_query": request.GET.get("q", "").strip(),
        },
    )


@login_required
def delete_feedback(request, feedback_id):
    if request.method != "POST":
        return JsonResponse({"success": False, "error": "Method not allowed."}, status=405)

    feedback = get_object_or_404(Feedback, id=feedback_id)
    if not (request.user.is_staff or feedback.user_id == request.user.id):
        return JsonResponse({"success": False, "error": "Permission denied."}, status=403)

    feedback.delete()
    return JsonResponse({"success": True})


@login_required
def export_feedback_csv(request):
    feedbacks = Feedback.objects.select_related("user").order_by("-created_at")
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="feedback_export.csv"'

    writer = csv.writer(response)
    writer.writerow(["ID", "User", "Category", "Feedback", "Description", "Created At"])
    for fb in feedbacks:
        writer.writerow(
            [
                fb.id,
                fb.user.username if fb.user else "Anonymous",
                _feedback_category(fb.feedback),
                fb.feedback,
                fb.description or "",
                fb.created_at,
            ]
        )
    return response
