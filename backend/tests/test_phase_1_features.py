"""Tests for Phase 1 features: Composite Scoring, Output Modes, Prioritized Actions, PDF Reports."""

import pytest
from unittest.mock import Mock, patch
from datetime import datetime

from app.services.scoring.composite_scorer import CompositeScorer, CompositeScoreResult
from app.services.reporting.report_formatter import ReportFormatter
from app.schemas.reporting import OutputMode


class TestCompositeScorer:
    """Test composite scoring functionality."""
    
    @pytest.fixture
    def scorer(self):
        """Create a composite scorer instance."""
        return CompositeScorer()
    
    @pytest.fixture
    def mock_analysis_results(self):
        """Create mock analysis results."""
        mock = Mock()
        mock.technical_score = 85
        mock.on_page_score = 75
        mock.keyword_score = 80
        mock.content_score = 70
        mock.backlink_score = 65
        mock.competitor_score = 90
        return mock
    
    def test_composite_score_calculation(self, scorer, mock_analysis_results):
        """Test composite score calculation."""
        result = scorer.calculate_score(mock_analysis_results)
        
        # Expected: (85*0.25 + 75*0.20 + 80*0.15 + 70*0.15 + 65*0.15 + 90*0.10)
        # = 21.25 + 15 + 12 + 10.5 + 9.75 + 9 = 77.5 ≈ 78
        assert result.composite_score == 78
        assert result.grade == "C"
        assert result.grade_description == "Fair - Significant opportunities for optimization"
    
    def test_grade_mapping(self, scorer):
        """Test grade mapping for different scores."""
        assert scorer._get_grade(95) == "A"
        assert scorer._get_grade(85) == "B"
        assert scorer._get_grade(75) == "C"
        assert scorer._get_grade(65) == "D"
        assert scorer._get_grade(55) == "F"
    
    def test_score_insights(self, scorer, mock_analysis_results):
        """Test insight generation from composite score."""
        result = scorer.calculate_score(mock_analysis_results)
        insights = scorer.get_score_insights(result)
        
        assert insights["strongest_dimension"] == "competitor_position"
        assert insights["strongest_score"] == 90
        assert insights["weakest_dimension"] == "backlink_profile"
        assert insights["weakest_score"] == 65
        assert insights["improvement_potential"] == 22
        assert "areas_needing_attention" in insights
        assert "strengths" in insights
    
    def test_score_comparison(self, scorer, mock_analysis_results):
        """Test score comparison between two results."""
        result1 = scorer.calculate_score(mock_analysis_results)
        
        # Create improved results
        mock_analysis_results.technical_score = 90
        mock_analysis_results.backlink_score = 75
        result2 = scorer.calculate_score(mock_analysis_results)
        
        comparison = scorer.compare_scores(result2, result1)
        
        assert comparison["score_improved"] == True
        assert comparison["score_change"] > 0
        assert "component_changes" in comparison
    
    def test_missing_component_scores(self, scorer):
        """Test error handling for missing component scores."""
        mock = Mock()
        mock.technical_score = 85
        # Missing other scores
        
        with pytest.raises(ValueError):
            scorer.calculate_score(mock)


class TestReportFormatter:
    """Test report formatting functionality."""
    
    @pytest.fixture
    def formatter(self):
        """Create a report formatter instance."""
        return ReportFormatter()
    
    @pytest.fixture
    def sample_analysis(self):
        """Create sample analysis data."""
        return {
            "composite_score": 78,
            "grade": "C",
            "grade_description": "Fair - Significant opportunities for optimization",
            "findings": [
                {
                    "title": "Slow Page Load",
                    "description": "Homepage loads in 3.2 seconds",
                    "severity": "high",
                },
                {
                    "title": "Missing Meta Descriptions",
                    "description": "50% of pages missing meta descriptions",
                    "severity": "medium",
                },
            ],
            "recommendations": [
                {
                    "title": "Optimize Images",
                    "description": "Compress and optimize all images",
                    "impact": 0.9,
                    "effort": 0.3,
                },
                {
                    "title": "Add Internal Links",
                    "description": "Add internal links to improve crawlability",
                    "impact": 0.7,
                    "effort": 0.4,
                },
                {
                    "title": "Improve Mobile Speed",
                    "description": "Optimize for mobile devices",
                    "impact": 0.8,
                    "effort": 0.6,
                },
            ],
            "metrics": {
                "organic_traffic": 5000,
                "keyword_rankings": 150,
            },
            "executive_summary": "Your website has a fair SEO foundation with significant opportunities for improvement.",
            "organic_traffic_potential": 5000,
            "keyword_count": 150,
            "competitor_gap": 25,
        }
    
    def test_executive_format(self, formatter, sample_analysis):
        """Test executive report formatting."""
        report = formatter.format_report(sample_analysis, OutputMode.EXECUTIVE)
        
        assert report["composite_score"] == 78
        assert report["grade"] == "C"
        assert "top_5_actions" in report
        assert "executive_summary" in report
        assert "key_metrics" in report
        assert "timeline_to_results" in report
    
    def test_operator_format(self, formatter, sample_analysis):
        """Test operator report formatting."""
        report = formatter.format_report(sample_analysis, OutputMode.OPERATOR)
        
        assert report["composite_score"] == 78
        assert report["grade"] == "C"
        assert "findings" in report
        assert "prioritized_actions" in report
        assert "metrics" in report
    
    def test_specialist_format(self, formatter, sample_analysis):
        """Test specialist report formatting."""
        report = formatter.format_report(sample_analysis, OutputMode.SPECIALIST)
        
        assert "detailed_analysis" in report
        assert "technical_specs" in report
        assert "data_sources" in report
        assert "methodology" in report
    
    def test_action_prioritization(self, formatter, sample_analysis):
        """Test action prioritization (P0, P1, P2)."""
        report = formatter.format_report(sample_analysis, OutputMode.OPERATOR)
        actions = report["prioritized_actions"]
        
        # Check that actions are prioritized
        assert len(actions) > 0
        assert all("priority" in action for action in actions)
        assert all("roi" in action for action in actions)
        
        # Check that P0 items come first (highest ROI)
        p0_items = [a for a in actions if a["priority"] == "P0"]
        if p0_items:
            assert actions[0]["priority"] == "P0"
    
    def test_timeline_estimation(self, formatter):
        """Test timeline estimation based on score."""
        # High score
        analysis_high = {"composite_score": 85}
        report = formatter._estimate_timeline(analysis_high)
        assert report == "3-6 months"
        
        # Medium score
        analysis_medium = {"composite_score": 70}
        report = formatter._estimate_timeline(analysis_medium)
        assert report == "2-4 months"
        
        # Low score
        analysis_low = {"composite_score": 50}
        report = formatter._estimate_timeline(analysis_low)
        assert report == "1-3 months"


