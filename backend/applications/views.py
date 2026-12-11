from django.shortcuts import get_object_or_404
from rest_framework import generics, viewsets

from .models import Application, StageRecord
from .serializers import ApplicationSerializer, StageRecordSerializer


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
