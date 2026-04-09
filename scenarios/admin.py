from django.contrib import admin
from .models import Scenario, ScenarioSession

@admin.register(Scenario)
class ScenarioAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active']
    list_filter = ['is_active']

@admin.register(ScenarioSession)
class ScenarioSessionAdmin(admin.ModelAdmin):
    list_display = ['user', 'scenario', 'current_step', 'status', 'created_at']
    list_filter = ['status', 'scenario']