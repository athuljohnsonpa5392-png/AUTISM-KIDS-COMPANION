from django.urls import path
from . import views

app_name = "feedback"

urlpatterns = [
    path("", views.feedback_list, name="feedback_list"),
    path("submit/", views.submit_feedback, name="submit_feedback"),
    path("export/", views.export_feedback_csv, name="export_feedback"),
    path("<int:feedback_id>/delete/", views.delete_feedback, name="delete_feedback"),
]
