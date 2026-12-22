from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from rest_framework.test import APIClient, APITestCase

from .models import Comment, Post


class CommunityAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = get_user_model().objects.create_user(
            username="writer", email="private@example.com", major="비공개 전공",
            skills=["비공개 기술"], goal="비공개 목표",
        )
        cls.other = get_user_model().objects.create_user(username="other")
        cls.staff = get_user_model().objects.create_user(username="moderator", is_staff=True)
        cls.post = Post.objects.create(
            author=cls.author, title="채용 정보", category="information", body="한글 본문 검색",
        )
        cls.other_post = Post.objects.create(
            author=cls.other, title="면접 질문", category="question", body="면접 준비",
        )
        cls.comment = Comment.objects.create(author=cls.author, post=cls.post, body="작성자 댓글")

    @property
    def post_url(self):
        return f"/api/v1/posts/{self.post.pk}/"

    @property
    def comments_url(self):
        return f"{self.post_url}comments/"

    @property
    def comment_url(self):
        return f"{self.comments_url}{self.comment.pk}/"

    def test_public_read_search_and_minimal_author_information(self):
        response = self.client.get("/api/v1/posts/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 2)
        self.assertEqual([p["id"] for p in response.data["results"]], [self.other_post.pk, self.post.pk])
        for query in (" 채용 ", "한글 본문", "100%_없는값", "' OR 1=1 --"):
            response = self.client.get("/api/v1/posts/", {"q": query})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.data["count"], 1 if query.strip() in ("채용", "한글 본문") else 0)
        detail = self.client.get(self.post_url)
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(set(detail.data), {"id", "title", "category", "body", "author", "created_at", "comment_count"})
        self.assertEqual(detail.data["author"], {"id": self.author.pk, "username": "writer"})
        comments = self.client.get(self.comments_url)
        self.assertEqual(comments.status_code, 200)
        self.assertEqual(comments.data["count"], 1)
        self.assertEqual(set(comments.data["results"][0]), {"id", "author", "body", "created_at"})
        self.assertEqual(comments.data["results"][0]["author"], detail.data["author"])

    def test_category_combines_with_search_and_comment_counts_follow_mutations(self):
        response = self.client.get("/api/v1/posts/", {"category": " information ", "q": "한글"})
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["comment_count"], 1)
        self.assertEqual(self.client.get("/api/v1/posts/", {"category": "question", "q": "한글"}).data["count"], 0)
        self.assertEqual(self.client.get("/api/v1/posts/", {"category": "not-a-category"}).data["count"], 0)
        self.client.force_authenticate(self.author)
        added = self.client.post(self.comments_url, {"body": "추가 댓글"}, format="json")
        self.assertEqual(added.status_code, 201)
        self.assertEqual(self.client.get(self.post_url).data["comment_count"], 2)
        self.client.delete(f"{self.comments_url}{added.data['id']}/")
        self.assertEqual(self.client.get(self.post_url).data["comment_count"], 1)
        empty = self.client.get(f"/api/v1/posts/{self.other_post.pk}/")
        self.assertEqual(empty.data["comment_count"], 0)

    def test_create_ignores_forged_author_ids_timestamps_and_comment_parent(self):
        self.client.force_authenticate(self.other)
        response = self.client.post("/api/v1/posts/", {
            "id": self.post.pk, "title": "새 게시글", "category": "review", "body": "공개 내용",
            "author": {"id": self.author.pk}, "created_at": "2000-01-01T00:00:00Z",
        }, format="json")
        self.assertEqual(response.status_code, 201)
        created = Post.objects.get(pk=response.data["id"])
        self.assertNotEqual(created.pk, self.post.pk)
        self.assertEqual(created.author, self.other)
        self.assertNotEqual(created.created_at.year, 2000)
        response = self.client.post(self.comments_url, {
            "body": "새 댓글", "author": self.author.pk, "post": self.other_post.pk,
        }, format="json")
        self.assertEqual(response.status_code, 201)
        comment = Comment.objects.get(pk=response.data["id"])
        self.assertEqual(comment.author, self.other)
        self.assertEqual(comment.post, self.post)

    def test_post_permissions_author_edits_staff_only_deletes(self):
        for actor, expected_patch, expected_delete in (
            (self.author, 200, 204), (self.other, 403, 403), (self.staff, 403, 204),
        ):
            with self.subTest(actor=actor.username):
                post = Post.objects.create(author=self.author, title="원본", category="free", body="본문")
                url = f"/api/v1/posts/{post.pk}/"
                self.client.force_authenticate(actor)
                response = self.client.patch(url, {"title": "수정됨"}, format="json")
                self.assertEqual(response.status_code, expected_patch)
                post.refresh_from_db()
                self.assertEqual(post.title, "수정됨" if expected_patch == 200 else "원본")
                if expected_patch == 403:
                    self.assertEqual(response.data["code"], "permission_denied")
                response = self.client.delete(url)
                self.assertEqual(response.status_code, expected_delete)
                self.assertEqual(Post.objects.filter(pk=post.pk).exists(), expected_delete != 204)
                if expected_delete == 204:
                    self.assertEqual(response.content, b"")

    def test_comment_permissions_author_edits_staff_only_deletes(self):
        for actor, expected_patch, expected_delete in (
            (self.author, 200, 204), (self.other, 403, 403), (self.staff, 403, 204),
        ):
            with self.subTest(actor=actor.username):
                comment = Comment.objects.create(author=self.author, post=self.post, body="원본")
                url = f"{self.comments_url}{comment.pk}/"
                self.client.force_authenticate(actor)
                response = self.client.patch(url, {"body": "수정됨"}, format="json")
                self.assertEqual(response.status_code, expected_patch)
                comment.refresh_from_db()
                self.assertEqual(comment.body, "수정됨" if expected_patch == 200 else "원본")
                if expected_patch == 403:
                    self.assertEqual(response.data["code"], "permission_denied")
                response = self.client.delete(url)
                self.assertEqual(response.status_code, expected_delete)
                self.assertEqual(Comment.objects.filter(pk=comment.pk).exists(), expected_delete != 204)
                if expected_delete == 204:
                    self.assertEqual(response.content, b"")

    def test_staff_can_edit_own_content_and_author_cannot_reassign_ownership(self):
        self.client.force_authenticate(self.staff)
        post = Post.objects.create(author=self.staff, title="관리자 글", category="free", body="본문")
        url = f"/api/v1/posts/{post.pk}/"
        response = self.client.patch(url, {"title": "수정", "author": self.other.pk}, format="json")
        self.assertEqual(response.status_code, 200)
        post.refresh_from_db()
        self.assertEqual(post.author, self.staff)
        self.client.force_authenticate(self.author)
        response = self.client.patch(self.comment_url, {
            "body": "댓글 수정", "author": self.other.pk, "post": self.other_post.pk,
        }, format="json")
        self.assertEqual(response.status_code, 200)
        self.comment.refresh_from_db()
        self.assertEqual(self.comment.author, self.author)
        self.assertEqual(self.comment.post, self.post)

    def test_all_anonymous_writes_are_rejected_without_mutation(self):
        for method, url, payload in (
            ("post", "/api/v1/posts/", {"title": "새 글", "category": "free", "body": "내용"}),
            ("patch", self.post_url, {"title": "변조"}), ("delete", self.post_url, None),
            ("post", self.comments_url, {"body": "새 댓글"}),
            ("patch", self.comment_url, {"body": "변조"}), ("delete", self.comment_url, None),
        ):
            with self.subTest(method=method, url=url):
                response = getattr(self.client, method)(url, payload, format="json")
                self.assertEqual(response.status_code, 403)
                self.assertEqual(response.data["code"], "not_authenticated")
        self.assertEqual(Post.objects.count(), 2)
        self.assertEqual(Comment.objects.count(), 1)
        self.post.refresh_from_db()
        self.comment.refresh_from_db()
        self.assertEqual(self.post.title, "채용 정보")
        self.assertEqual(self.comment.body, "작성자 댓글")

    def test_session_csrf_is_required_for_all_six_write_operations(self):
        client = APIClient(enforce_csrf_checks=True)
        client.force_login(self.author)
        token = client.get("/api/v1/auth/csrf/").data["csrfToken"]
        for method, url, payload, expected in (
            ("post", "/api/v1/posts/", {"title": "새 글", "category": "free", "body": "내용"}, 201),
            ("patch", self.post_url, {"title": "수정됨"}, 200),
            ("post", self.comments_url, {"body": "새 댓글"}, 201),
            ("patch", self.comment_url, {"body": "수정됨"}, 200),
            ("delete", self.comment_url, None, 204), ("delete", self.post_url, None, 204),
        ):
            with self.subTest(method=method, url=url):
                response = getattr(client, method)(url, payload, format="json")
                self.assertEqual(response.status_code, 403)
                self.assertEqual(response.data["code"], "csrf_failed")
                response = getattr(client, method)(url, payload, format="json", HTTP_X_CSRFTOKEN=token)
                self.assertEqual(response.status_code, expected)

    def test_validation_rejects_missing_blank_null_and_oversized_fields(self):
        self.client.force_authenticate(self.author)
        valid = {"title": "글", "category": "free", "body": "본문"}
        for field in valid:
            for value in (None, "", "   "):
                with self.subTest(field=field, value=value):
                    response = self.client.post("/api/v1/posts/", {**valid, field: value}, format="json")
                    self.assertEqual(response.status_code, 400)
                    self.assertIn(field, response.data)
        for field, value in (("title", "가" * 201), ("category", "a" * 51)):
            self.assertEqual(self.client.patch(self.post_url, {field: value}, format="json").status_code, 400)
        self.assertEqual(self.client.post("/api/v1/posts/", {}, format="json").status_code, 400)
        for payload in ({}, {"body": None}, {"body": "   "}):
            self.assertEqual(self.client.post(self.comments_url, payload, format="json").status_code, 400)
        self.assertEqual(self.client.patch(self.comment_url, {"body": ""}, format="json").status_code, 400)

    def test_missing_posts_comments_and_mismatched_parent_return_404(self):
        self.assertEqual(self.client.get("/api/v1/posts/999999/").status_code, 404)
        self.assertEqual(self.client.get("/api/v1/posts/999999/comments/").status_code, 404)
        for actor in (self.author, self.staff):
            self.client.force_authenticate(actor)
            for method in ("patch", "delete"):
                for url in (
                    f"/api/v1/posts/{self.other_post.pk}/comments/{self.comment.pk}/",
                    f"{self.comments_url}999999/", "/api/v1/posts/999999/",
                ):
                    with self.subTest(actor=actor.username, method=method, url=url):
                        self.assertEqual(getattr(self.client, method)(url, {}, format="json").status_code, 404)
        response = self.client.post("/api/v1/posts/999999/comments/", {"body": "내용"}, format="json")
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Comment.objects.filter(pk=self.comment.pk).exists())

    def test_unsupported_methods_return_405(self):
        self.client.force_authenticate(self.author)
        for method, url in (
            ("put", self.post_url), ("post", self.post_url), ("delete", "/api/v1/posts/"),
            ("patch", self.comments_url), ("delete", self.comments_url),
            ("get", self.comment_url), ("head", self.comment_url),
            ("post", self.comment_url), ("put", self.comment_url),
        ):
            with self.subTest(method=method, url=url):
                self.assertEqual(getattr(self.client, method)(url, {}, format="json").status_code, 405)

    def test_post_deletion_cascades_only_its_comments(self):
        preserved = Comment.objects.create(post=self.other_post, author=self.other, body="남길 댓글")
        self.client.force_authenticate(self.staff)
        self.assertEqual(self.client.delete(self.post_url).status_code, 204)
        self.assertFalse(Comment.objects.filter(pk=self.comment.pk).exists())
        self.assertTrue(Comment.objects.filter(pk=preserved.pk).exists())
        self.assertTrue(get_user_model().objects.filter(pk=self.author.pk).exists())

    def test_post_and_comment_pagination_have_stable_order(self):
        for index in range(21):
            Post.objects.create(author=self.author, title=f"페이지 {index}", category="free", body="본문")
            Comment.objects.create(author=self.author, post=self.post, body=f"댓글 {index}")
        for url, count, reverse in (("/api/v1/posts/", 23, True), (self.comments_url, 22, False)):
            first = self.client.get(url)
            second = self.client.get(url, {"page": 2})
            self.assertEqual(first.status_code, 200)
            self.assertEqual(second.status_code, 200)
            self.assertEqual(first.data["count"], count)
            self.assertEqual(len(first.data["results"]), 20)
            self.assertEqual(len(second.data["results"]), count - 20)
            ids = [item["id"] for item in first.data["results"] + second.data["results"]]
            self.assertEqual(ids, sorted(set(ids), reverse=reverse))
            self.assertTrue(first.data["next"])
            self.assertIsNone(second.data["next"])


