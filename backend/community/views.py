from django.db.models import Count, Q
from django.shortcuts import get_object_or_404
from rest_framework import generics, viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly

from .models import Comment, Post
from .permissions import IsAuthorOrStaffDelete
from .serializers import CommentSerializer, PostSerializer


class PostViewSet(viewsets.ModelViewSet):
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrStaffDelete]
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_queryset(self):
        queryset = Post.objects.select_related("author").annotate(comment_count=Count("comments")).order_by("-created_at", "-id")
        if self.action == "list" and (query := self.request.query_params.get("q", "").strip()):
            queryset = queryset.filter(Q(title__icontains=query) | Q(body__icontains=query))
        if self.action == "list" and (category := self.request.query_params.get("category", "").strip()):
            queryset = queryset.filter(category=category)
        return queryset

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class CommentListCreate(generics.ListCreateAPIView):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    http_method_names = ["get", "post", "head", "options"]

    def get_post(self):
        return get_object_or_404(Post, pk=self.kwargs["post_id"])

    def get_queryset(self):
        return self.get_post().comments.select_related("author").order_by("created_at", "id")

    def perform_create(self, serializer):
        serializer.save(author=self.request.user, post=self.get_post())


class CommentDetail(generics.UpdateAPIView, generics.DestroyAPIView):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrStaffDelete]
    lookup_url_kwarg = "comment_id"
    http_method_names = ["patch", "delete", "options"]

    def get_queryset(self):
        return Comment.objects.select_related("author").filter(post_id=self.kwargs["post_id"])
