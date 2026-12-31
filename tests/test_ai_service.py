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


    def test_groq_retries_project_blocked_model_with_fallback(self):
        from unittest.mock import patch

        class PermissionError(Exception):
            status_code = 403
            body = {"error": {"code": "model_permission_blocked_project"}}

        success = SimpleNamespace(choices=[SimpleNamespace(
            message=SimpleNamespace(content="fallback response", refusal=None)
        )])
        completions = SimpleNamespace(create=Mock(side_effect=[PermissionError("blocked"), success]))
        service = AIService.__new__(AIService)
        service.provider = "Groq"
        service.model = "openai/gpt-oss-120b"
        service.last_error = None
        service.last_error_code = None
        service.client = SimpleNamespace(chat=SimpleNamespace(completions=completions))

        with patch("services.ai_service._get_setting", return_value="openai/gpt-oss-20b"):
            result = service._complete([{"role": "user", "content": "hello"}])

        self.assertEqual(result, "fallback response")
        self.assertEqual(service.model, "openai/gpt-oss-20b")
        self.assertEqual(completions.create.call_count, 2)
        self.assertEqual(completions.create.call_args_list[1].kwargs["model"], "openai/gpt-oss-20b")

    def test_groq_project_permission_error_is_not_misreported_as_invalid_key(self):
        class PermissionError(Exception):
            status_code = 403
            body = {"error": {"code": "model_permission_blocked_project"}}

        service = AIService.__new__(AIService)
        service.provider = "Groq"
        service.model = "openai/gpt-oss-120b"
        service.last_error = None
        service.last_error_code = None
        service._set_provider_error(PermissionError("model blocked"))

        self.assertIn("not an invalid-key error", service.last_error)
        self.assertIn("selected Groq project", service.last_error)
        self.assertNotIn("API key is invalid", service.last_error)

if __name__ == "__main__":
    unittest.main()
