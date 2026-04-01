import math
from functools import lru_cache

from django.conf import settings
from faster_whisper import WhisperModel


@lru_cache(maxsize=1)
def get_transcription_model():
    return WhisperModel(
        settings.WHISPER_MODEL_SIZE,
        device=settings.WHISPER_DEVICE,
        compute_type=settings.WHISPER_COMPUTE_TYPE,
        download_root=str(settings.WHISPER_CACHE_DIR),
    )


def transcribe_audio_file(audio_path, language='en'):
    model = get_transcription_model()
    segments, info = model.transcribe(
        audio_path,
        language=language,
        beam_size=5,
        best_of=5,
        vad_filter=True,
        condition_on_previous_text=True,
    )

    transcript_text = ' '.join(
        segment.text.strip()
        for segment in segments
        if getattr(segment, 'text', '').strip()
    ).strip()

    detected_language = getattr(info, 'language', language) or language
    duration = getattr(info, 'duration', None)

    return {
        'transcript_text': transcript_text,
        'language': detected_language,
        'duration_seconds': math.ceil(duration) if duration else None,
    }