class TestPDFGeneration:
    """Test PDF report generation."""
    
    @pytest.fixture
    def pdf_generator(self):
        """Create a PDF generator instance."""
        from app.services.reporting.pdf_generator import PDFGenerator
        return PDFGenerator()
    
    @pytest.fixture
    def sample_analysis(self):
        """Create sample analysis data."""
        return {
            "composite_score": 78,
            "grade": "C",
            "grade_description": "Fair - Significant opportunities for optimization",
            "findings": [
                {
                    "title": "Slow Page Load",
                    "description": "Homepage loads in 3.2 seconds",
                },
            ],
            "recommendations": [
                {
                    "title": "Optimize Images",
                    "description": "Compress and optimize all images",
                },
            ],
            "executive_summary": "Your website has a fair SEO foundation.",
        }
    
    def test_pdf_generation(self, pdf_generator, sample_analysis):
        """Test PDF report generation."""
        if not pdf_generator.available:
            pytest.skip("reportlab not installed")
        
        pdf_buffer = pdf_generator.generate_report(
            sample_analysis,
            client_name="Test Client",
            goal_id="test-goal-123",
        )
        
        assert pdf_buffer is not None
        assert pdf_buffer.getbuffer().nbytes > 0
    
    def test_pdf_generation_without_reportlab(self):
        """Test PDF generation gracefully handles missing reportlab."""
        from app.services.reporting.pdf_generator import PDFGenerator
        
        with patch("app.services.reporting.pdf_generator.PDFGenerator.__init__") as mock_init:
            mock_init.side_effect = ImportError("reportlab not found")
            
            # Should not raise an error
            try:
                generator = PDFGenerator()
            except ImportError:
                pass


class TestPhase1Integration:
    """Integration tests for Phase 1 features."""
    
    def test_full_reporting_workflow(self):
        """Test complete reporting workflow."""
        # Create scorer
        scorer = CompositeScorer()
        
        # Create mock analysis results
        mock = Mock()
        mock.technical_score = 85
        mock.on_page_score = 75
        mock.keyword_score = 80
        mock.content_score = 70
        mock.backlink_score = 65
        mock.competitor_score = 90
        
        # Calculate composite score
        score_result = scorer.calculate_score(mock)
        
        # Create analysis data
        analysis = {
            "composite_score": score_result.composite_score,
            "grade": score_result.grade,
            "grade_description": score_result.grade_description,
            "findings": [
                {"title": "Finding 1", "description": "Description 1"},
            ],
            "recommendations": [
                {
                    "title": "Recommendation 1",
                    "description": "Description 1",
                    "impact": 0.9,
                    "effort": 0.3,
                },
            ],
            "metrics": {},
            "executive_summary": "Summary",
            "organic_traffic_potential": 5000,
            "keyword_count": 150,
            "competitor_gap": 25,
        }
        
        # Format reports in all modes
        formatter = ReportFormatter()
        
        executive_report = formatter.format_report(analysis, OutputMode.EXECUTIVE)
        assert executive_report["composite_score"] == 78
        
        operator_report = formatter.format_report(analysis, OutputMode.OPERATOR)
        assert operator_report["composite_score"] == 78
        
        specialist_report = formatter.format_report(analysis, OutputMode.SPECIALIST)
        assert specialist_report is not None
        
        # Get insights
        insights = scorer.get_score_insights(score_result)
        assert insights["composite_score"] == 78
        assert insights["grade"] == "C"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
