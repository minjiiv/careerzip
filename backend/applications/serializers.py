from rest_framework import serializers

from careers.models import JobPosting

from .models import Application, StageRecord


class ApplicationSerializer(serializers.ModelSerializer):
    job_posting_id = serializers.PrimaryKeyRelatedField(
        source="job_posting", queryset=JobPosting.objects.all(), allow_null=True, required=False
    )

    class Meta:
        model = Application
        fields = ("id", "company", "role", "posting_url", "deadline", "status", "values", "job_posting_id")


class StageRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = StageRecord
        fields = ("id", "stage", "scheduled_at", "outcome", "memo")
