from django.http import JsonResponse
from django.views.csrf import csrf_failure as django_csrf_failure
from rest_framework.views import exception_handler

CSRF_FAILED_MESSAGE = "CSRF 검증에 실패했습니다. 페이지를 새로고침한 뒤 다시 시도해 주세요."


def api_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is not None and response.status_code == 403:
        detail = response.data.get("detail")
        code = getattr(detail, "code", "permission_denied")
        # DRF의 CSRF 실패 문구는 번역되지 않으므로 직접 한국어로 바꾼다.
        if str(detail).startswith("CSRF Failed:"):
            code = "csrf_failed"
            response.data["detail"] = CSRF_FAILED_MESSAGE
        response.data["code"] = code
    return response


def csrf_failure(request, reason=""):
    if request.path.startswith("/api/v1/"):
        return JsonResponse({"detail": CSRF_FAILED_MESSAGE, "code": "csrf_failed"}, status=403)
    return django_csrf_failure(request, reason=reason)
