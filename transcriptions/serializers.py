from rest_framework import serializers

from transcriptions.models import TranscriptionJob


class CreateTranscriptionJobSerializer(serializers.Serializer):
    audio_file = serializers.FileField()
    browser_session_key = serializers.CharField(max_length=64, required=False)
    take_number = serializers.IntegerField(min_value=1, required=False)


class TranscriptionJobSerializer(serializers.ModelSerializer):
    session_id = serializers.IntegerField(read_only=True)
    audio_url = serializers.SerializerMethodField()

    def get_audio_url(self, obj):
        if not obj.audio_file:
            return ''
        request = self.context.get('request')
        url = obj.audio_file.url
        return request.build_absolute_uri(url) if request else url

    class Meta:
        model = TranscriptionJob
        fields = (
            'id',
            'session_id',
            'take_number',
            'status',
            'original_filename',
            'file_size_bytes',
            'duration_seconds',
            'language',
            'audio_url',
            'transcript_text',
            'error_message',
            'created_at',
            'started_at',
            'finished_at',
        )
