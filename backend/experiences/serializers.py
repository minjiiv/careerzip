from rest_framework import serializers

from .models import Experience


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
