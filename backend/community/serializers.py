from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import Comment, Post


class PublicAuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = ("id", "username")
        read_only_fields = fields


class PostSerializer(serializers.ModelSerializer):
    author = PublicAuthorSerializer(read_only=True)
    comment_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Post
        fields = ("id", "title", "category", "body", "author", "created_at", "comment_count")
        read_only_fields = ("id", "created_at")


class CommentSerializer(serializers.ModelSerializer):
    author = PublicAuthorSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = ("id", "author", "body", "created_at")
        read_only_fields = ("id", "created_at")
