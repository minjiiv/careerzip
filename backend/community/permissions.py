from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsAuthorOrStaffDelete(BasePermission):
    message = "작성자만 수정할 수 있고, 작성자 또는 관리자만 삭제할 수 있습니다."

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        return obj.author_id == request.user.pk or (
            request.method == "DELETE" and request.user.is_staff
        )
