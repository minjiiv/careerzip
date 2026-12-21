from rest_framework import serializers

from .models import Experience, ExperienceAnalysis


class ExperienceSerializer(serializers.ModelSerializer):
    keywords = serializers.ListField(child=serializers.CharField(), required=False)

    class Meta:
        model = Experience
        fields = (
            "id", "title", "category", "organization", "role", "started_on", "ended_on",
            "description", "outcomes", "keywords",
        )

    def validate(self, attrs):
        start = attrs.get("started_on", getattr(self.instance, "started_on", None))
        end = attrs.get("ended_on", getattr(self.instance, "ended_on", None))
        if start and end and end < start:
            raise serializers.ValidationError({"ended_on": "종료일은 시작일 이후여야 합니다."})
        return attrs


class ExperienceAnalysisSerializer(serializers.ModelSerializer):
    competency_tags = serializers.ListField(child=serializers.CharField(max_length=500), max_length=20, required=False)
    strengths = serializers.ListField(child=serializers.CharField(max_length=500), max_length=20, required=False)
    gaps = serializers.ListField(child=serializers.CharField(max_length=500), max_length=20, required=False)
    situation = serializers.CharField(max_length=10_000)
    task = serializers.CharField(max_length=10_000)
    action = serializers.CharField(max_length=10_000)
    result = serializers.CharField(max_length=10_000)

    class Meta:
        model = ExperienceAnalysis
        fields = ("id", "experience_id", "situation", "task", "action", "result", "competency_tags", "strengths", "gaps")
        read_only_fields = ("id", "experience_id")
