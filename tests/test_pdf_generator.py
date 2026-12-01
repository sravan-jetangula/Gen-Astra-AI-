import tempfile
import unittest
from pathlib import Path

from services.pdf_generator import PDFReportGenerator


class PDFReportTests(unittest.TestCase):
    def test_untrusted_llm_text_does_not_break_report_generation(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = str(Path(temp_dir) / "review.pdf")
            generator = PDFReportGenerator()
            result = generator.generate_report(
                filename=path,
                code="print('<tag> & value')",
                language="python",
                intent_analysis={"purpose": "<b>not markup</b> & should be escaped"},
                error_analysis={
                    "logical_errors": [{
                        "line": "<2>",
                        "error": "<img src=x> & malformed output",
                        "fix": "<script>alert(1)</script>",
                    }],
                    "security_issues": [{
                        "line": 4,
                        "error": "Potential injection <unsafe>",
                        "fix": "Validate & encode input",
                    }],
                },
            )
            self.assertEqual(result, path)
            self.assertTrue(Path(path).is_file())
            self.assertGreater(Path(path).stat().st_size, 100)


if __name__ == "__main__":
    unittest.main()
