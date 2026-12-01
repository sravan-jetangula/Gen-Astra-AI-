import json
import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from services.groq_service import GroqAIService


class GroqServiceTests(unittest.TestCase):
    def setUp(self):
        self.service = GroqAIService()
        self.service.model = "openai/gpt-oss-120b"

    def test_json_mode_uses_gpt_oss_reasoning_format(self):
        captured = {}
        self.service.client = SimpleNamespace(
            chat=SimpleNamespace(
                completions=SimpleNamespace(
                    create=lambda **kwargs: (
                        captured.update(kwargs)
                        or SimpleNamespace(
                            choices=[SimpleNamespace(message=SimpleNamespace(content='{"ok": true}'))]
                        )
                    )
                )
            )
        )
        response = self.service._make_api_call(
            [{"role": "user", "content": "return json"}],
            json_mode=True,
            max_tokens=1234,
        )
        self.assertEqual(response, '{"ok": true}')
        self.assertEqual(captured["max_completion_tokens"], 1234)
        self.assertEqual(captured["reasoning_format"], "hidden")
        self.assertEqual(captured["response_format"], {"type": "json_object"})

    def test_error_findings_are_normalized_and_bounded(self):
        self.service._make_api_call = Mock(return_value=json.dumps({
            "syntax_errors": ["simple finding", {"line": 5, "error": "x" * 3000, "fix": "y"}],
            "logical_errors": "not-a-list",
            "runtime_errors": [],
            "security_issues": [{"line": 8, "error": "unsafe", "severity": "HIGH"}],
            "summary": "z" * 5000,
        }))
        result = self.service.detect_errors("print(1)", "python")
        self.assertEqual(len(result["syntax_errors"]), 2)
        self.assertIsInstance(result["syntax_errors"][0], dict)
        self.assertLessEqual(len(result["syntax_errors"][1]["error"]), 2000)
        self.assertEqual(result["logical_errors"], [])
        self.assertEqual(result["security_issues"][0]["severity"], "high")
        self.assertLessEqual(len(result["summary"]), 4000)

    def test_rejects_empty_code(self):
        with self.assertRaises(ValueError):
            self.service.analyze_code_intent("", "python")


if __name__ == "__main__":
    unittest.main()
