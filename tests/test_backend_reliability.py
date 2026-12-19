"""Regression tests for AI-provider diagnostics, PDF export and sandbox failures."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from services.groq_service import GroqAIService
from services.pdf_generator import PDFReportGenerator
from services.executor import CodeExecutor


class FakeCompletions:
    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        if self.error:
            raise self.error
        return self.response


class BackendReliabilityTests(unittest.TestCase):
    def make_service(self, model="openai/gpt-oss-120b", completions=None):
        service = GroqAIService.__new__(GroqAIService)
        service.model = model
        service.client = SimpleNamespace(
            chat=SimpleNamespace(completions=completions or FakeCompletions(
                response=SimpleNamespace(choices=[
                    SimpleNamespace(message=SimpleNamespace(content='{"ok": true}', refusal=None))
                ])
            ))
        )
        service.last_error = None
        service.last_error_code = None
        return service

    def test_gpt_oss_request_omits_unsupported_sampling_controls(self):
        completions = FakeCompletions(response=SimpleNamespace(choices=[
            SimpleNamespace(message=SimpleNamespace(content='{"ok": true}', refusal=None))
        ]))
        service = self.make_service(completions=completions)
        result = service._make_api_call([{"role": "user", "content": "hello"}], json_mode=True)
        self.assertEqual(result, '{"ok": true}')
        args = completions.calls[0]
        self.assertNotIn("temperature", args)
        self.assertNotIn("top_p", args)
        self.assertEqual(args["reasoning_format"], "hidden")
        self.assertEqual(args["response_format"], {"type": "json_object"})

    def test_rate_limit_error_is_actionable(self):
        class RateLimitError(Exception):
            status_code = 429
            message = "Request limit reached for this model"

        service = self.make_service(completions=FakeCompletions(error=RateLimitError()))
        result = service._make_api_call([{"role": "user", "content": "hello"}])
        self.assertIsNone(result)
        self.assertEqual(service.last_error_code, "429")
        self.assertIn("rate limit/quota", service.last_error.lower())
        self.assertIn("GROQ_MODEL", service.last_error)

    def test_invalid_json_is_reported(self):
        service = self.make_service(completions=FakeCompletions(response=SimpleNamespace(choices=[
            SimpleNamespace(message=SimpleNamespace(content="not json", refusal=None))
        ])))
        result = service._structured_response([{"role": "user", "content": "hello"}])
        self.assertIsNone(result)
        self.assertIn("not valid JSON", service.last_error)

    def test_pdf_export_handles_markup_and_latin_unicode(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            destination = Path(temp_dir) / "review.pdf"
            PDFReportGenerator().generate_report(
                filename=str(destination),
                code='print("<tag> café")\nvalue = 2 < 5',
                language="python",
                intent_analysis={"purpose": "Prints café and checks a comparison."},
                error_analysis={"syntax_errors": [], "logical_errors": [], "runtime_errors": [], "security_issues": []},
            )
            content = destination.read_bytes()
            self.assertTrue(content.startswith(b"%PDF"))
            self.assertGreater(len(content), 1000)

    def test_executor_fails_clearly_when_docker_is_missing(self):
        with patch("services.executor.shutil.which", return_value=None):
            result = CodeExecutor().execute("print('hello')", "python")
        self.assertFalse(result["success"])
        self.assertIn("Docker CLI is not installed", result["error"])
        self.assertEqual(result["sandbox"], "docker")


if __name__ == "__main__":
    unittest.main()
