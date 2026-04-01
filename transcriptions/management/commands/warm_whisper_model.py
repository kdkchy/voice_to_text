from django.core.management.base import BaseCommand

from transcriptions.services.transcription import get_transcription_model


class Command(BaseCommand):
    help = 'Download and cache the configured Whisper model for offline use.'

    def handle(self, *args, **options):
        self.stdout.write('Downloading or loading the configured Whisper model...')
        get_transcription_model()
        self.stdout.write(self.style.SUCCESS('Whisper model is ready for offline transcription.'))
