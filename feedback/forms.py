from django import forms
from .models import Feedback


class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ["feedback", "description"]

        widgets = {
            "feedback": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter short feedback",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 4,
                    "placeholder": "Write your detailed feedback (optional)",
                }
            ),
        }
