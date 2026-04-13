import math
import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils import timezone

from transcriptions.models import TranscriptionJob, TranscriptionSession
from transcriptions.services.audio import probe_audio_metadata
from transcriptions.services.transcription import transcribe_audio_file


def create_job_from_upload(uploaded_file, browser_session_key=None, take_number=1):
    session_key = browser_session_key or uuid.uuid4().hex
    session, _ = TranscriptionSession.objects.get_or_create(
        browser_session_key=session_key,
    )
    job = TranscriptionJob.objects.create(
        session=session,
        take_number=max(int(take_number or 1), 1),
        audio_file=uploaded_file,
        original_filename=uploaded_file.name,
        file_size_bytes=uploaded_file.size,
        language='en',
    )

    try:
        audio_metadata = probe_audio_metadata(job.audio_file.path)
        duration_seconds = audio_metadata['duration_seconds']
        if duration_seconds and duration_seconds > settings.MAX_RECORDING_SECONDS:
            raise ValidationError('Audio must be 5 minutes or shorter.')
    except ValidationError:
        _delete_audio_file(job)
        job.delete()
        raise
    except Exception as exc:
        _delete_audio_file(job)
        job.delete()
        raise ValidationError('Unexpected error while validating the uploaded audio.') from exc

    if duration_seconds:
        job.duration_seconds = math.ceil(duration_seconds)
    job.save()
    return job


def process_next_job():
    job = (
        TranscriptionJob.objects.filter(status=TranscriptionJob.Status.PENDING)
        .order_by('created_at')
        .first()
    )
    if job is None:
        return False

    updated = TranscriptionJob.objects.filter(
        pk=job.pk,
        status=TranscriptionJob.Status.PENDING,
    ).update(
        status=TranscriptionJob.Status.PROCESSING,
        started_at=timezone.now(),
        finished_at=None,
        error_message='',
        transcript_text='',
    )
    if not updated:
        return False

    job.refresh_from_db()

    try:
        result = transcribe_audio_file(job.audio_file.path, language=job.language)
    except Exception as exc:
        job.status = TranscriptionJob.Status.FAILED
        job.error_message = str(exc)
        job.finished_at = timezone.now()
        job.save()
        return True

    job.status = TranscriptionJob.Status.COMPLETED
    job.transcript_text = result['transcript_text']
    job.language = result['language']
    job.finished_at = timezone.now()
    if not job.duration_seconds and result['duration_seconds']:
        job.duration_seconds = result['duration_seconds']
    job.save()
    return True


def _delete_audio_file(job):
    if job.audio_file:
        job.audio_file.delete(save=False)