class CommunityFixtureTests(APITestCase):
    def test_fixture_load_and_public_reads_on_empty_database_and_reload(self):
        self.assertEqual(get_user_model().objects.count(), 0)
        self.assertEqual(Post.objects.count(), 0)
        self.assertEqual(Comment.objects.count(), 0)
        for _ in range(2):
            call_command("loaddata", "community_sample", stdout=StringIO())
            self.assertEqual(get_user_model().objects.count(), 2)
            self.assertEqual(Post.objects.count(), 2)
            self.assertEqual(Comment.objects.count(), 3)
            for user in get_user_model().objects.all():
                self.assertFalse(user.has_usable_password())
                self.assertFalse(user.is_staff)
                self.assertFalse(user.is_superuser)
            posts = self.client.get("/api/v1/posts/")
            self.assertEqual(posts.status_code, 200)
            self.assertEqual(posts.data["count"], 2)
            self.assertEqual(self.client.get("/api/v1/posts/", {"q": "공공기관"}).data["count"], 1)
            for post_id, author_name, comment_count in (
                (100001, "careerzip_sample_writer", 1), (100002, "careerzip_sample_reader", 2),
            ):
                post = self.client.get(f"/api/v1/posts/{post_id}/")
                self.assertEqual(post.status_code, 200)
                self.assertEqual(post.data["author"]["username"], author_name)
                self.assertEqual(set(post.data["author"]), {"id", "username"})
                comments = self.client.get(f"/api/v1/posts/{post_id}/comments/")
                self.assertEqual(comments.status_code, 200)
                self.assertEqual(comments.data["count"], comment_count)
