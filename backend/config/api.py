from django.http import JsonResponse
from django.views.csrf import csrf_failure as django_csrf_failure
from rest_framework.views import exception_handler


def api_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is not None and response.status_code == 403:
        detail = response.data.get("detail")
        code = getattr(detail, "code", "permission_denied")
        if str(detail).startswith("CSRF Failed:"):
            code = "csrf_failed"
        response.data["code"] = code
    return response


def csrf_failure(request, reason=""):
    if request.path.startswith("/api/v1/"):
        return JsonResponse({"detail": "CSRF verification failed.", "code": "csrf_failed"}, status=403)
    return django_csrf_failure(request, reason=reason)
