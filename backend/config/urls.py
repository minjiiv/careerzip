from pathlib import Path

from django.conf import settings
from django.contrib import admin
from django.http import FileResponse
from django.urls import include, path, re_path
from rest_framework.routers import SimpleRouter

from accounts import storage, views as accounts
from applications.views import (
    ApplicationViewSet, StageDetail, StageListCreate, EssayListCreate, EssayDetail, EssayMatches,
    EssayFeedback, InterviewNoteDetail, InterviewNoteListCreate, InterviewQuestionSetListCreate,
)
from careers.views import JobPostingViewSet, recommendations
from community.views import CommentDetail, CommentListCreate, PostViewSet
from experiences.views import ExperienceViewSet
from insights.views import StrategyReportListCreate, dashboard

router = SimpleRouter()
router.register("experiences", ExperienceViewSet, basename="experience")
router.register("applications", ApplicationViewSet, basename="application")
router.register("job-postings", JobPostingViewSet, basename="job-posting")
router.register("posts", PostViewSet, basename="post")

api_patterns = [
    path("auth/csrf/", accounts.csrf_token),
    path("auth/signup/", accounts.signup),
    path("auth/login/", accounts.sign_in),
    path("auth/logout/", accounts.sign_out),
    path("profile/", accounts.profile),
    path("goal-planner/<int:user_id>/", accounts.goal_planner),
    path("storage/", storage.stored_item_list),
    path("storage/<str:key>/", storage.stored_item),
    path("dashboard/", dashboard),
    path("strategy-reports/", StrategyReportListCreate.as_view()),
    path("job-posting-recommendations/", recommendations),
    path("posts/<int:post_id>/comments/", CommentListCreate.as_view()),
    path("posts/<int:post_id>/comments/<int:comment_id>/", CommentDetail.as_view()),
    path("applications/<int:application_id>/stages/", StageListCreate.as_view()),
    path("applications/<int:application_id>/stages/<int:stage_id>/", StageDetail.as_view()),
    path("applications/<int:application_id>/essays/", EssayListCreate.as_view()),
    path("applications/<int:application_id>/essays/<int:essay_id>/", EssayDetail.as_view()),
    path("applications/<int:application_id>/essay-matches/", EssayMatches.as_view()),
    path("applications/<int:application_id>/essay-feedback/", EssayFeedback.as_view()),
    path("applications/<int:application_id>/interview-notes/", InterviewNoteListCreate.as_view()),
    path("applications/<int:application_id>/interview-notes/<int:note_id>/", InterviewNoteDetail.as_view()),
    path("applications/<int:application_id>/interview-question-sets/", InterviewQuestionSetListCreate.as_view()),
    path("", include(router.urls)),
]

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/", include(api_patterns)),
]

# 배포 서버: 파일이 아닌 화면 주소(/goals, /applications/3 …)는 Vue의 index.html로 보낸다.
# 실제 파일(/assets/… 등)은 WhiteNoise가 먼저 응답한다.
if settings.FRONTEND_DIST:
    def frontend_index(request):
        response = FileResponse(open(Path(settings.FRONTEND_DIST) / "index.html", "rb"))
        response["Cache-Control"] = "no-cache"
        return response

    urlpatterns.append(re_path(r"^(?!api/|admin/|static/).*$", frontend_index))
