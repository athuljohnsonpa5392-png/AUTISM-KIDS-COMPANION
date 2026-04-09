from django.contrib.auth.models import AbstractUser, Group, Permission
from django.conf import settings
from django.db import models
from django.utils import timezone


class CustomUser(AbstractUser):
    email = models.EmailField(unique=True)
    voice_features = models.TextField(blank=True, null=True)
    audio = models.FileField(upload_to='audio/', blank=True, null=True)

    # Fix reverse accessor conflicts
    groups = models.ManyToManyField(
        Group,
        related_name='custom_users',
        blank=True
    )

    user_permissions = models.ManyToManyField(
        Permission,
        related_name='custom_users',
        blank=True
    )

    def __str__(self):
        return self.username


class AutismMedicalRecord(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="autism_medical_record",
    )
    has_autism_diagnosis = models.BooleanField(default=False)
    diagnosis_details = models.TextField(blank=True)
    sensory_triggers = models.TextField(blank=True)
    calming_strategies = models.TextField(blank=True)
    medications = models.TextField(blank=True)
    clinician_name = models.CharField(max_length=255, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Autism Medical Record"
        verbose_name_plural = "Autism Medical Records"

    def __str__(self):
        return f"Medical record for {self.user}"


class BehaviorObservation(models.Model):
    medical_record = models.ForeignKey(
        AutismMedicalRecord,
        on_delete=models.CASCADE,
        related_name="behavior_observations",
    )
    observed_at = models.DateTimeField(default=timezone.now)
    behavior_observed = models.TextField()
    likely_reason = models.TextField(
        help_text="Possible reason for the behavior (trigger, discomfort, communication need, etc.)."
    )
    response_taken = models.TextField(blank=True)
    outcome_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-observed_at", "-created_at"]
        verbose_name = "Behavior Observation"
        verbose_name_plural = "Behavior Observations"

    def __str__(self):
        return f"Observation for {self.medical_record.user} at {self.observed_at:%Y-%m-%d %H:%M}"
