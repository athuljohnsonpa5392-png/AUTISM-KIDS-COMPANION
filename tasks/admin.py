from django.contrib import admin
from .models import ScheduledTask


@admin.register(ScheduledTask)
class ScheduledTaskAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'language',
        'status',
        'created_at',
        'scheduled_time'
    )

    list_filter = ('status', 'language', 'created_at')
    search_fields = ('prompt', 'user__username')
    ordering = ('-created_at',)

    readonly_fields = ('created_at',)

    fieldsets = (
        ('User Info', {
            'fields': ('user',)
        }),
        ('Task Input', {
            'fields': ('prompt', 'language', 'audio')
        }),
        ('Task Status', {
            'fields': ('status', 'scheduled_time', 'image')
        }),
        ('Metadata', {
            'fields': ('created_at',)
        }),
    )
