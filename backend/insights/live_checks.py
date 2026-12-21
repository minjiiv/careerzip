"""Explicit, opt-in GMS smoke checks. Each named test makes one paid request.

Never included in ordinary test discovery. Uses only synthetic data in a test DB.
"""
import json
import os
from unittest import skipUnless

from django.conf import settings
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient, APITestCase

from applications.models import Application, Essay
from experiences.models import Experience, ExperienceAnalysis


@skipUnless(os.getenv("CAREERZIP_RUN_LIVE_GMS") == "1", "Explicit opt-in required; this uses GMS credits.")
class LiveGMSChecks(APITestCase):
    def setUp(self):
        if not settings.GMS_API_KEY.strip() or not settings.GMS_MODEL.strip():
            self.skipTest("GMS key and model must be configured locally.")
        self.owner = get_user_model().objects.create_user(username="synthetic-live-check")
        self.experience = Experience.objects.create(
            owner=self.owner, category="project", title="검증용 가상 팀 프로젝트", role="백엔드 개발 및 일정 조율",
            started_on=timezone.localdate(),
            description="네 명이 웹 서비스를 만드는 가상 프로젝트에서 요구사항을 정리했다. 팀원과 API 명세를 맞추고 역할을 나누어 구현했다.",
            outcomes="팀원과 통합 테스트를 수행하고 계획한 기능을 시연했다. 추가 수치 성과는 확인되지 않았다.",
            keywords=["협업", "Django", "API"],
        )
        self.client = APIClient(enforce_csrf_checks=True)
        self.client.force_login(self.owner)
        self.token = self.client.get("/api/v1/auth/csrf/").data["csrfToken"]

    def post(self, url, payload):
        return self.client.post(url, payload, format="json", HTTP_X_CSRFTOKEN=self.token)

    def test_live_star_generation(self):
        url = f"/api/v1/experiences/{self.experience.pk}/analysis/"
        result = self.post(url, {})
        self.assertEqual(result.status_code, 201, result.data)
        self.assertTrue(all(result.data[field] for field in ("situation", "task", "action", "result")))
        self.assertEqual(ExperienceAnalysis.objects.filter(experience=self.experience).count(), 1)
        self.assertEqual(self.client.get(url).data, result.data)
        edited = self.client.patch(url, {"result": "검증용 사용자 수정"}, format="json", HTTP_X_CSRFTOKEN=self.token)
        self.assertEqual(edited.status_code, 200)
        self.assertEqual(self.client.get(url).data["result"], "검증용 사용자 수정")
        print(json.dumps({"check": "live_star", "api_status": result.status_code,
                          "stored": True, "user_edit_verified": True,
                          "competency_tag_count": len(result.data["competency_tags"])}, ensure_ascii=True))

    def test_live_essay_matching(self):
        application = Application.objects.create(owner=self.owner, company="검증용 가상기업", role="백엔드 개발", values="협업과 소통")
        essay = Essay.objects.create(
            application=application, question="팀원과 협업하여 웹 서비스를 완성한 경험을 선택하고 자신의 수행 행동을 설명해주세요.",
            draft="보존할 검증용 초안",
        )
        url = f"/api/v1/applications/{application.pk}/essay-matches/"
        result = self.post(url, {"essay_id": essay.pk})
        self.assertEqual(result.status_code, 200, result.data)
        self.assertGreater(len(result.data["matches"]), 0)
        self.assertLessEqual(len(result.data["matches"]), 3)
        self.assertEqual([item["experience_id"] for item in result.data["matches"]], [self.experience.pk])
        self.assertFalse(result.data["matches"][0]["duplicate"])
        essay.refresh_from_db()
        self.assertEqual(essay.draft, "보존할 검증용 초안")
        self.assertFalse(essay.experiences.exists())
        saved = self.client.patch(f"/api/v1/applications/{application.pk}/essays/{essay.pk}/",
                                 {"experience_ids": [self.experience.pk]}, format="json", HTTP_X_CSRFTOKEN=self.token)
        self.assertEqual(saved.status_code, 200)
        self.assertEqual(saved.data["experience_ids"], [self.experience.pk])
        print(json.dumps({"check": "live_essay_matching", "api_status": result.status_code,
                          "match_count": len(result.data["matches"]), "owner_ids_verified": True,
                          "draft_preserved": True, "selection_saved": True}, ensure_ascii=True))
