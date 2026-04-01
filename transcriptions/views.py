from django.conf import settings
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.generic import TemplateView

from transcriptions.models import TranscriptionJob


@method_decorator(ensure_csrf_cookie, name='dispatch')
class IndexView(TemplateView):
    template_name = 'transcriptions/index.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['max_recording_seconds'] = settings.MAX_RECORDING_SECONDS
        context['jobs'] = TranscriptionJob.objects.all()[:20]
        return context
