import json
import subprocess

from django.core.exceptions import ValidationError


def probe_audio_metadata(audio_path):
    try:
        result = subprocess.run(
            [
                'ffprobe',
                '-v',
                'error',
                '-show_entries',
                'format=duration:stream=codec_type,duration:stream_tags=DURATION',
                '-of',
                'json',
                audio_path,
            ],
            capture_output=True,
            check=True,
            text=True,
        )
    except (FileNotFoundError, subprocess.CalledProcessError) as exc:
        raise ValidationError('Unable to inspect the uploaded audio file.') from exc

    payload = json.loads(result.stdout or '{}')
    audio_streams = [
        stream
        for stream in payload.get('streams', [])
        if stream.get('codec_type') == 'audio'
    ]

    if not audio_streams:
        raise ValidationError('The uploaded file does not contain a readable audio stream.')

    return {
        'duration_seconds': extract_audio_duration(payload, audio_streams=audio_streams),
        'has_audio_stream': True,
    }


def probe_audio_duration(audio_path):
    metadata = probe_audio_metadata(audio_path)
    duration = metadata['duration_seconds']

    if duration is None:
        raise ValidationError('The uploaded file contains audio, but its duration could not be determined.')

    return duration


def extract_audio_duration(payload, audio_streams=None):
    format_duration = parse_duration_value(payload.get('format', {}).get('duration'))
    if format_duration is not None:
        return format_duration

    if audio_streams is None:
        audio_streams = [
            stream
            for stream in payload.get('streams', [])
            if stream.get('codec_type') == 'audio'
        ]
    if not audio_streams:
        return None

    for stream in audio_streams:
        stream_duration = parse_duration_value(stream.get('duration'))
        if stream_duration is not None:
            return stream_duration

        tag_duration = parse_duration_value(stream.get('tags', {}).get('DURATION'))
        if tag_duration is not None:
            return tag_duration

    return None


def parse_duration_value(value):
    if value in (None, '', 'N/A'):
        return None

    if isinstance(value, (int, float)):
        return float(value)

    try:
        return float(value)
    except (TypeError, ValueError):
        pass

    if not isinstance(value, str) or value.count(':') != 2:
        return None

    hours_text, minutes_text, seconds_text = value.split(':')

    try:
        hours = int(hours_text)
        minutes = int(minutes_text)
        seconds = float(seconds_text)
    except ValueError:
        return None

    return (hours * 3600) + (minutes * 60) + seconds
