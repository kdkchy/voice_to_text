from django.contrib import admin

from transcriptions.models import TranscriptionJob


@admin.register(TranscriptionJob)
class TranscriptionJobAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'status',
        'original_filename',
        'duration_seconds',
        'created_at',
        'started_at',
        'finished_at',
    )
    list_filter = ('status', 'language', 'created_at')
    search_fields = ('original_filename', 'transcript_text', 'error_message')
    readonly_fields = (
        'created_at',
        'updated_at',
        'started_at',
        'finished_at',
    )
