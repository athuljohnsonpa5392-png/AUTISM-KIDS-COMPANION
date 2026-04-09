from django.urls import path
from . import views

app_name = "tasks"

urlpatterns = [
    path("", views.task_list, name="task_list"),
    path("create/", views.create_task, name="create_task"),
    path("transcribe-live/", views.transcribe_audio_live, name="transcribe_live"),
    path("generate/<int:task_id>/", views.generate_image_from_audio, name="generate_image"),
    path("export/", views.export_tasks_csv, name="export_tasks"),
    path("<int:task_id>/delete/", views.delete_task, name="delete_task"),
]
