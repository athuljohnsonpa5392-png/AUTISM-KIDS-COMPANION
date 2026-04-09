from django.urls import path
from . import views

app_name = "users"

urlpatterns = [
    path("register/", views.register_view, name="register"),
    path("", views.login_view, name="login"),
    path("medical-record/", views.medical_record_view, name="medical_record"),
    path("logout/", views.logout_view, name="logout"),
]
