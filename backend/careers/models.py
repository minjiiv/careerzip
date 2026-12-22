from django.conf import settings
from django.db import models


class JobPosting(models.Model):
    source = models.CharField(max_length=50)
    provider_id = models.CharField(max_length=100)
    title = models.CharField(max_length=255)
    organization = models.CharField(max_length=200)
    job_category = models.CharField(max_length=150, blank=True)
    region = models.CharField(max_length=100, blank=True)
    career = models.CharField(max_length=100, blank=True)
    open_date = models.DateField(null=True, blank=True)
    deadline = models.DateField(null=True, blank=True)
    source_url = models.URLField(max_length=500, blank=True)
    keywords = models.JSONField(default=list, blank=True)
    fetched_at = models.DateTimeField()
    source_inactive = models.BooleanField(default=False, editable=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=("source", "provider_id"), name="unique_job_posting_source_id")
        ]


class JobPostingSync(models.Model):
    source = models.CharField(max_length=50, primary_key=True)
    last_success_at = models.DateTimeField(null=True)
    last_attempt_at = models.DateTimeField(null=True)
    lease_until = models.DateTimeField(null=True)


class JobBookmark(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    job_posting = models.ForeignKey(JobPosting, on_delete=models.CASCADE)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=("owner", "job_posting"), name="unique_owner_job_bookmark")
        ]
