from django.contrib.auth import authenticate, login, logout
from django.middleware.csrf import get_token
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect
from rest_framework.decorators import api_view, permission_classes
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .models import GoalPlanner
from .serializers import GoalPlannerWriteSerializer, LoginSerializer, ProfileSerializer, SignupSerializer


@api_view(["GET"])
@permission_classes([AllowAny])
def csrf_token(request):
    return Response({"csrfToken": get_token(request)})


@api_view(["POST"])
@permission_classes([AllowAny])
@csrf_protect
def signup(request):
    serializer = SignupSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data, status=201)


@api_view(["POST"])
@permission_classes([AllowAny])
@csrf_protect
def sign_in(request):
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = authenticate(request, **serializer.validated_data)
    if user is None:
        raise ValidationError({"detail": "아이디 또는 비밀번호를 확인해 주세요."})
    login(request, user)
    return Response({"id": user.pk, "username": user.username})


@api_view(["POST"])
def sign_out(request):
    logout(request)
    return Response(status=204)


@api_view(["GET", "PATCH"])
def profile(request):
    if request.method == "GET":
        return Response(ProfileSerializer(request.user).data)
    serializer = ProfileSerializer(request.user, data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data)


@never_cache
@api_view(["GET", "PUT"])
def goal_planner(request, user_id):
    if user_id != request.user.pk:
        raise NotFound()

    planners = GoalPlanner.objects.filter(user_id=user_id)
    if request.method == "GET":
        return Response(planners.values("revision", "data").first() or {"revision": 0, "data": None})

    serializer = GoalPlannerWriteSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    revision = serializer.validated_data["revision"]
    data = serializer.validated_data["data"]

    if revision == 0:
        planner, created = GoalPlanner.objects.get_or_create(user_id=user_id, defaults={"data": data})
        if created:
            return Response({"revision": planner.revision})
    else:
        # Keep the comparison and update in one query for simultaneous saves.
        updated = planners.filter(revision=revision).update(data=data, revision=revision + 1)
        if updated:
            return Response({"revision": revision + 1})
        planner = planners.first()

    # A retry may arrive after the previous request committed without a response.
    if planner and planner.data == data:
        return Response({"revision": planner.revision})
    return Response({"revision": planner.revision if planner else 0}, status=409)
