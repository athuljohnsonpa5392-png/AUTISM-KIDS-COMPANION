from django.db import models
from django.conf import settings

class Scenario(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    prompts = models.JSONField(default=list)  # ["prompt1", "prompt2"]
    voice_commands = models.JSONField(default=list)  # ["morning", "zoo"]
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return self.name
    
    def get_prompts(self):
        return self.prompts if self.prompts else []


class ScenarioSession(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    scenario = models.ForeignKey(Scenario, on_delete=models.CASCADE)
    current_step = models.IntegerField(default=0)
    images = models.JSONField(default=list)  # Stores base64 images
    status = models.CharField(max_length=20, default='generating')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.scenario.name}"
    
    def is_done(self):
        return self.current_step >= len(self.scenario.get_prompts())