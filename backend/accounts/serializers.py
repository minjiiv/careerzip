from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import User


class SignupSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, trim_whitespace=False, max_length=128)

    class Meta:
        model = User
        fields = ("id", "username", "password")

    def validate(self, attrs):
        validate_password(attrs["password"], user=User(username=attrs["username"]))
        return attrs

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(trim_whitespace=False, max_length=128, write_only=True)


class ProfileSerializer(serializers.ModelSerializer):
    skills = serializers.ListField(child=serializers.CharField(), required=False)
    certificates = serializers.ListField(child=serializers.CharField(), required=False)

    class Meta:
        model = User
        fields = ("id", "username", "is_staff", "major", "target_role", "skills", "certificates", "goal")
        read_only_fields = ("id", "username", "is_staff")


class RoutineSerializer(serializers.Serializer):
    id = serializers.IntegerField(min_value=1)
    title = serializers.CharField(max_length=100, trim_whitespace=False)


class MonthlyGoalSerializer(RoutineSerializer):
    month = serializers.RegexField(r"\A[0-9]{4}-(0[1-9]|1[0-2])\Z")
    done = serializers.BooleanField()


class WeeklyGoalSerializer(RoutineSerializer):
    week = serializers.RegexField(r"\A[0-9]{4}-[0-9]{2}-[0-9]{2}\Z")
    done = serializers.BooleanField()


class WeeklyReviewSerializer(serializers.Serializer):
    hours = serializers.CharField(max_length=32, allow_blank=True, required=False)
    good = serializers.CharField(max_length=1000, allow_blank=True, trim_whitespace=False, required=False)
    lack = serializers.CharField(max_length=1000, allow_blank=True, trim_whitespace=False, required=False)
    plan = serializers.CharField(max_length=1000, allow_blank=True, trim_whitespace=False, required=False)
    done = serializers.BooleanField(required=False)


class GoalCompanySerializer(serializers.Serializer):
    id = serializers.IntegerField(min_value=1)
    name = serializers.CharField(max_length=100)
    type = serializers.ChoiceField(choices=("public", "large", "middle", "etc"))
    role = serializers.CharField(max_length=100, allow_blank=True)
    memo = serializers.CharField(max_length=200, allow_blank=True)


class PlannerDataSerializer(serializers.Serializer):
    nextId = serializers.IntegerField(min_value=1)
    routines = RoutineSerializer(many=True)
    checks = serializers.DictField(child=serializers.ListField(child=serializers.IntegerField(min_value=1)))
    goals = MonthlyGoalSerializer(many=True)
    weekGoals = WeeklyGoalSerializer(many=True)
    bonus = serializers.IntegerField(min_value=0)
    reviews = serializers.DictField(child=WeeklyReviewSerializer())
    goalHours = serializers.CharField(max_length=32, allow_blank=True)
    companies = GoalCompanySerializer(many=True)

    def validate(self, attrs):
        date_field = serializers.DateField()
        for field in ("checks", "reviews"):
            try:
                for key in attrs[field]:
                    date_field.run_validation(key)
            except serializers.ValidationError:
                raise serializers.ValidationError({field: "기록 날짜를 확인해 주세요."}) from None
        return attrs


class GoalPlannerWriteSerializer(serializers.Serializer):
    revision = serializers.IntegerField(min_value=0)
    data = PlannerDataSerializer()
