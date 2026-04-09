from django import forms
from .models import ScheduledTask


class ScheduledTaskForm(forms.ModelForm):
    scheduled_time = forms.DateTimeField(
        widget=forms.DateTimeInput(
            attrs={
                "type": "datetime-local",
                "class": "form-control"
            }
        )
    )

    class Meta:
        model = ScheduledTask
        fields = ["prompt", "language", "scheduled_time", "audio"]
        widgets = {
            "prompt": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 4,
                    "placeholder": "Enter prompt generated from audio"
                }
            ),
            "language": forms.Select(attrs={"class": "form-control"}),
            "audio": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["prompt"].required = False
