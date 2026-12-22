from django.db import transaction
from rest_framework import serializers

from careers.models import JobPosting
from experiences.models import Experience

from .models import Application, StageRecord, Essay, InterviewNote, InterviewQuestionSet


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


class EssaySerializer(serializers.ModelSerializer):
    experience_ids = serializers.PrimaryKeyRelatedField(
        source="experiences", many=True, queryset=Experience.objects.none(), required=False,
    )

    class Meta:
        model = Essay
        fields = ("id", "question", "draft", "experience_ids", "updated_at")
        read_only_fields = ("id", "updated_at")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get("request")
        if request is not None and request.user.is_authenticated:
            self.fields["experience_ids"].child_relation.queryset = Experience.objects.filter(owner=request.user)

    def validate(self, attrs):
        experiences = attrs.get("experiences", [])
        if len({item.pk for item in experiences}) != len(experiences):
            raise serializers.ValidationError({"experience_ids": "같은 경험을 중복 연결할 수 없습니다."})
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        return super().create(validated_data)

    @transaction.atomic
    def update(self, instance, validated_data):
        return super().update(instance, validated_data)


class EssayMatchRequestSerializer(serializers.Serializer):
    essay_id = serializers.IntegerField(min_value=1)


class EssayFeedbackRequestSerializer(serializers.Serializer):
    essay_id = serializers.IntegerField(min_value=1)
    # 저장하지 않은 초안도 첨삭할 수 있게 화면의 초안을 받는다.
    draft = serializers.CharField(min_length=20, max_length=5000, error_messages={
        "blank": "초안을 입력해 주세요.",
        "min_length": "초안을 20자 이상 써 주세요.",
        "max_length": "초안은 5,000자까지 첨삭할 수 있어요.",
    })


class InterviewNoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = InterviewNote
        fields = ("id", "interview_date", "actual_questions", "answers", "strengths", "improvements")


class InterviewQuestionsRequestSerializer(serializers.Serializer):
    experience_ids = serializers.ListField(child=serializers.IntegerField(min_value=1), min_length=1, max_length=5)

    def validate_experience_ids(self, ids):
        if len(set(ids)) != len(ids):
            raise serializers.ValidationError("같은 경험을 중복 선택할 수 없습니다.")
        owner = self.context["request"].user
        experiences = Experience.objects.filter(owner=owner).in_bulk(ids)
        if len(experiences) != len(ids):
            raise serializers.ValidationError("본인의 경험만 선택할 수 있습니다.")
        return [experiences[identifier] for identifier in ids]


class InterviewQuestionSetSerializer(serializers.ModelSerializer):
    class Meta:
        model = InterviewQuestionSet
        fields = ("id", "experience_ids", "questions", "created_at")
        read_only_fields = fields
