import io
import tempfile
import wave
from pathlib import Path
from subprocess import CompletedProcess
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from django.test.utils import override_settings

from transcriptions.models import TranscriptionJob
from transcriptions.services.audio import probe_audio_duration, probe_audio_metadata
from transcriptions.services.jobs import create_job_from_upload, process_next_job


def build_wav_file(duration_seconds=1):
    buffer = io.BytesIO()

    with wave.open(buffer, 'wb') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(16000)
        wav_file.writeframes(b'\x00\x00' * 16000 * duration_seconds)

    buffer.seek(0)
    return SimpleUploadedFile(
        'sample.wav',
        buffer.read(),
        content_type='audio/wav',
    )


class FakeSegment:
    def __init__(self, text):
        self.text = text


class FakeInfo:
    language = 'en'
    duration = 1.0


class FakeModel:
    def transcribe(self, *args, **kwargs):
        return iter([FakeSegment('Hello'), FakeSegment('world.')]), FakeInfo()


class TranscriptionFlowTests(TestCase):
    def setUp(self):
        super().setUp()
        self.temp_dir = tempfile.TemporaryDirectory()
        self.override = override_settings(MEDIA_ROOT=Path(self.temp_dir.name))
        self.override.enable()

    def tearDown(self):
        self.override.disable()
        self.temp_dir.cleanup()
        super().tearDown()

    def test_index_page_renders(self):
        create_job_from_upload(build_wav_file())
        response = self.client.get(reverse('transcriptions:index'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Voice Transcription Prototype')
        self.assertContains(response, 'Recent Sessions')

    def test_create_job_endpoint_creates_pending_job(self):
        response = self.client.post(
            reverse('transcriptions:create-transcription'),
            {'audio_file': build_wav_file()},
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()['status'], TranscriptionJob.Status.PENDING)
        self.assertEqual(TranscriptionJob.objects.count(), 1)
        self.assertEqual(TranscriptionJob.objects.first().duration_seconds, 1)

    @patch('transcriptions.services.transcription.get_transcription_model')
    def test_worker_processes_pending_job(self, model_factory):
        model_factory.return_value = FakeModel()
        job = create_job_from_upload(build_wav_file())

        processed = process_next_job()
        job.refresh_from_db()

        self.assertTrue(processed)
        self.assertEqual(job.status, TranscriptionJob.Status.COMPLETED)
        self.assertEqual(job.transcript_text, 'Hello world.')

    @patch('transcriptions.services.audio.subprocess.run')
    def test_probe_audio_duration_uses_stream_tag_duration_when_format_duration_is_missing(self, mocked_run):
        mocked_run.return_value = CompletedProcess(
            args=['ffprobe'],
            returncode=0,
            stdout='{"format":{"duration":"N/A"},"streams":[{"codec_type":"audio","duration":"N/A","tags":{"DURATION":"00:00:03.250000000"}}]}',
            stderr='',
        )

        duration = probe_audio_duration('/tmp/example.webm')

        self.assertEqual(duration, 3.25)

    @patch('transcriptions.services.audio.subprocess.run')
    def test_probe_audio_metadata_accepts_audio_stream_without_duration(self, mocked_run):
        mocked_run.return_value = CompletedProcess(
            args=['ffprobe'],
            returncode=0,
            stdout='{"format":{"duration":"N/A"},"streams":[{"codec_type":"audio","duration":"N/A","tags":{}}]}',
            stderr='',
        )

        metadata = probe_audio_metadata('/tmp/example.webm')

        self.assertTrue(metadata['has_audio_stream'])
        self.assertIsNone(metadata['duration_seconds'])
