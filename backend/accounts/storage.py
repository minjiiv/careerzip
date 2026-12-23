import json
import re

from rest_framework.decorators import api_view
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.response import Response

from .models import StoredItem

# 저장할 수 있는 기록의 이름. 아무 이름이나 받지 않도록 정해 둔다.
# 자소서 초안은 essay-draft-<지원 번호>-<문항 번호 또는 new>
KEY_PATTERN = re.compile(r"^(goals|aptitude|essay-draft-\d{1,10}-(\d{1,10}|new))$")
PREFIX_PATTERN = re.compile(r"^essay-draft-\d{1,10}-$")
MAX_BYTES = 200_000
MAX_ITEMS = 500


def _data(item):
    return {"key": item.key, "value": item.value, "updated_at": item.updated_at}


def _check_key(key):
    if not KEY_PATTERN.fullmatch(key):
        raise NotFound({"detail": "저장할 수 없는 기록 이름이에요."})


@api_view(["GET"])
def stored_item_list(request):
    prefix = request.query_params.get("prefix", "")
    if not PREFIX_PATTERN.fullmatch(prefix):
        raise ValidationError({"prefix": "essay-draft-<지원 번호>- 형식으로 보내 주세요."})
    items = request.user.stored_items.filter(key__startswith=prefix)
    return Response([_data(item) for item in items])


@api_view(["GET", "PUT", "DELETE"])
def stored_item(request, key):
    _check_key(key)
    items = request.user.stored_items
    if request.method == "GET":
        # 아직 저장한 적이 없는 기록은 빈 값으로 알려 준다.
        item = items.filter(key=key).first()
        return Response(_data(item) if item else {"key": key, "value": None, "updated_at": None})
    if request.method == "DELETE":
        items.filter(key=key).delete()
        return Response(status=204)

    if not isinstance(request.data, dict) or "value" not in request.data:
        raise ValidationError({"value": "저장할 값을 보내 주세요."})
    value = request.data["value"]
    if value is None:
        raise ValidationError({"value": "저장할 값을 보내 주세요."})
    if len(json.dumps(value, ensure_ascii=False).encode()) > MAX_BYTES:
        raise ValidationError({"value": "기록이 너무 커서 저장할 수 없어요."})
    if not items.filter(key=key).exists() and items.count() >= MAX_ITEMS:
        raise ValidationError({"detail": "저장한 기록이 너무 많아요. 오래된 초안을 정리해 주세요."})
    item, _ = StoredItem.objects.update_or_create(
        user=request.user, key=key, defaults={"value": value},
    )
    return Response(_data(item))
