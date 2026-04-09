from django.db import models
from django.conf import settings

class ScheduledTask(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('completed', 'Completed'),
         ("failed", "Failed"),
    )

    LANGUAGE_CHOICES = (
        ('en', 'English'),
        ('es', 'Spanish'),
        ('fr', 'French'),
        # Add more languages if needed
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    prompt = models.TextField()
    language = models.CharField(max_length=20, choices=LANGUAGE_CHOICES)
    scheduled_time = models.DateTimeField()
    audio = models.FileField(upload_to='audio/', blank=True, null=True)
    image = models.ImageField(upload_to="generated_images/", blank=True, null=True)# Base64 image
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.prompt[:25]}"
