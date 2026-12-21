import unittest
from types import SimpleNamespace
from unittest.mock import Mock
from services.ai_service import AIService

class AIServiceTests(unittest.TestCase):
    def make_service(self, raw):
        service = AIService.__new__(AIService)
        service.provider = "xAI Grok"
        service.model = "grok-4.7"
        service.last_error = None
        service.last_error_code = None
        service.client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(
            create=Mock(return_value=SimpleNamespace(choices=[SimpleNamespace(
                message=SimpleNamespace(content=raw, refusal=None)
            )]))
        )))
        return service

    def test_full_review_uses_one_llm_request_and_returns_llm_summary(self):
        import json
        payload = {"intent":{"purpose":"Adds two numbers"},"errors":{"syntax_errors":[],"logical_errors":[],"runtime_errors":[],"security_issues":[],"summary":"No obvious issues"},"optimized":{"code":"print(1 + 1)","explanation":"No change"},"summary":"The program prints 2 and has no obvious issues."}
        service = self.make_service(json.dumps(payload))
        result = service.analyze_full_code("print(1 + 1)", "python")
        self.assertEqual(result["summary"], payload["summary"])
        self.assertEqual(service.client.chat.completions.create.call_count, 1)
        self.assertEqual(service.client.chat.completions.create.call_args.kwargs["model"], "grok-4.7")

    def test_empty_source_is_rejected(self):
        service = self.make_service("{}")
        with self.assertRaises(ValueError):
            service.analyze_full_code(" ", "python")

    def test_invalid_json_is_reported(self):
        service = self.make_service("not json")
        self.assertIsNone(service.analyze_full_code("print(1)", "python"))
        self.assertIn("valid JSON", service.last_error)

if __name__ == "__main__":
    unittest.main()
