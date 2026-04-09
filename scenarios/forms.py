# from django import forms
# from .models import ScenarioSession

# class ScenarioSelectionForm(forms.Form):
#     scenario = forms.ChoiceField(
#         choices=(),
#         widget=forms.Select(attrs={'class': 'form-control'})
#     )
    
#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         from .models import Scenario
#         self.fields['scenario'].choices = [
#             (s.id, f"{s.get_name_display()} ({s.difficulty_level}⭐)") 
#             for s in Scenario.objects.filter(is_active=True)
#         ]

# class VoiceCommandForm(forms.Form):
#     command = forms.CharField(
#         max_length=100,
#         widget=forms.TextInput(attrs={
#             'placeholder': 'Say "morning" or "zoo"...',
#             'class': 'form-control',
#             'id': 'voice-input'
#         })
#     )