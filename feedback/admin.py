from django.contrib import admin
from .models import Feedback


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'feedback', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('feedback', 'description', 'user__username')
    ordering = ('-created_at',)

    readonly_fields = ('created_at',)

    fieldsets = (
        ('User Info', {
            'fields': ('user',)
        }),
        ('Feedback Content', {
            'fields': ('feedback', 'description')
        }),
        ('Timestamp', {
            'fields': ('created_at',)
        }),
    )
