from django.shortcuts import get_object_or_404
from rest_framework import generics, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from .ai import match_experiences
from .models import Application, StageRecord, Essay
from .serializers import (
    ApplicationSerializer, StageRecordSerializer, EssaySerializer, EssayMatchRequestSerializer,
    InterviewNoteSerializer,
)


class ApplicationViewSet(viewsets.ModelViewSet):
    serializer_class = ApplicationSerializer
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_queryset(self):
        queryset = Application.objects.filter(owner=self.request.user).order_by("-id")
        if self.action == "list" and (status := self.request.query_params.get("status")):
            queryset = queryset.filter(status=status)
        return queryset

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class StageListCreate(generics.ListCreateAPIView):
    serializer_class = StageRecordSerializer

    def get_application(self):
        return get_object_or_404(Application, pk=self.kwargs["application_id"], owner=self.request.user)

    def get_queryset(self):
        return self.get_application().stages.order_by("scheduled_at", "id")

    def perform_create(self, serializer):
        serializer.save(application=self.get_application())


class StageDetail(generics.UpdateAPIView, generics.DestroyAPIView):
    serializer_class = StageRecordSerializer
    lookup_url_kwarg = "stage_id"
    http_method_names = ["patch", "delete", "options"]

    def get_queryset(self):
        return StageRecord.objects.filter(
            application_id=self.kwargs["application_id"], application__owner=self.request.user
        )


class OwnedApplicationMixin:
    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        self.application = get_object_or_404(Application, pk=self.kwargs["application_id"], owner=request.user)


class EssayListCreate(OwnedApplicationMixin, generics.ListCreateAPIView):
    serializer_class = EssaySerializer

    def get_queryset(self):
        return self.application.essays.prefetch_related("experiences").order_by("id")

    def perform_create(self, serializer):
        serializer.save(application=self.application)


class EssayDetail(OwnedApplicationMixin, generics.RetrieveUpdateDestroyAPIView):
    serializer_class = EssaySerializer
    lookup_url_kwarg = "essay_id"
    http_method_names = ["get", "patch", "delete", "head", "options"]

    def get_queryset(self):
        return self.application.essays.prefetch_related("experiences")


class EssayMatches(OwnedApplicationMixin, APIView):
    http_method_names = ["post", "options"]

    def post(self, request, application_id):
        serializer = EssayMatchRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        essay = get_object_or_404(Essay, application=self.application, pk=serializer.validated_data["essay_id"])
        return Response(match_experiences(self.application, essay))


class InterviewNoteListCreate(OwnedApplicationMixin, generics.ListCreateAPIView):
    serializer_class = InterviewNoteSerializer

    def get_queryset(self):
        return self.application.interview_notes.order_by("-interview_date", "-pk")

    def perform_create(self, serializer):
        serializer.save(application=self.application)


class InterviewNoteDetail(OwnedApplicationMixin, generics.RetrieveUpdateDestroyAPIView):
    serializer_class = InterviewNoteSerializer
    lookup_url_kwarg = "note_id"
    http_method_names = ["get", "patch", "delete", "head", "options"]

    def get_queryset(self):
        return self.application.interview_notes.all()
