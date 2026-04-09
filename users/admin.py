from django.contrib import admin
from .models import CustomUser, AutismMedicalRecord, BehaviorObservation


@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ('id', 'username', 'email', 'is_staff', 'is_active')
    search_fields = ('username', 'email')
    list_filter = ('is_staff', 'is_active')


class BehaviorObservationInline(admin.TabularInline):
    model = BehaviorObservation
    extra = 0
    fields = ("observed_at", "behavior_observed", "likely_reason", "response_taken", "outcome_notes")


@admin.register(AutismMedicalRecord)
class AutismMedicalRecordAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "has_autism_diagnosis", "clinician_name", "updated_at")
    search_fields = ("user__username", "user__email", "clinician_name")
    list_filter = ("has_autism_diagnosis", "updated_at")
    inlines = [BehaviorObservationInline]
