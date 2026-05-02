"""Tests for report formatting service."""

import pytest
from app.services.reporting.report_formatter import ReportFormatter
from app.schemas.reporting import OutputMode


@pytest.fixture
def formatter():
    """Create formatter instance."""
    return ReportFormatter()


@pytest.fixture
def sample_analysis():
    """Sample analysis data."""
    return {
        "composite_score": 78,
        "grade": "C",
        "grade_description": "Fair - Significant opportunities for optimization",
        "findings": [
            {
                "title": "Slow Page Load",
                "description": "Homepage loads in 3.2 seconds",
                "severity": "high"
            },
            {
                "title": "Missing Meta Descriptions",
                "description": "10 pages missing meta descriptions",
                "severity": "medium"
            }
        ],
        "recommendations": [
            {
                "title": "Optimize Images",
                "description": "Compress and optimize all images",
                "impact": 0.9,
                "effort": 0.3
            },
            {
                "title": "Add Internal Links",
                "description": "Add internal links to improve crawlability",
                "impact": 0.7,
                "effort": 0.4
            },
            {
                "title": "Improve Mobile Speed",
                "description": "Optimize for mobile devices",
                "impact": 0.8,
                "effort": 0.6
            }
        ],
        "organic_traffic_potential": 5000,
        "keyword_count": 150,
        "competitor_gap": 25,
        "component_scores": {
            "technical_seo": 85,
            "on_page_seo": 75,
            "keyword_strategy": 80,
            "content_quality": 70,
            "backlink_profile": 65,
            "competitor_position": 90,
        }
    }


def test_executive_format(formatter, sample_analysis):
    """Test executive format."""
    report = formatter.format_report(sample_analysis, OutputMode.EXECUTIVE)
    
    assert report["composite_score"] == 78
    assert report["grade"] == "C"
    assert len(report["top_5_actions"]) <= 5
    assert "executive_summary" in report
    assert "key_metrics" in report
    assert "timeline_to_results" in report


def test_operator_format(formatter, sample_analysis):
    """Test operator format."""
    report = formatter.format_report(sample_analysis, OutputMode.OPERATOR)
    
    assert report["composite_score"] == 78
    assert report["grade"] == "C"
    assert "findings" in report
    assert "prioritized_actions" in report
    assert "metrics" in report
    assert "component_breakdown" in report


def test_specialist_format(formatter, sample_analysis):
    """Test specialist format."""
    report = formatter.format_report(sample_analysis, OutputMode.SPECIALIST)
    
    assert "detailed_analysis" in report
    assert "technical_specs" in report
    assert "data_sources" in report
    assert "methodology" in report
    assert "raw_data" in report
    assert "recommendations" in report


def test_invalid_mode(formatter, sample_analysis):
    """Test invalid output mode."""
    with pytest.raises(ValueError):
        formatter.format_report(sample_analysis, "invalid_mode")


def test_executive_summary_generation(formatter, sample_analysis):
    """Test executive summary generation."""
    summary = formatter._generate_executive_summary(sample_analysis)
    
    assert "Fair" in summary
    assert "78" in summary


def test_timeline_estimation(formatter):
    """Test timeline estimation."""
    # High score
    assert formatter._estimate_timeline({"composite_score": 85}) == "3-6 months"
    
    # Medium score
    assert formatter._estimate_timeline({"composite_score": 70}) == "2-4 months"
    
    # Low score
    assert formatter._estimate_timeline({"composite_score": 50}) == "1-3 months"


def test_action_prioritization(formatter, sample_analysis):
    """Test action prioritization."""
    prioritized = formatter._prioritize_actions(sample_analysis)
    
    # Should be sorted by ROI
    assert len(prioritized) > 0
    for i in range(len(prioritized) - 1):
        assert prioritized[i]["roi"] >= prioritized[i + 1]["roi"]
    
    # Check priority assignment
    for action in prioritized:
        assert action["priority"] in ["P0", "P1", "P2"]


def test_key_metrics_extraction(formatter, sample_analysis):
    """Test key metrics extraction."""
    metrics = formatter._extract_key_metrics(sample_analysis)
    
    assert "organic_traffic_potential" in metrics
    assert "keyword_opportunities" in metrics
    assert "competitor_gap" in metrics
    assert "estimated_improvement" in metrics
