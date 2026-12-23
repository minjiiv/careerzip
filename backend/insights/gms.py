"""Server-only, single-attempt JSON calls to the SSAFY GMS OpenAI proxy."""
import json

from django.conf import settings
import requests
from rest_framework.exceptions import APIException


CHAT_URL = "https://gms.ssafy.io/gmsapi/api.openai.com/v1/chat/completions"


class AIServiceError(APIException):
    status_code = 502
    default_detail = {"detail": "AI 응답을 확인하지 못했습니다. 잠시 후 다시 시도해 주세요.", "code": "ai_error"}


class AITimeout(AIServiceError):
    status_code = 504
    default_detail = {"detail": "AI 응답 시간이 초과되었습니다. 다시 시도해 주세요.", "code": "ai_timeout"}


def reject_constant(value):
    raise ValueError("Non-finite JSON constant.")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Repeated JSON key.")
        result[key] = value
    return result


def generate_json(instruction, payload):
    key = settings.GMS_API_KEY.strip()
    model = settings.GMS_MODEL.strip()
    if not key or not model:
        raise AIServiceError({"detail": "서버의 AI 키와 사용 모델 설정이 필요합니다.", "code": "ai_not_configured"})
    try:
        response = requests.post(
            CHAT_URL,
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            json={
                "model": model,
                "messages": [
                    {"role": "system", "content": instruction},
                    {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
                ],
                "response_format": {"type": "json_object"},
                "max_completion_tokens": 3000,
            },
            timeout=(5, settings.GMS_TIMEOUT_SECONDS), allow_redirects=False,
        )
        if response.status_code != 200:
            raise AIServiceError()
        envelope = response.json()
        choices = envelope["choices"]
        if not isinstance(choices, list) or len(choices) != 1 or choices[0]["finish_reason"] != "stop":
            raise AIServiceError()
        message = choices[0]["message"]
        content = message["content"]
        if message.get("refusal") or not isinstance(content, str) or len(content) > 100_000:
            raise AIServiceError()
        result = json.loads(content, object_pairs_hook=unique_object, parse_constant=reject_constant)
        if not isinstance(result, dict):
            raise AIServiceError()
        return result
    except requests.Timeout:
        raise AITimeout() from None
    except (requests.RequestException, ValueError, TypeError, KeyError, IndexError):
        # Do not propagate provider bodies, request headers, URLs or user text.
        raise AIServiceError() from None
