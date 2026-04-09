from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.files.base import ContentFile
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_POST
from tempfile import NamedTemporaryFile
from pathlib import Path
import csv

from .models import ScheduledTask
from .forms import ScheduledTaskForm
from .utils import generate_image, transcribe_audio, transcript_to_prompt


@login_required
def create_task(request):
    if request.method == "POST":
        form = ScheduledTaskForm(request.POST, request.FILES)
        if form.is_valid():
            task = form.save(commit=False)
            if not task.audio and not task.prompt:
                messages.error(request, "Upload audio or enter a prompt.")
                return render(request, "tasks/create_task.html", {"form": form})
            task.user = request.user
            task.status = "pending"
            task.save()

            if task.audio:
                transcript = transcribe_audio(task.audio.path)
                generated_prompt = transcript_to_prompt(transcript, task.audio.path)
                if not generated_prompt:
                    task.status = "failed"
                    task.save(update_fields=["status"])
                    messages.error(request, "Could not generate prompt from audio.")
                    return render(request, "tasks/create_task.html", {"form": form})
                task.prompt = generated_prompt
                task.save(update_fields=["prompt"])

            messages.success(request, "Task created successfully with auto-generated prompt.")
            return redirect("tasks:task_list")
    else:
        form = ScheduledTaskForm()

    return render(request, "tasks/create_task.html", {"form": form})


@login_required
def task_list(request):
    base_tasks = ScheduledTask.objects.filter(user=request.user)
    selected_status = request.GET.get("status", "").strip().lower()
    search_query = request.GET.get("q", "").strip()

    tasks = base_tasks
    if selected_status in {"pending", "completed", "failed"}:
        tasks = tasks.filter(status=selected_status)
    if search_query:
        tasks = tasks.filter(prompt__icontains=search_query)

    stats = {
        "total": base_tasks.count(),
        "completed": base_tasks.filter(status="completed").count(),
        "pending": base_tasks.filter(status="pending").count(),
        "failed": base_tasks.filter(status="failed").count(),
    }

    return render(
        request,
        "tasks/task_list.html",
        {
            "tasks": tasks.order_by("-created_at"),
            "stats": stats,
            "selected_status": selected_status,
            "search_query": search_query,
            "recent_tasks": base_tasks.order_by("-created_at")[:3],
        },
    )


@login_required
def generate_image_from_audio(request, task_id):
    task = get_object_or_404(ScheduledTask, id=task_id, user=request.user)

    try:
        if task.audio:
            transcript = transcribe_audio(task.audio.path)
            generated_prompt = transcript_to_prompt(transcript, task.audio.path)
            if not generated_prompt:
                messages.error(request, "Could not transcribe the uploaded audio.")
                return redirect("tasks:task_list")

            task.prompt = generated_prompt
            task.save(update_fields=["prompt"])
        elif not task.prompt:
            messages.error(request, "No prompt available to generate an image.")
            return redirect("tasks:task_list")

        # Save image returned by Flask
        image_bytes = generate_image(task.prompt).read()
        filename = f"task_{task.id}.png"

        task.image.save(filename, ContentFile(image_bytes))
        task.status = "completed"
        task.save()

        messages.success(request, "Image generated successfully!")

    except Exception as e:
        messages.error(request, f"Error: {e}")

    return redirect("tasks:task_list")


@login_required
def export_tasks_csv(request):
    tasks = ScheduledTask.objects.filter(user=request.user).order_by("-created_at")
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="tasks_export.csv"'

    writer = csv.writer(response)
    writer.writerow(["ID", "Prompt", "Status", "Language", "Scheduled Time", "Created At"])
    for task in tasks:
        writer.writerow(
            [
                task.id,
                task.prompt,
                task.status,
                task.language,
                task.scheduled_time,
                task.created_at,
            ]
        )

    return response


@login_required
def delete_task(request, task_id):
    if request.method not in ["POST", "GET"]:
        return JsonResponse({"success": False, "error": "Method not allowed."}, status=405)

    task = get_object_or_404(ScheduledTask, id=task_id, user=request.user)

    try:
        if task.audio:
            task.audio.delete(save=False)
    except Exception:
        pass

    try:
        if task.image:
            task.image.delete(save=False)
    except Exception:
        pass

    task.delete()
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({"success": True})

    messages.success(request, "Task deleted successfully.")
    return redirect("tasks:task_list")


@login_required
@require_POST
def transcribe_audio_live(request):
    uploaded_audio = request.FILES.get("audio")
    if not uploaded_audio:
        return JsonResponse({"success": False, "error": "No audio file provided."}, status=400)

    suffix = Path(uploaded_audio.name).suffix if uploaded_audio.name else ".wav"

    try:
        import os
        with NamedTemporaryFile(suffix=suffix, delete=False) as temp_audio:
            for chunk in uploaded_audio.chunks():
                temp_audio.write(chunk)
            temp_audio.flush()
            temp_audio_path = temp_audio.name

        try:
            transcript = transcribe_audio(temp_audio_path)
            # Use the actual temp file path so audio-feature inference can run.
            prompt = transcript_to_prompt(transcript, temp_audio_path)
        finally:
            if os.path.exists(temp_audio_path):
                os.remove(temp_audio_path)

        if not prompt:
            prompt = (
                "Create a realistic image inspired by an ambiguous audio scene, "
                "focused on a clear central subject with natural lighting."
            )

        return JsonResponse({"success": True, "transcript": transcript, "prompt": prompt})
    except Exception as exc:
        return JsonResponse({"success": False, "error": str(exc)}, status=500)
