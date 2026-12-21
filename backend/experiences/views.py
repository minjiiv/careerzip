from django.db import connection, transaction
from django.db.models import Q
from django.db.models.expressions import RawSQL
from django.shortcuts import get_object_or_404
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .ai import analyze_experience
from .models import Experience, ExperienceAnalysis
from .serializers import ExperienceSerializer, ExperienceAnalysisSerializer


class ExperienceViewSet(viewsets.ModelViewSet):
    serializer_class = ExperienceSerializer
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_queryset(self):
        queryset = Experience.objects.filter(owner=self.request.user).order_by("-id")
        if self.action != "list":
            return queryset
        params = self.request.query_params
        if category := params.get("category"):
            queryset = queryset.filter(category=category)
        if competency := params.get("competency", "").strip():
            # SQLite JSONField does not support contains. Compare decoded tags exactly.
            competency_matches = RawSQL(
                """
                SELECT analysis.experience_id
                FROM experiences_experienceanalysis AS analysis,
                     json_each(analysis.competency_tags) AS tag
                WHERE tag.type = 'text' AND tag.value = %s
                """,
                (competency,),
            )
            queryset = queryset.filter(pk__in=competency_matches)
        if query := params.get("q", "").strip():
            pattern = "%" + connection.ops.prep_for_like_query(query) + "%"
            # SQLite stores JSON with escaped Unicode. Search the decoded array values.
            keyword_matches = RawSQL(
                """
                SELECT experience.id
                FROM experiences_experience AS experience, json_each(experience.keywords) AS keyword
                WHERE experience.owner_id = %s AND keyword.value LIKE %s ESCAPE '\\'
                """,
                (self.request.user.pk, pattern),
            )
            queryset = queryset.filter(
                Q(title__icontains=query) | Q(organization__icontains=query) |
                Q(role__icontains=query) | Q(description__icontains=query) |
                Q(outcomes__icontains=query) | Q(pk__in=keyword_matches)
            )
        return queryset

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=True, methods=["get", "post", "patch"], url_path="analysis", serializer_class=ExperienceAnalysisSerializer)
    def analysis(self, request, pk=None):
        experience = self.get_object()
        if request.method == "POST":
            if not isinstance(request.data, dict) or request.data:
                raise serializers.ValidationError({"detail": "요청 본문은 빈 객체여야 합니다. 저장된 경험으로 분석합니다."})
            result = analyze_experience(experience)
            with transaction.atomic():
                # Resolve ownership/existence again after the external request.
                current = get_object_or_404(Experience.objects.select_for_update(), pk=experience.pk, owner=request.user)
                analysis, created = ExperienceAnalysis.objects.update_or_create(experience=current, defaults=result)
            return Response(ExperienceAnalysisSerializer(analysis).data, status=201 if created else 200)
        analysis = get_object_or_404(ExperienceAnalysis, experience=experience)
        if request.method == "PATCH":
            serializer = ExperienceAnalysisSerializer(analysis, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data)
        return Response(ExperienceAnalysisSerializer(analysis).data)
