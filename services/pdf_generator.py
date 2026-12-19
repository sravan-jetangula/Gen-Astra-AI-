"""Generate readable PDF code-review reports with Unicode-safe fonts."""
from __future__ import annotations

import os
import textwrap
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional
from xml.sax.saxutils import escape

import reportlab
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
)


def _register_fonts() -> tuple[str, str]:
    """Use ReportLab's bundled Vera fonts; no OS-specific font dependency."""
    regular_name, bold_name = "GenAstraVera", "GenAstraVera-Bold"
    font_dir = Path(reportlab.__file__).parent / "fonts"
    regular_path = font_dir / "Vera.ttf"
    bold_path = font_dir / "VeraBd.ttf"
    if regular_path.exists() and bold_path.exists():
        if regular_name not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(regular_name, str(regular_path)))
        if bold_name not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(bold_name, str(bold_path)))
        return regular_name, bold_name
    return "Helvetica", "Helvetica-Bold"


def _as_text(value, default: str = "") -> str:
    if value is None:
        return default
    if isinstance(value, (dict, list, tuple)):
        return str(value)
    return str(value)


def _wrapped_code(value: str, width: int = 104) -> str:
    """Wrap long source lines so they stay inside the printable page width."""
    output = []
    for line in _as_text(value).splitlines() or [""]:
        if not line:
            output.append("")
            continue
        wrapped = textwrap.wrap(
            line,
            width=width,
            subsequent_indent="       ",
            break_long_words=True,
            break_on_hyphens=False,
            replace_whitespace=False,
            drop_whitespace=False,
        )
        output.extend(wrapped or [""])
    return "\n".join(output)


