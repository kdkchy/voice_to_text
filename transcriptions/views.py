from django.conf import settings
from django.db.models import Prefetch
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.generic import TemplateView

from transcriptions.models import TranscriptionJob, TranscriptionSession


@method_decorator(ensure_csrf_cookie, name='dispatch')
class IndexView(TemplateView):
    template_name = 'transcriptions/index.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        sessions = list(
            TranscriptionSession.objects.prefetch_related(
                Prefetch(
                    'jobs',
                    queryset=TranscriptionJob.objects.order_by('take_number', 'created_at'),
                )
            )[:20]
        )
        context['max_recording_seconds'] = settings.MAX_RECORDING_SECONDS
        context['sessions'] = sessions
        context['sessions_data'] = [
            {
                'id': session.id,
                'created_at': session.created_at.isoformat(),
                'aggregate_status': session.aggregate_status,
                'jobs': [
                    {
                        'id': job.id,
                        'take_number': job.take_number,
                        'status': job.status,
                        'original_filename': job.original_filename,
                        'duration_seconds': job.duration_seconds,
                        'language': job.language,
                        'transcript_text': job.transcript_text,
                        'error_message': job.error_message,
                        'created_at': job.created_at.isoformat(),
                        'started_at': job.started_at.isoformat() if job.started_at else None,
                        'finished_at': job.finished_at.isoformat() if job.finished_at else None,
                        'audio_url': job.audio_file.url if job.audio_file else '',
                    }
                    for job in session.jobs.all()
                ],
            }
            for session in sessions
        ]
        return context
