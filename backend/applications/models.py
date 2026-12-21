from django.conf import settings
from django.db import models


class Application(models.Model):
    class Status(models.TextChoices):
        PLANNED = "planned", "지원 예정"
        SUBMITTED = "submitted", "지원 완료"
        DOCUMENT = "document", "서류"
        WRITTEN = "written", "필기"
        INTERVIEW = "interview", "면접"
        ACCEPTED = "accepted", "최종 합격"
        REJECTED = "rejected", "불합격"

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    job_posting = models.ForeignKey("careers.JobPosting", on_delete=models.SET_NULL, null=True, blank=True)
    company = models.CharField(max_length=200)
    role = models.CharField(max_length=150)
    posting_url = models.URLField(max_length=500, blank=True)
    deadline = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PLANNED)
    values = models.TextField(blank=True)


class StageRecord(models.Model):
    class Stage(models.TextChoices):
        DOCUMENT = "document", "서류"
        WRITTEN = "written", "필기"
        INTERVIEW = "interview", "면접"
        FINAL = "final", "최종"

    class Outcome(models.TextChoices):
        PENDING = "pending", "대기"
        PASS = "pass", "합격"
        FAIL = "fail", "불합격"

    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name="stages")
    stage = models.CharField(max_length=20, choices=Stage.choices)
    scheduled_at = models.DateTimeField(null=True, blank=True)
    outcome = models.CharField(max_length=20, choices=Outcome.choices, default=Outcome.PENDING)
    memo = models.TextField(blank=True)


class Essay(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name="essays")
    question = models.TextField()
    draft = models.TextField(blank=True, default="")
    updated_at = models.DateTimeField(auto_now=True)
    experiences = models.ManyToManyField(
        "experiences.Experience", through="EssayExperience", related_name="essays", blank=True,
    )


class EssayExperience(models.Model):
    essay = models.ForeignKey(Essay, on_delete=models.CASCADE, related_name="experience_links")
    experience = models.ForeignKey("experiences.Experience", on_delete=models.CASCADE, related_name="essay_links")

    class Meta:
        constraints = [models.UniqueConstraint(fields=("essay", "experience"), name="unique_essay_experience")]


class InterviewNote(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name="interview_notes")
    interview_date = models.DateField()
    actual_questions = models.TextField(max_length=10000)
    answers = models.TextField(max_length=10000, blank=True)
    strengths = models.TextField(max_length=10000, blank=True)
    improvements = models.TextField(max_length=10000, blank=True)


class InterviewQuestionSet(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name="interview_question_sets")
    experience_ids = models.JSONField()
    questions = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)
