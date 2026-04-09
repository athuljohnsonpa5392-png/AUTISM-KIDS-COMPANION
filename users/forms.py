from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import get_user_model

from .models import AutismMedicalRecord, BehaviorObservation


class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = get_user_model()
        fields = ("username", "email", "password1", "password2")


class CustomAuthenticationForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={
        "class": "form-control",
        "placeholder": "Username"
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        "class": "form-control",
        "placeholder": "Password"
    }))


class AutismMedicalRecordForm(forms.ModelForm):
    class Meta:
        model = AutismMedicalRecord
        fields = (
            "has_autism_diagnosis",
            "diagnosis_details",
            "sensory_triggers",
            "calming_strategies",
            "medications",
            "clinician_name",
            "notes",
        )
        widgets = {
            "has_autism_diagnosis": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "diagnosis_details": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "sensory_triggers": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "calming_strategies": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "medications": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "clinician_name": forms.TextInput(attrs={"class": "form-control"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }


class BehaviorObservationForm(forms.ModelForm):
    class Meta:
        model = BehaviorObservation
        fields = ("observed_at", "behavior_observed", "likely_reason", "response_taken", "outcome_notes")
        widgets = {
            "observed_at": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "behavior_observed": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "likely_reason": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "response_taken": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "outcome_notes": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
        }
