from django.conf import settings
from django.db import models


class StrategyReport(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="strategy_reports")
    metrics = models.JSONField()
    advice = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)
