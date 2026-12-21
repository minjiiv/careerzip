from django.db import connection
from django.db.models import Q
from django.db.models.expressions import RawSQL
from rest_framework import viewsets

from .models import Experience
from .serializers import ExperienceSerializer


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
