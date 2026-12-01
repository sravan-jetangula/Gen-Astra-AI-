"""
PDF Report Generator
Creates professional code review reports using ReportLab
"""

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Preformatted
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from datetime import datetime
from typing import Dict, Optional
from xml.sax.saxutils import escape

class PDFReportGenerator:
    """Generate professional PDF reports for code reviews"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        
        # Check and add CustomTitle style
        if 'CustomTitle' not in self.styles:
            self.styles.add(ParagraphStyle(
                name='CustomTitle',
                parent=self.styles['Title'],
                fontSize=24,
                textColor=colors.HexColor('#667eea'),
                spaceAfter=12,
                alignment=TA_CENTER
            ))
        
        # Check and add CustomHeading style
        if 'CustomHeading' not in self.styles:
            self.styles.add(ParagraphStyle(
                name='CustomHeading',
                parent=self.styles['Heading1'],
                fontSize=16,
                textColor=colors.HexColor('#764ba2'),
                spaceAfter=10,
                spaceBefore=12
            ))
        
        # Check and add Code style
        if 'Code' not in self.styles:
            self.styles.add(ParagraphStyle(
                name='Code',
                parent=self.styles['Normal'],
                fontName='Courier',
                fontSize=9,
                leftIndent=20,
                rightIndent=20,
                spaceBefore=6,
                spaceAfter=6,
                backColor=colors.HexColor('#f5f5f5'),
                borderPadding=8
            ))
    
    def generate_report(
        self,
        filename: str,
        code: str,
        language: str,
        intent_analysis: Optional[Dict] = None,
        error_analysis: Optional[Dict] = None,
        optimized_code: Optional[str] = None,
        execution_result: Optional[Dict] = None
    ) -> str:
        """
        Generate comprehensive PDF report
        
        Args:
            filename: Output PDF filename
            code: Original source code
            language: Programming language
            intent_analysis: Code intent analysis results
            error_analysis: Error detection results
            optimized_code: Optimized version of code
            execution_result: Execution output
            
        Returns:
            Path to generated PDF file
        """
        
        doc = SimpleDocTemplate(filename, pagesize=letter)
        story = []
        
        # Title Page
        story.append(Paragraph("Gen Astra AI", self.styles['CustomTitle']))
        story.append(Paragraph("Code Review Report", self.styles['Heading1']))
        story.append(Spacer(1, 0.2*inch))
        
        # Metadata
        date_str = datetime.now().strftime("%B %d, %Y at %I:%M %p")
        story.append(Paragraph(f"Generated: {date_str}", self.styles['Normal']))
        story.append(Paragraph(f"Language: {escape(str(language).upper())}", self.styles['Normal']))
        story.append(Spacer(1, 0.3*inch))
        
        # Table of Contents
        story.append(Paragraph("Table of Contents", self.styles['CustomHeading']))
        toc_items = [
            "1. Original Code",
            "2. Code Intent Analysis",
            "3. Error Detection",
            "4. Optimized Code",
            "5. Execution Results",
            "6. Recommendations"
        ]
        for item in toc_items:
            story.append(Paragraph(item, self.styles['Normal']))
        
        story.append(PageBreak())
        
        # 1. Original Code
        story.append(Paragraph("1. Original Code", self.styles['CustomHeading']))
        story.append(Spacer(1, 0.1*inch))
        
        # Format code with line numbers
        code_lines = code.split('\n')
        formatted_code = '\n'.join([f"{i+1:4d} | {line}" for i, line in enumerate(code_lines)])
        story.append(Preformatted(formatted_code, self.styles['Code']))
        story.append(Spacer(1, 0.2*inch))
        
        # 2. Intent Analysis
        if intent_analysis:
            story.append(PageBreak())
            story.append(Paragraph("2. Code Intent Analysis", self.styles['CustomHeading']))
            story.append(Spacer(1, 0.1*inch))
            
            if 'purpose' in intent_analysis:
                story.append(Paragraph("<b>Purpose:</b>", self.styles['Normal']))
                story.append(Paragraph(escape(str(intent_analysis['purpose'])), self.styles['Normal']))
                story.append(Spacer(1, 0.1*inch))
            
            if 'input' in intent_analysis:
                story.append(Paragraph("<b>Expected Input:</b>", self.styles['Normal']))
                story.append(Paragraph(escape(str(intent_analysis['input'])), self.styles['Normal']))
                story.append(Spacer(1, 0.1*inch))
            
            if 'output' in intent_analysis:
                story.append(Paragraph("<b>Expected Output:</b>", self.styles['Normal']))
                story.append(Paragraph(escape(str(intent_analysis['output'])), self.styles['Normal']))
                story.append(Spacer(1, 0.1*inch))
            
            if 'time_complexity' in intent_analysis:
                story.append(Paragraph(
                    f"<b>Time Complexity:</b> {escape(str(intent_analysis['time_complexity']))}",
                    self.styles['Normal']
                ))
            
            if 'space_complexity' in intent_analysis:
                story.append(Paragraph(
                    f"<b>Space Complexity:</b> {escape(str(intent_analysis['space_complexity']))}",
                    self.styles['Normal']
                ))
        
        # 3. Error Detection
        if error_analysis:
            story.append(PageBreak())
            story.append(Paragraph("3. Error Detection", self.styles['CustomHeading']))
            story.append(Spacer(1, 0.1*inch))
            
            # Count total errors
            total_errors = (
                len(error_analysis.get('syntax_errors', [])) +
                len(error_analysis.get('logical_errors', [])) +
                len(error_analysis.get('runtime_errors', [])) +
                len(error_analysis.get('security_issues', []))
            )
            
            if total_errors == 0:
                story.append(Paragraph(
                    "✓ No critical errors detected",
                    self.styles['Normal']
                ))
            else:
                # Syntax errors
                if error_analysis.get('syntax_errors'):
                    story.append(Paragraph("<b>Syntax Errors:</b>", self.styles['Normal']))
                    for err in error_analysis['syntax_errors']:
                        if not isinstance(err, dict):
                            err = {"error": str(err)}
                        story.append(Paragraph(
                            f"• Line {escape(str(err.get('line', '?')))}: {escape(str(err.get('error', 'Unknown')))}",
                            self.styles['Normal']
                        ))
                        if 'fix' in err:
                            story.append(Paragraph(
                                f"  Fix: {escape(str(err['fix']))}",
                                self.styles['Normal']
                            ))
                    story.append(Spacer(1, 0.1*inch))
                
                # Logical errors
                if error_analysis.get('logical_errors'):
                    story.append(Paragraph("<b>Logical Issues:</b>", self.styles['Normal']))
                    for err in error_analysis['logical_errors']:
                        if not isinstance(err, dict):
                            err = {"error": str(err)}
                        story.append(Paragraph(
                            f"• Line {escape(str(err.get('line', '?')))}: {escape(str(err.get('error', 'Unknown')))}",
                            self.styles['Normal']
                        ))
                        if 'fix' in err:
                            story.append(Paragraph(
                                f"  Fix: {escape(str(err['fix']))}",
                                self.styles['Normal']
                            ))
                    story.append(Spacer(1, 0.1*inch))
                
                # Security findings
                if error_analysis.get('security_issues'):
                    story.append(Paragraph("<b>Security Findings:</b>", self.styles['Normal']))
                    for err in error_analysis['security_issues']:
                        if not isinstance(err, dict):
                            err = {"error": str(err)}
                        story.append(Paragraph(
                            f"• Line {escape(str(err.get('line', '?')))}: {escape(str(err.get('error', 'Security concern')))}",
                            self.styles['Normal']
                        ))
                        if err.get('fix'):
                            story.append(Paragraph(
                                f"  Mitigation: {escape(str(err['fix']))}",
                                self.styles['Normal']
                            ))

                # Runtime errors
                if error_analysis.get('runtime_errors'):
                    story.append(Paragraph("<b>Runtime Risks:</b>", self.styles['Normal']))
                    for err in error_analysis['runtime_errors']:
                        if not isinstance(err, dict):
                            err = {"error": str(err)}
                        story.append(Paragraph(
                            f"• Line {escape(str(err.get('line', '?')))}: {escape(str(err.get('error', 'Unknown')))}",
                            self.styles['Normal']
                        ))
                        if 'fix' in err:
                            story.append(Paragraph(
                                f"  Fix: {escape(str(err['fix']))}",
                                self.styles['Normal']
                            ))
        
        # 4. Optimized Code
        if optimized_code:
            story.append(PageBreak())
            story.append(Paragraph("4. Optimized Code", self.styles['CustomHeading']))
            story.append(Spacer(1, 0.1*inch))
            
            # optimized_code is now guaranteed to be a string
            opt_lines = optimized_code.split('\n')
            formatted_opt = '\n'.join([f"{i+1:4d} | {line}" for i, line in enumerate(opt_lines)])
            story.append(Preformatted(formatted_opt, self.styles['Code']))
        
        # 5. Execution Results
        if execution_result:
            story.append(PageBreak())
            story.append(Paragraph("5. Execution Results", self.styles['CustomHeading']))
            story.append(Spacer(1, 0.1*inch))
            
            if execution_result.get('success'):
                story.append(Paragraph("✓ Execution successful", self.styles['Normal']))
                story.append(Spacer(1, 0.1*inch))
                
                if execution_result.get('output'):
                    story.append(Paragraph("<b>Output:</b>", self.styles['Normal']))
                    story.append(Preformatted(execution_result['output'], self.styles['Code']))
            else:
                story.append(Paragraph("✗ Execution failed", self.styles['Normal']))
                story.append(Spacer(1, 0.1*inch))
                
                if execution_result.get('error'):
                    story.append(Paragraph("<b>Error:</b>", self.styles['Normal']))
                    story.append(Preformatted(execution_result['error'], self.styles['Code']))
        
        # 6. Recommendations
        story.append(PageBreak())
        story.append(Paragraph("6. Recommendations", self.styles['CustomHeading']))
        story.append(Spacer(1, 0.1*inch))
        
        recommendations = [
            "• Review and fix any syntax or logical errors identified",
            "• Test the optimized code thoroughly before deployment",
            "• Consider edge cases and input validation",
            "• Add appropriate error handling and logging",
            "• Write unit tests for critical functionality",
            "• Document complex logic with comments",
            "• Follow language-specific best practices and style guides"
        ]
        
        for rec in recommendations:
            story.append(Paragraph(rec, self.styles['Normal']))
            story.append(Spacer(1, 0.05*inch))
        
        # Footer
        story.append(Spacer(1, 0.3*inch))
        story.append(Paragraph(
            "Generated by Gen Astra AI - Your AI-Powered Code Review Assistant",
            self.styles['Normal']
        ))
        
        # Build PDF
        doc.build(story)
        
        return filename

# Global instance
_pdf_generator = None

def get_pdf_generator() -> PDFReportGenerator:
    """Get or create global PDF generator instance"""
    global _pdf_generator
    if _pdf_generator is None:
        _pdf_generator = PDFReportGenerator()
    return _pdf_generator
