from django.urls import path

from transcriptions.api_views import (
    TranscriptionJobCreateAPIView,
    TranscriptionJobDetailAPIView,
)
from transcriptions.views import IndexView

app_name = 'transcriptions'

urlpatterns = [
    path('', IndexView.as_view(), name='index'),
    path(
        'api/transcriptions/',
        TranscriptionJobCreateAPIView.as_view(),
        name='create-transcription',
    ),
    path(
        'api/transcriptions/<int:pk>/',
        TranscriptionJobDetailAPIView.as_view(),
        name='transcription-detail',
    ),
]
