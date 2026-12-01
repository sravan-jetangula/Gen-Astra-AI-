import unittest
from unittest.mock import patch
from services.executor import CodeExecutor

class ExecutorValidationTests(unittest.TestCase):
    def setUp(self):
        self.executor = CodeExecutor(timeout=2)
    def test_rejects_empty_source(self):
        result = self.executor.run(" ", "python")
        self.assertFalse(result["success"])
        self.assertIn("non-empty", result["error"])
    def test_rejects_unsupported_language(self):
        result = self.executor.run("puts 1", "ruby")
        self.assertFalse(result["success"])
        self.assertIn("Unsupported", result["error"])
    def test_rejects_large_source(self):
        result = self.executor.run("x" * 70000, "python")
        self.assertFalse(result["success"])
        self.assertIn("64 KB", result["error"])
    def test_fails_closed_without_docker(self):
        with patch("services.executor.shutil.which", return_value=None):
            result = self.executor.run("print('must not run')", "python")
        self.assertFalse(result["success"])
        self.assertIn("not executed", result["error"])
    def test_js_alias(self):
        with patch("services.executor.shutil.which", return_value=None):
            result = self.executor.run("console.log('x')", "js")
        self.assertIn("Docker CLI", result["error"])

if __name__ == "__main__":
    unittest.main()
