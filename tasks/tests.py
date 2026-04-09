from unittest.mock import patch

from django.test import SimpleTestCase, override_settings

from tasks.utils import _normalize_image_api_url, generate_image


class GenerateImageTests(SimpleTestCase):
    def test_normalize_accepts_base_url(self):
        self.assertEqual(
            _normalize_image_api_url("https://example.ngrok-free.app"),
            "https://example.ngrok-free.app/generate",
        )

    def test_normalize_keeps_generate_endpoint(self):
        self.assertEqual(
            _normalize_image_api_url("https://example.ngrok-free.app/generate"),
            "https://example.ngrok-free.app/generate",
        )

    @override_settings(FLASK_API_URL="https://example.ngrok-free.app")
    @patch("tasks.utils.requests.post")
    def test_generate_image_uses_normalized_url_and_ngrok_header(self, mock_post):
        mock_post.return_value.status_code = 200
        mock_post.return_value.content = b"png"
        mock_post.return_value.headers = {"Content-Type": "image/png"}

        generate_image("draw a cat")

        mock_post.assert_called_once_with(
            "https://example.ngrok-free.app/generate",
            json={"prompt": "draw a cat"},
            headers={
                "ngrok-skip-browser-warning": "true",
                "Accept": "image/*,application/octet-stream,application/json,text/plain",
            },
            timeout=300,
        )
