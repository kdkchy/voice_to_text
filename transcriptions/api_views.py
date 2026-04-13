from django.core.exceptions import ValidationError as DjangoValidationError
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from transcriptions.models import TranscriptionJob
from transcriptions.serializers import (
    CreateTranscriptionJobSerializer,
    TranscriptionJobSerializer,
)
from transcriptions.services.jobs import create_job_from_upload


class TranscriptionJobCreateAPIView(APIView):
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request):
        serializer = CreateTranscriptionJobSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            job = create_job_from_upload(
                serializer.validated_data['audio_file'],
                browser_session_key=serializer.validated_data.get('browser_session_key'),
                take_number=serializer.validated_data.get('take_number', 1),
            )
        except DjangoValidationError as exc:
            return Response(
                {'audio_file': exc.messages},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            TranscriptionJobSerializer(job, context={'request': request}).data,
            status=status.HTTP_201_CREATED,
        )


class TranscriptionJobDetailAPIView(APIView):
    def get(self, request, pk):
        job = get_object_or_404(TranscriptionJob, pk=pk)
        return Response(TranscriptionJobSerializer(job, context={'request': request}).data)
