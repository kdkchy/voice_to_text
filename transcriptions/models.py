from django.db import models


class TranscriptionSession(models.Model):
    browser_session_key = models.CharField(max_length=64, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Session #{self.pk}'

    @property
    def aggregate_status(self):
        jobs = list(self.jobs.all())
        if not jobs:
            return 'empty'
        if any(job.status == TranscriptionJob.Status.FAILED for job in jobs):
            return TranscriptionJob.Status.FAILED
        if all(job.status == TranscriptionJob.Status.COMPLETED for job in jobs):
            return TranscriptionJob.Status.COMPLETED
        if any(job.status == TranscriptionJob.Status.PROCESSING for job in jobs):
            return TranscriptionJob.Status.PROCESSING
        return TranscriptionJob.Status.PENDING


class TranscriptionJob(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        PROCESSING = 'processing', 'Processing'
        COMPLETED = 'completed', 'Completed'
        FAILED = 'failed', 'Failed'

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    session = models.ForeignKey(
        TranscriptionSession,
        on_delete=models.CASCADE,
        related_name='jobs',
    )
    take_number = models.PositiveIntegerField(default=1)
    audio_file = models.FileField(upload_to='audio_uploads/%Y/%m/%d/')
    original_filename = models.CharField(max_length=255, blank=True)
    file_size_bytes = models.PositiveBigIntegerField(default=0)
    duration_seconds = models.PositiveIntegerField(null=True, blank=True)
    language = models.CharField(max_length=10, default='en')
    transcript_text = models.TextField(blank=True)
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Session #{self.session_id} Take #{self.take_number} - {self.status}'
