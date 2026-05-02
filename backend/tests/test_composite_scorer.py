"""Tests for composite scoring service."""

import pytest
from unittest.mock import Mock
from app.services.scoring.composite_scorer import CompositeScorer, CompositeScoreResult


@pytest.fixture
def scorer():
    """Create scorer instance."""
    return CompositeScorer()


@pytest.fixture
def mock_analysis_results():
    """Mock analysis results with all scores."""
    mock = Mock()
    mock.technical_score = 85
    mock.on_page_score = 75
    mock.keyword_score = 80
    mock.content_score = 70
    mock.backlink_score = 65
    mock.competitor_score = 90
    return mock


def test_composite_score_calculation(scorer, mock_analysis_results):
    """Test composite score calculation."""
    result = scorer.calculate_score(mock_analysis_results)
    
    # Expected: (85*0.25 + 75*0.20 + 80*0.15 + 70*0.15 + 65*0.15 + 90*0.10)
    # = 21.25 + 15 + 12 + 10.5 + 9.75 + 9 = 77.5 ≈ 78
    assert result.composite_score == 78
    assert result.grade == "C"
    assert result.grade_description == "Fair - Significant opportunities for optimization"


def test_grade_mapping(scorer):
    """Test grade mapping."""
    assert scorer._get_grade(95) == "A"
    assert scorer._get_grade(85) == "B"
    assert scorer._get_grade(75) == "C"
    assert scorer._get_grade(65) == "D"
    assert scorer._get_grade(55) == "F"


def test_score_insights(scorer, mock_analysis_results):
    """Test insight generation."""
    result = scorer.calculate_score(mock_analysis_results)
    insights = scorer.get_score_insights(result)
    
    assert insights["strongest_dimension"] == "competitor_position"
    assert insights["weakest_dimension"] == "backlink_profile"
    assert insights["improvement_potential"] == 22
    assert "backlink_profile" in insights["areas_needing_attention"]
    assert "competitor_position" in insights["strengths"]


def test_perfect_score(scorer):
    """Test perfect score (100)."""
    mock = Mock()
    mock.technical_score = 100
    mock.on_page_score = 100
    mock.keyword_score = 100
    mock.content_score = 100
    mock.backlink_score = 100
    mock.competitor_score = 100
    
    result = scorer.calculate_score(mock)
    assert result.composite_score == 100
    assert result.grade == "A"


def test_poor_score(scorer):
    """Test poor score."""
    mock = Mock()
    mock.technical_score = 30
    mock.on_page_score = 25
    mock.keyword_score = 20
    mock.content_score = 15
    mock.backlink_score = 10
    mock.competitor_score = 5
    
    result = scorer.calculate_score(mock)
    assert result.composite_score <= 20
    assert result.grade == "F"


def test_missing_scores(scorer):
    """Test error handling for missing scores."""
    mock = Mock()
    mock.technical_score = 85
    # Missing other scores
    
    with pytest.raises(ValueError):
        scorer.calculate_score(mock)


def test_score_comparison(scorer, mock_analysis_results):
    """Test score comparison."""
    result1 = scorer.calculate_score(mock_analysis_results)
    
    # Create improved results
    mock2 = Mock()
    mock2.technical_score = 90
    mock2.on_page_score = 85
    mock2.keyword_score = 85
    mock2.content_score = 80
    mock2.backlink_score = 75
    mock2.competitor_score = 95
    
    result2 = scorer.calculate_score(mock2)
    
    comparison = scorer.compare_scores(result2, result1)
    assert comparison["score_improved"]
    assert comparison["score_change"] > 0


def test_weighted_scores(scorer, mock_analysis_results):
    """Test weighted score calculation."""
    result = scorer.calculate_score(mock_analysis_results)
    
    # Verify weights are applied correctly
    assert result.weighted_scores["technical_seo"] == 85 * 0.25
    assert result.weighted_scores["on_page_seo"] == 75 * 0.20
    assert result.weighted_scores["keyword_strategy"] == 80 * 0.15
    assert result.weighted_scores["content_quality"] == 70 * 0.15
    assert result.weighted_scores["backlink_profile"] == 65 * 0.15
    assert result.weighted_scores["competitor_position"] == 90 * 0.10


def test_recommendation_generation(scorer, mock_analysis_results):
    """Test recommendation generation."""
    result = scorer.calculate_score(mock_analysis_results)
    insights = scorer.get_score_insights(result)
    
    # Grade C should have specific recommendation
    assert "Prioritize optimization" in insights["recommendation"]
