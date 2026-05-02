"""PDF report generation service."""

from typing import Dict, List, Any, Optional
from io import BytesIO
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class PDFGenerator:
    """Generate professional PDF reports."""
    
    def __init__(self):
        """Initialize PDF generator."""
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            from reportlab.lib import colors
            
            self.letter = letter
            self.ParagraphStyle = ParagraphStyle
            self.inch = inch
            self.colors = colors
            self.styles = getSampleStyleSheet()
            self._add_custom_styles()
            self.available = True
        except ImportError:
            logger.warning("reportlab not installed. PDF generation will be unavailable.")
            self.available = False
    
    def _add_custom_styles(self):
        """Add custom styles for PDF."""
        if not self.available:
            return
        
        self.styles.add(self.ParagraphStyle(
            name="CustomTitle",
            parent=self.styles["Heading1"],
            fontSize=24,
            textColor=self.colors.HexColor("#2A2320"),
            spaceAfter=30,
        ))
        
        self.styles.add(self.ParagraphStyle(
            name="CustomHeading",
            parent=self.styles["Heading2"],
            fontSize=14,
            textColor=self.colors.HexColor("#C27A5E"),
            spaceAfter=12,
        ))
    
    def generate_report(
        self,
        analysis: Dict[str, Any],
        client_name: str = "Client",
        goal_id: Optional[str] = None,
    ) -> Optional[BytesIO]:
        """
        Generate PDF report.
        
        Args:
            analysis: Analysis data dictionary
            client_name: Client name for report
            goal_id: Goal ID for reference
            
        Returns:
            BytesIO buffer with PDF content, or None if reportlab not available
        """
        if not self.available:
            logger.error("PDF generation not available. Install reportlab: pip install reportlab")
            return None
        
        try:
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
            
            buffer = BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=self.letter)
            elements = []
            
            # Add header
            elements.extend(self._create_header(client_name, analysis, goal_id))
            
            # Add executive summary
            elements.extend(self._create_executive_summary(analysis))
            
            # Add findings
            elements.extend(self._create_findings(analysis))
            
            # Add recommendations
            elements.extend(self._create_recommendations(analysis))
            
            # Add footer
            elements.extend(self._create_footer())
            
            # Build PDF
            doc.build(elements)
            buffer.seek(0)
            return buffer
        
        except Exception as e:
            logger.error(f"Error generating PDF: {e}")
            return None
    
    def _create_header(
        self,
        client_name: str,
        analysis: Dict[str, Any],
        goal_id: Optional[str],
    ) -> List:
        """Create report header."""
        if not self.available:
            return []
        
        from reportlab.platypus import Paragraph, Spacer
        
        elements = []
        
        # Title
        title = Paragraph("SEO Analysis Report", self.styles["CustomTitle"])
        elements.append(title)
        
        # Client info
        client_info = f"<b>Client:</b> {client_name}<br/><b>Date:</b> {datetime.now().strftime('%B %d, %Y')}"
        if goal_id:
            client_info += f"<br/><b>Goal ID:</b> {goal_id}"
        elements.append(Paragraph(client_info, self.styles["Normal"]))
        
        # Score card
        score = analysis.get("composite_score", 0)
        grade = analysis.get("grade", "N/A")
        score_text = f"<b>Overall Score:</b> {score}/100 ({grade})"
        elements.append(Paragraph(score_text, self.styles["Normal"]))
        
        elements.append(Spacer(1, 0.3 * self.inch))
        return elements
    
    def _create_executive_summary(self, analysis: Dict[str, Any]) -> List:
        """Create executive summary section."""
        if not self.available:
            return []
        
        from reportlab.platypus import Paragraph, Spacer
        
        elements = []
        
        elements.append(Paragraph("Executive Summary", self.styles["CustomHeading"]))
        
        summary = analysis.get("executive_summary", "No summary available")
        elements.append(Paragraph(summary, self.styles["Normal"]))
        
        elements.append(Spacer(1, 0.2 * self.inch))
        return elements
    
    def _create_findings(self, analysis: Dict[str, Any]) -> List:
        """Create findings section."""
        if not self.available:
            return []
        
        from reportlab.platypus import Paragraph, Spacer
        
        elements = []
        
        elements.append(Paragraph("Key Findings", self.styles["CustomHeading"]))
        
        findings = analysis.get("findings", [])
        for finding in findings[:5]:  # Top 5 findings
            title = finding.get("title", "Finding")
            description = finding.get("description", "")
            text = f"<b>• {title}:</b> {description}"
            elements.append(Paragraph(text, self.styles["Normal"]))
        
        elements.append(Spacer(1, 0.2 * self.inch))
        return elements
    
    def _create_recommendations(self, analysis: Dict[str, Any]) -> List:
        """Create recommendations section."""
        if not self.available:
            return []
        
        from reportlab.platypus import Paragraph, Spacer
        
        elements = []
        
        elements.append(Paragraph("Top Recommendations", self.styles["CustomHeading"]))
        
        recommendations = analysis.get("recommendations", [])
        for i, rec in enumerate(recommendations[:5], 1):  # Top 5 recommendations
            title = rec.get("title", "Recommendation")
            description = rec.get("description", "")
            text = f"<b>{i}. {title}:</b> {description}"
            elements.append(Paragraph(text, self.styles["Normal"]))
        
        elements.append(Spacer(1, 0.2 * self.inch))
        return elements
    
    def _create_footer(self) -> List:
        """Create report footer."""
        if not self.available:
            return []
        
        from reportlab.platypus import Paragraph, Spacer
        
        elements = []
        elements.append(Spacer(1, 0.3 * self.inch))
        footer_text = "This report was generated by AI SEO Agent. For questions, contact support."
        elements.append(Paragraph(footer_text, self.styles["Normal"]))
        return elements
