import time

from django.core.management.base import BaseCommand

from transcriptions.services.jobs import process_next_job


class Command(BaseCommand):
    help = 'Run the background worker that transcribes pending audio jobs.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--poll-interval',
            type=float,
            default=3.0,
            help='Seconds to wait before checking for more jobs.',
        )
        parser.add_argument(
            '--one-shot',
            action='store_true',
            help='Process at most one available job and exit.',
        )

    def handle(self, *args, **options):
        poll_interval = max(options['poll_interval'], 0.5)
        one_shot = options['one_shot']

        self.stdout.write(self.style.SUCCESS('Transcription worker started.'))

        while True:
            processed = process_next_job()

            if one_shot:
                if processed:
                    self.stdout.write(self.style.SUCCESS('Processed one transcription job.'))
                else:
                    self.stdout.write('No pending transcription jobs were found.')
                return

            if not processed:
                time.sleep(poll_interval)
