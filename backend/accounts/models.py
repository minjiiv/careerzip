from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    major = models.CharField(max_length=100, blank=True)
    target_role = models.CharField(max_length=100, blank=True)
    goal = models.CharField(max_length=255, blank=True)
    skills = models.JSONField(default=list, blank=True)
    certificates = models.JSONField(default=list, blank=True)


class GoalPlanner(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    data = models.JSONField()
    revision = models.PositiveIntegerField(default=1)
