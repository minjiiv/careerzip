import json
from unittest.mock import Mock, patch

from django.test import SimpleTestCase, override_settings
import requests

from .gms import AIServiceError, AITimeout, CHAT_URL, generate_json


@override_settings(GMS_API_KEY="fake-test-key", GMS_MODEL="fake-test-model", GMS_TIMEOUT_SECONDS=25)
class GMSClientTests(SimpleTestCase):
    def response(self, content='{"ok":true}', **choice):
        return Mock(status_code=200, json=Mock(return_value={"choices": [{
            "finish_reason": "stop", "message": {"content": content}, **choice,
        }]}))

    @patch("insights.gms.requests.post")
    def test_single_request_has_json_mode_timeouts_and_no_redirects(self, post):
        post.return_value = self.response()
        self.assertEqual(generate_json("JSON only", {"question": "example"}), {"ok": True})
        post.assert_called_once()
        args, kwargs = post.call_args
        self.assertEqual(args[0], CHAT_URL)
        self.assertEqual(kwargs["headers"]["Authorization"], "Bearer fake-test-key")
        self.assertEqual(kwargs["timeout"], (5, 25))
        self.assertFalse(kwargs["allow_redirects"])
        self.assertEqual(kwargs["json"]["model"], "fake-test-model")
        self.assertEqual(kwargs["json"]["response_format"], {"type": "json_object"})
        self.assertEqual(json.loads(kwargs["json"]["messages"][1]["content"]), {"question": "example"})

    @patch("insights.gms.requests.post")
    def test_unconfigured_key_or_model_never_calls_provider(self, post):
        for config in ({"GMS_API_KEY": ""}, {"GMS_MODEL": " "}):
            with self.subTest(config=list(config)), override_settings(**config):
                with self.assertRaises(AIServiceError) as error:
                    generate_json("JSON", {})
                self.assertEqual(error.exception.detail["code"], "ai_not_configured")
        post.assert_not_called()

    @patch("insights.gms.requests.post")
    def test_timeout_and_connection_errors_do_not_leak_provider_details_or_retry(self, post):
        for exception, expected in ((requests.Timeout, AITimeout), (requests.ConnectionError, AIServiceError)):
            post.reset_mock()
            post.side_effect = exception("private-payload Bearer fake-test-key")
            with self.assertRaises(expected) as error:
                generate_json("JSON", {})
            self.assertNotIn("private-payload", str(error.exception))
            self.assertNotIn("fake-test-key", str(error.exception))
            post.assert_called_once()

    @patch("insights.gms.requests.post")
    def test_http_errors_and_redirects_are_generic_502(self, post):
        for status in (302, 401, 403, 429, 500):
            post.return_value = Mock(status_code=status)
            with self.subTest(status=status), self.assertRaises(AIServiceError):
                generate_json("JSON", {})
            post.return_value.json.assert_not_called()

    @patch("insights.gms.requests.post")
    def test_invalid_envelopes_refusals_and_truncation_are_rejected(self, post):
        for envelope in ({}, {"choices": []}, {"choices": [None]}, {"choices": "invalid"}):
            post.return_value = Mock(status_code=200, json=Mock(return_value=envelope))
            with self.subTest(envelope=envelope), self.assertRaises(AIServiceError):
                generate_json("JSON", {})
        for response in (
            self.response(finish_reason="length"),
            self.response(message={"refusal": "refused", "content": "{}"}),
            self.response(message={"content": None}),
            Mock(status_code=200, json=Mock(side_effect=ValueError("private response"))),
        ):
            post.return_value = response
            with self.assertRaises(AIServiceError):
                generate_json("JSON", {})

    @patch("insights.gms.requests.post")
    def test_only_unambiguous_json_objects_are_accepted(self, post):
        for content in ('```json\n{}\n```', '[]', '{"a":NaN}', '{"a":1,"a":2}', '{', 'x' * 100_001):
            post.return_value = self.response(content)
            with self.subTest(length=len(content)), self.assertRaises(AIServiceError):
                generate_json("JSON", {})
