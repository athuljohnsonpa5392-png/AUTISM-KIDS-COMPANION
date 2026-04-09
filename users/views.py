from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import (
    CustomUserCreationForm,
    CustomAuthenticationForm,
    AutismMedicalRecordForm,
    BehaviorObservationForm,
)
from .models import AutismMedicalRecord


def register_view(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            messages.success(request, "Account created successfully. Please login.")
            return redirect("users:login")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = CustomUserCreationForm()

    return render(request, "users/register.html", {"form": form})


def login_view(request):
    if request.method == "POST":
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, "Logged in successfully.")
            return redirect("tasks:task_list")
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = CustomAuthenticationForm()

    return render(request, "users/login.html", {"form": form})


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("users:login")


@login_required
def medical_record_view(request):
    medical_record, _ = AutismMedicalRecord.objects.get_or_create(user=request.user)

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "save_record":
            record_form = AutismMedicalRecordForm(request.POST, instance=medical_record, prefix="record")
            observation_form = BehaviorObservationForm(prefix="observation")
            if record_form.is_valid():
                record_form.save()
                messages.success(request, "Medical record updated.")
                return redirect("users:medical_record")
            messages.error(request, "Please correct medical record form errors.")
        elif action == "add_observation":
            record_form = AutismMedicalRecordForm(instance=medical_record, prefix="record")
            observation_form = BehaviorObservationForm(request.POST, prefix="observation")
            if observation_form.is_valid():
                observation = observation_form.save(commit=False)
                observation.medical_record = medical_record
                observation.save()
                messages.success(request, "Behavior observation added.")
                return redirect("users:medical_record")
            messages.error(request, "Please correct behavior observation form errors.")
        else:
            record_form = AutismMedicalRecordForm(instance=medical_record, prefix="record")
            observation_form = BehaviorObservationForm(prefix="observation")
            messages.error(request, "Unknown form action.")
    else:
        record_form = AutismMedicalRecordForm(instance=medical_record, prefix="record")
        observation_form = BehaviorObservationForm(prefix="observation")

    observations = medical_record.behavior_observations.all()[:20]
    return render(
        request,
        "users/medical_record.html",
        {
            "record_form": record_form,
            "observation_form": observation_form,
            "medical_record": medical_record,
            "observations": observations,
        },
    )
