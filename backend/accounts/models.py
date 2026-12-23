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


class StoredItem(models.Model):
    """화면 기록(직무 성향 결과, 자소서 임시 초안)을 사용자별로 저장한다. 목표는 GoalPlanner에 둔다.

    어느 컴퓨터에서 로그인해도 같은 기록을 보도록 브라우저 대신 서버에 둔다.
    """

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="stored_items")
    key = models.CharField(max_length=100)
    value = models.JSONField()
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "key"], name="unique_stored_item_per_user"),
        ]
        ordering = ["key"]

    def __str__(self):
        return f"{self.user_id}:{self.key}"
