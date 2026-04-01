from rest_framework import serializers

from transcriptions.models import TranscriptionJob


class CreateTranscriptionJobSerializer(serializers.Serializer):
    audio_file = serializers.FileField()


class TranscriptionJobSerializer(serializers.ModelSerializer):
    class Meta:
        model = TranscriptionJob
        fields = (
            'id',
            'status',
            'original_filename',
            'file_size_bytes',
            'duration_seconds',
            'language',
            'transcript_text',
            'error_message',
            'created_at',
            'started_at',
            'finished_at',
        )
