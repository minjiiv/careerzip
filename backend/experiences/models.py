from django.conf import settings
from django.db import models


class Experience(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    category = models.CharField(max_length=50)
    title = models.CharField(max_length=200)
    organization = models.CharField(max_length=200, blank=True)
    role = models.CharField(max_length=200, blank=True)
    started_on = models.DateField()
    ended_on = models.DateField(null=True, blank=True)
    description = models.TextField(blank=True)
    outcomes = models.TextField(blank=True)
    keywords = models.JSONField(default=list, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(ended_on__isnull=True) | models.Q(ended_on__gte=models.F("started_on")),
                name="experience_end_on_or_after_start",
            )
        ]


class ExperienceAnalysis(models.Model):
    experience = models.OneToOneField(
        Experience, on_delete=models.CASCADE, related_name="analysis"
    )
    situation = models.TextField()
    task = models.TextField()
    action = models.TextField()
    result = models.TextField()
    competency_tags = models.JSONField(default=list, blank=True)
    strengths = models.JSONField(default=list, blank=True)
    gaps = models.JSONField(default=list, blank=True)
