"""Tests for action prioritization service."""

import pytest
from app.services.recommendations.prioritizer import ActionPrioritizer, Priority


@pytest.fixture
def prioritizer():
    """Create prioritizer instance."""
    return ActionPrioritizer()


@pytest.fixture
def sample_recommendations():
    """Sample recommendations."""
    return [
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
        },
        {
            "title": "Build Backlinks",
            "description": "Build high-quality backlinks",
            "impact": 0.6,
            "effort": 0.9
        },
        {
            "title": "Update Content",
            "description": "Update outdated content",
            "impact": 0.5,
            "effort": 0.7
        }
    ]


def test_prioritization(prioritizer, sample_recommendations):
    """Test basic prioritization."""
    prioritized = prioritizer.prioritize(sample_recommendations)
    
    # Should be sorted by ROI
    assert len(prioritized) == len(sample_recommendations)
    for i in range(len(prioritized) - 1):
        assert prioritized[i]["roi"] >= prioritized[i + 1]["roi"]


def test_priority_assignment(prioritizer, sample_recommendations):
    """Test priority assignment."""
    prioritized = prioritizer.prioritize(sample_recommendations)
    
    # Check that priorities are assigned
    for action in prioritized:
        assert action["priority"] in [Priority.P0, Priority.P1, Priority.P2]


def test_p0_identification(prioritizer):
    """Test P0 (quick win) identification."""
    recommendations = [
        {"title": "Quick Win", "impact": 0.9, "effort": 0.2}
    ]
    
    prioritized = prioritizer.prioritize(recommendations)
    assert prioritized[0]["priority"] == Priority.P0


def test_p1_identification(prioritizer):
    """Test P1 identification."""
    recommendations = [
        {"title": "Medium", "impact": 0.7, "effort": 0.5}
    ]
    
    prioritized = prioritizer.prioritize(recommendations)
    assert prioritized[0]["priority"] == Priority.P1


def test_p2_identification(prioritizer):
    """Test P2 identification."""
    recommendations = [
        {"title": "Low Priority", "impact": 0.3, "effort": 0.8}
    ]
    
    prioritized = prioritizer.prioritize(recommendations)
    assert prioritized[0]["priority"] == Priority.P2


def test_priority_summary(prioritizer, sample_recommendations):
    """Test priority summary."""
    summary = prioritizer.get_priority_summary(sample_recommendations)
    
    assert "p0_count" in summary
    assert "p1_count" in summary
    assert "p2_count" in summary
    assert "total_count" in summary
    assert summary["total_count"] == len(sample_recommendations)


def test_quick_wins(prioritizer, sample_recommendations):
    """Test quick wins extraction."""
    quick_wins = prioritizer.get_quick_wins(sample_recommendations, count=3)
    
    # All quick wins should be P0
    for action in quick_wins:
        assert action["priority"] == Priority.P0


def test_roi_calculation(prioritizer):
    """Test ROI calculation."""
    recommendations = [
        {"title": "Action 1", "impact": 0.8, "effort": 0.4},  # ROI = 2.0
        {"title": "Action 2", "impact": 0.6, "effort": 0.3},  # ROI = 2.0
        {"title": "Action 3", "impact": 0.9, "effort": 0.3},  # ROI = 3.0
    ]
    
    prioritized = prioritizer.prioritize(recommendations)
    
    # Highest ROI should be first
    assert prioritized[0]["title"] == "Action 3"
    assert prioritized[0]["roi"] == 3.0


def test_implementation_time_estimate(prioritizer, sample_recommendations):
    """Test implementation time estimation."""
    estimate = prioritizer.estimate_implementation_time(sample_recommendations)
    
    assert "p0_estimated_days" in estimate
    assert "p1_estimated_days" in estimate
    assert "p2_estimated_days" in estimate
    assert "total_estimated_days" in estimate
    assert "recommended_timeline" in estimate


def test_empty_recommendations(prioritizer):
    """Test handling of empty recommendations."""
    summary = prioritizer.get_priority_summary([])
    
    assert summary["total_count"] == 0
    assert summary["p0_count"] == 0
    assert summary["p1_count"] == 0
    assert summary["p2_count"] == 0