class PDFReportGenerator:
    """Create a self-contained PDF report without relying on host fonts."""

    def __init__(self):
        regular, bold = _register_fonts()
        self.styles = getSampleStyleSheet()
        self.styles.add(ParagraphStyle(
            name="GenAstraTitle",
            parent=self.styles["Title"],
            fontName=bold,
            fontSize=23,
            leading=29,
            textColor=colors.HexColor("#243b68"),
            alignment=TA_CENTER,
            spaceAfter=8,
        ))
        self.styles.add(ParagraphStyle(
            name="GenAstraHeading",
            parent=self.styles["Heading1"],
            fontName=bold,
            fontSize=15,
            leading=20,
            textColor=colors.HexColor("#344f83"),
            spaceBefore=10,
            spaceAfter=8,
        ))
        self.styles.add(ParagraphStyle(
            name="GenAstraBody",
            parent=self.styles["BodyText"],
            fontName=regular,
            fontSize=9,
            leading=13,
            textColor=colors.HexColor("#202938"),
            spaceAfter=5,
            wordWrap="LTR",
        ))
        self.styles.add(ParagraphStyle(
            name="GenAstraCode",
            parent=self.styles["Code"],
            fontName=regular,
            fontSize=7,
            leading=9,
            textColor=colors.HexColor("#172033"),
            backColor=colors.HexColor("#f2f5fa"),
            borderColor=colors.HexColor("#d7deea"),
            borderWidth=0.4,
            borderPadding=6,
            leftIndent=4,
            rightIndent=4,
            spaceBefore=4,
            spaceAfter=7,
        ))

    def _paragraph(self, value, style="GenAstraBody", default=""):
        return Paragraph(escape(_as_text(value, default)).replace("\n", "<br/>"), self.styles[style])

    def _code_block(self, value):
        return Preformatted(_wrapped_code(_as_text(value)), self.styles["GenAstraCode"])

    def generate_report(
        self,
        filename: str,
        code: str,
        language: str,
        intent_analysis: Optional[Dict] = None,
        error_analysis: Optional[Dict] = None,
        optimized_code: Optional[str] = None,
        execution_result: Optional[Dict] = None,
    ) -> str:
        if not isinstance(filename, str) or not filename.strip():
            raise ValueError("A destination filename is required.")
        if not isinstance(code, str) or not code.strip():
            raise ValueError("Source code is required to generate a report.")

        destination = Path(filename)
        destination.parent.mkdir(parents=True, exist_ok=True)
        doc = SimpleDocTemplate(
            str(destination),
            pagesize=A4,
            rightMargin=17 * mm,
            leftMargin=17 * mm,
            topMargin=16 * mm,
            bottomMargin=16 * mm,
            title="Gen Astra AI - Code Review Report",
            author="Gen Astra AI",
        )
        story = [
            self._paragraph("Gen Astra AI", "GenAstraTitle"),
            self._paragraph("Code Review Report", "GenAstraHeading"),
            self._paragraph(f"Generated: {datetime.now().astimezone().strftime('%d %b %Y, %I:%M %p %Z')}"),
            self._paragraph(f"Language: {_as_text(language, 'Unknown').upper()}"),
            Spacer(1, 5 * mm),
            self._paragraph("Contents", "GenAstraHeading"),
        ]
        sections = ["Original source code"]
        if intent_analysis:
            sections.append("Code intent analysis")
        if error_analysis:
            sections.append("Issue detection")
        if optimized_code:
            sections.append("Suggested optimized code")
        if execution_result:
            sections.append("Execution results")
        sections.append("Recommendations")
        for index, section in enumerate(sections, 1):
            story.append(self._paragraph(f"{index}. {section}"))
        story.extend([PageBreak(), self._paragraph("1. Original source code", "GenAstraHeading"), self._code_block(code)])

        if intent_analysis:
            story.extend([PageBreak(), self._paragraph("Code intent analysis", "GenAstraHeading")])
            for key, label in (
                ("purpose", "Purpose"),
                ("input", "Expected input"),
                ("output", "Expected output"),
                ("time_complexity", "Time complexity"),
                ("space_complexity", "Space complexity"),
                ("process", "How it works"),
                ("assumptions", "Assumptions"),
                ("confidence", "Confidence"),
            ):
                if intent_analysis.get(key) not in (None, "", [], {}):
                    story.append(self._paragraph(f"{label}: {_as_text(intent_analysis[key])}"))

        if error_analysis:
            story.extend([PageBreak(), self._paragraph("Issue detection", "GenAstraHeading")])
            issue_keys = (
                ("syntax_errors", "Syntax issues"),
                ("logical_errors", "Logic issues"),
                ("runtime_errors", "Runtime risks"),
                ("security_issues", "Security findings"),
            )
            total = sum(
                len(error_analysis.get(key, []))
                for key, _ in issue_keys
                if isinstance(error_analysis.get(key), list)
            )
            story.append(self._paragraph(f"Findings reported: {total}"))
            for key, label in issue_keys:
                items = error_analysis.get(key, [])
                if not isinstance(items, list):
                    continue
                if items:
                    story.append(self._paragraph(label, "GenAstraHeading"))
                for item in items[:50]:
                    if not isinstance(item, dict):
                        item = {"error": _as_text(item)}
                    story.append(self._paragraph(
                        f"Line {item.get('line', '?')} | {item.get('severity', 'unknown')}: {item.get('error', 'Finding')}"
                    ))
                    if item.get("fix"):
                        story.append(self._paragraph(f"Suggested fix: {item['fix']}"))
            if error_analysis.get("summary"):
                story.append(self._paragraph(f"Summary: {error_analysis['summary']}"))

        if optimized_code:
            story.extend([
                PageBreak(),
                self._paragraph("Suggested optimized code", "GenAstraHeading"),
                self._code_block(optimized_code),
            ])

        if execution_result:
            story.extend([PageBreak(), self._paragraph("Execution results", "GenAstraHeading")])
            success = bool(execution_result.get("success"))
            story.append(self._paragraph("Status: completed successfully" if success else "Status: execution failed"))
            if execution_result.get("output"):
                story.append(self._paragraph("Program output", "GenAstraHeading"))
                story.append(self._code_block(execution_result["output"]))
            if execution_result.get("error"):
                story.append(self._paragraph("Error details", "GenAstraHeading"))
                story.append(self._code_block(execution_result["error"]))

        story.extend([
            PageBreak(),
            self._paragraph("Recommendations", "GenAstraHeading"),
        ])
        for item in (
            "Review and validate every suggested finding before changing source code.",
            "Run unit tests and test important edge cases.",
            "Check input validation, error handling and security boundaries.",
            "Review optimized code for behavior changes before adoption.",
            "Treat AI-generated findings as assistance, not proof of correctness.",
        ):
            story.append(self._paragraph(f"- {item}"))
        story.append(Spacer(1, 8 * mm))
        story.append(self._paragraph("Generated by Gen Astra AI - AI-powered code review workbench."))

        doc.build(story)
        if not destination.is_file() or destination.stat().st_size < 100:
            raise RuntimeError("The PDF report was not written correctly.")
        return str(destination)


_pdf_generator = None


def get_pdf_generator() -> PDFReportGenerator:
    global _pdf_generator
    if _pdf_generator is None:
        _pdf_generator = PDFReportGenerator()
    return _pdf_generator
