"""Unit tests for keyword research module."""
import pytest
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.services.keyword_research import (
    KeywordResearchService,
    KeywordDifficultyCalculator,
    KeywordClusteringEngine,
    LongTailKeywordIdentifier,
    QuestionKeywordIdentifier,
    KeywordTrendAnalyzer,
    KeywordGapAnalyzer,
)


class TestKeywordDifficultyCalculator:
    """Tests for keyword difficulty calculator."""

    @pytest.fixture
    def calculator(self):
        """Create calculator instance."""
        return KeywordDifficultyCalculator()

    def test_estimate_difficulty_single_word(self, calculator):
        """Test difficulty estimation for single-word keywords."""
        difficulty = calculator._estimate_difficulty("seo")
        assert 70 <= difficulty <= 80

    def test_estimate_difficulty_two_words(self, calculator):
        """Test difficulty estimation for two-word keywords."""
        difficulty = calculator._estimate_difficulty("seo tools")
        assert 50 <= difficulty <= 60

    def test_estimate_difficulty_three_words(self, calculator):
        """Test difficulty estimation for three-word keywords."""
        difficulty = calculator._estimate_difficulty("best seo tools")
        assert 25 <= difficulty <= 40

    def test_estimate_difficulty_four_plus_words(self, calculator):
        """Test difficulty estimation for four+ word keywords."""
        difficulty = calculator._estimate_difficulty("best seo tools for beginners")
        assert 15 <= difficulty <= 25

    def test_estimate_difficulty_long_tail_modifier(self, calculator):
        """Test difficulty reduction for long-tail modifiers."""
        base_difficulty = calculator._estimate_difficulty("seo")
        modified_difficulty = calculator._estimate_difficulty("how to do seo")
        assert modified_difficulty < base_difficulty

    def test_estimate_difficulty_commercial_term(self, calculator):
        """Test difficulty increase for commercial terms."""
        base_difficulty = calculator._estimate_difficulty("seo")
        commercial_difficulty = calculator._estimate_difficulty("buy seo tools")
        assert commercial_difficulty > base_difficulty

    def test_estimate_difficulty_question_keyword(self, calculator):
        """Test difficulty reduction for question keywords."""
        base_difficulty = calculator._estimate_difficulty("seo")
        question_difficulty = calculator._estimate_difficulty("how to do seo")
        assert question_difficulty < base_difficulty


class TestKeywordClusteringEngine:
    """Tests for keyword clustering engine."""

    @pytest.fixture
    def clustering_engine(self):
        """Create clustering engine instance."""
        return KeywordClusteringEngine()

    def test_semantic_similarity_identical_keywords(self, clustering_engine):
        """Test semantic similarity for identical keywords."""
        similarity = clustering_engine._calculate_semantic_similarity("seo tools", "seo tools")
        assert similarity == 1.0

    def test_semantic_similarity_no_overlap(self, clustering_engine):
        """Test semantic similarity for keywords with no overlap."""
        similarity = clustering_engine._calculate_semantic_similarity("seo", "marketing")
        assert similarity == 0.0

    def test_semantic_similarity_partial_overlap(self, clustering_engine):
        """Test semantic similarity for keywords with partial overlap."""
        similarity = clustering_engine._calculate_semantic_similarity("seo tools", "seo software")
        assert 0 < similarity < 1

    def test_cluster_by_semantic_similarity(self, clustering_engine):
        """Test clustering by semantic similarity."""
        keywords = ["seo tools", "seo software", "marketing tools", "marketing software"]
        clusters = clustering_engine.cluster_by_semantic_similarity(keywords, similarity_threshold=0.5)
        assert len(clusters) > 0
        assert all("primary_keyword" in c for c in clusters)
        assert all("keywords" in c for c in clusters)

    def test_cluster_by_search_volume(self, clustering_engine):
        """Test clustering by search volume."""
        keywords = [
            {"keyword": "seo", "search_volume": 5000},
            {"keyword": "seo tools", "search_volume": 2000},
            {"keyword": "marketing", "search_volume": 8000},
        ]
        clusters = clustering_engine.cluster_by_search_volume(keywords, volume_range=1000)
        assert len(clusters) > 0
        assert all("volume_range" in c for c in clusters)

    def test_cluster_by_search_intent(self, clustering_engine):
        """Test clustering by search intent."""
        keywords = [
            {"keyword": "seo", "search_intent": "informational"},
            {"keyword": "buy seo tools", "search_intent": "commercial"},
            {"keyword": "seo tutorial", "search_intent": "informational"},
        ]
        clusters = clustering_engine.cluster_by_search_intent(keywords)
        assert len(clusters) == 2
        assert any(c.get("search_intent") == "informational" for c in clusters)
        assert any(c.get("search_intent") == "commercial" for c in clusters)


class TestLongTailKeywordIdentifier:
    """Tests for long-tail keyword identifier."""

    @pytest.fixture
    def identifier(self):
        """Create identifier instance."""
        return LongTailKeywordIdentifier()

    def test_is_long_tail_three_words(self, identifier):
        """Test long-tail identification for three-word keywords."""
        keyword = {"keyword": "best seo tools", "search_volume": 500, "keyword_difficulty": 25}
        assert identifier._is_long_tail(keyword) is True

    def test_is_long_tail_high_volume(self, identifier):
        """Test long-tail identification rejects high volume."""
        keyword = {"keyword": "best seo tools", "search_volume": 5000, "keyword_difficulty": 25}
        assert identifier._is_long_tail(keyword) is False

    def test_is_long_tail_high_difficulty(self, identifier):
        """Test long-tail identification rejects high difficulty."""
        keyword = {"keyword": "best seo tools", "search_volume": 500, "keyword_difficulty": 60}
        assert identifier._is_long_tail(keyword) is False

    def test_is_long_tail_two_words(self, identifier):
        """Test long-tail identification rejects two-word keywords."""
        keyword = {"keyword": "seo tools", "search_volume": 500, "keyword_difficulty": 25}
        assert identifier._is_long_tail(keyword) is False

    def test_calculate_long_tail_potential(self, identifier):
        """Test long-tail potential calculation."""
        keyword = {"keyword": "best seo tools for beginners", "search_volume": 500, "keyword_difficulty": 20}
        potential = identifier.calculate_long_tail_potential(keyword)
        assert 0 <= potential <= 100

    def test_rank_long_tail_keywords(self, identifier):
        """Test ranking of long-tail keywords."""
        keywords = [
            {"keyword": "best seo tools", "search_volume": 500, "keyword_difficulty": 25},
            {"keyword": "best seo tools for beginners", "search_volume": 300, "keyword_difficulty": 20},
            {"keyword": "seo tools for small business", "search_volume": 400, "keyword_difficulty": 30},
        ]
        ranked = identifier.rank_long_tail_keywords(keywords)
        assert len(ranked) > 0
        assert all("long_tail_potential" in k for k in ranked)


class TestQuestionKeywordIdentifier:
    """Tests for question keyword identifier."""

    @pytest.fixture
    def identifier(self):
        """Create identifier instance."""
        return QuestionKeywordIdentifier()

    def test_is_question_keyword_how(self, identifier):
        """Test question identification for 'how' keywords."""
        keyword = {"keyword": "how to do seo"}
        assert identifier._is_question_keyword(keyword) is True

    def test_is_question_keyword_what(self, identifier):
        """Test question identification for 'what' keywords."""
        keyword = {"keyword": "what is seo"}
        assert identifier._is_question_keyword(keyword) is True

    def test_is_question_keyword_why(self, identifier):
        """Test question identification for 'why' keywords."""
        keyword = {"keyword": "why is seo important"}
        assert identifier._is_question_keyword(keyword) is True

    def test_is_question_keyword_non_question(self, identifier):
        """Test question identification rejects non-questions."""
        keyword = {"keyword": "seo tools"}
        assert identifier._is_question_keyword(keyword) is False

    def test_calculate_featured_snippet_potential(self, identifier):
        """Test featured snippet potential calculation."""
        keyword = {"keyword": "how to do seo", "search_volume": 1000, "keyword_difficulty": 30}
        potential = identifier.calculate_featured_snippet_potential(keyword)
        assert 0 <= potential <= 100

    def test_rank_question_keywords(self, identifier):
        """Test ranking of question keywords."""
        keywords = [
            {"keyword": "how to do seo", "search_volume": 1000, "keyword_difficulty": 30},
            {"keyword": "what is seo", "search_volume": 2000, "keyword_difficulty": 25},
            {"keyword": "why is seo important", "search_volume": 500, "keyword_difficulty": 35},
        ]
        ranked = identifier.rank_question_keywords(keywords)
        assert len(ranked) > 0
        assert all("featured_snippet_potential" in k for k in ranked)


class TestKeywordTrendAnalyzer:
    """Tests for keyword trend analyzer."""

    @pytest.fixture
    def analyzer(self):
        """Create analyzer instance."""
        return KeywordTrendAnalyzer()

    def test_analyze_trend_rising(self, analyzer):
        """Test trend analysis for rising keywords."""
        historical_data = [
            {"date": "2024-01-01", "search_volume": 1000},
            {"date": "2024-02-01", "search_volume": 1500},
            {"date": "2024-03-01", "search_volume": 2000},
        ]
        trend = analyzer.analyze_trend("seo", historical_data)
        assert trend["trend_direction"] == "rising"
        assert trend["trend_percentage"] > 0

    def test_analyze_trend_declining(self, analyzer):
        """Test trend analysis for declining keywords."""
        historical_data = [
            {"date": "2024-01-01", "search_volume": 2000},
            {"date": "2024-02-01", "search_volume": 1500},
            {"date": "2024-03-01", "search_volume": 1000},
        ]
        trend = analyzer.analyze_trend("seo", historical_data)
        assert trend["trend_direction"] == "declining"
        assert trend["trend_percentage"] < 0

    def test_analyze_trend_stable(self, analyzer):
        """Test trend analysis for stable keywords."""
        historical_data = [
            {"date": "2024-01-01", "search_volume": 1000},
            {"date": "2024-02-01", "search_volume": 1050},
            {"date": "2024-03-01", "search_volume": 1000},
        ]
        trend = analyzer.analyze_trend("seo", historical_data)
        assert trend["trend_direction"] == "stable"

    def test_identify_emerging_keywords(self, analyzer):
        """Test identification of emerging keywords."""
        keywords = [
            {"keyword": "seo", "trend_direction": "rising", "trend_percentage": 25},
            {"keyword": "marketing", "trend_direction": "stable", "trend_percentage": 2},
            {"keyword": "ai seo", "trend_direction": "rising", "trend_percentage": 50},
        ]
        emerging = analyzer.identify_emerging_keywords(keywords, growth_threshold=20)
        assert len(emerging) == 2
        assert all(k["trend_direction"] == "rising" for k in emerging)


class TestKeywordGapAnalyzer:
    """Tests for keyword gap analyzer."""

    @pytest.fixture
    def analyzer(self):
        """Create analyzer instance."""
        return KeywordGapAnalyzer()

    def test_analyze_keyword_gap(self, analyzer):
        """Test keyword gap analysis."""
        target_keywords = [
            {"keyword": "seo"},
            {"keyword": "seo tools"},
        ]
        competitor_keywords = [
            {"keyword": "seo"},
            {"keyword": "seo tools"},
            {"keyword": "seo software"},
            {"keyword": "seo services"},
        ]
        gap = analyzer.analyze_keyword_gap(target_keywords, competitor_keywords)
        assert gap["gap_keywords_count"] == 2
        assert gap["gap_percentage"] == 50.0

    def test_find_quick_win_keywords(self, analyzer):
        """Test finding quick win keywords."""
        target_keywords = [{"keyword": "seo"}]
        competitor_keywords = [
            {"keyword": "seo", "search_volume": 5000, "keyword_difficulty": 70},
            {"keyword": "best seo tools", "search_volume": 500, "keyword_difficulty": 25},
            {"keyword": "seo for beginners", "search_volume": 800, "keyword_difficulty": 30},
        ]
        quick_wins = analyzer.find_quick_win_keywords(
            target_keywords, competitor_keywords, difficulty_threshold=40, volume_threshold=100
        )
        assert len(quick_wins) > 0
        assert all(kw["keyword_difficulty"] <= 40 for kw in quick_wins)

    def test_find_strategic_keywords(self, analyzer):
        """Test finding strategic keywords."""
        target_keywords = [{"keyword": "seo"}]
        competitor_keywords = [
            {"keyword": "seo", "search_volume": 5000, "keyword_difficulty": 70},
            {"keyword": "digital marketing", "search_volume": 8000, "keyword_difficulty": 50},
            {"keyword": "online marketing", "search_volume": 6000, "keyword_difficulty": 55},
        ]
        strategic = analyzer.find_strategic_keywords(
            target_keywords, competitor_keywords, difficulty_threshold=60, volume_threshold=5000
        )
        assert len(strategic) > 0
        assert all(kw["search_volume"] >= 5000 for kw in strategic)


class TestKeywordResearchService:
    """Tests for main keyword research service."""

    @pytest.fixture
    def service(self):
        """Create service instance."""
        return KeywordResearchService()

    @pytest.mark.asyncio
    async def test_get_keyword_metrics(self, service):
        """Test getting keyword metrics."""
        metrics = await service.get_keyword_metrics("seo")
        assert "keyword" in metrics
        assert "search_volume" in metrics
        assert "keyword_difficulty" in metrics
        assert "is_long_tail" in metrics
        assert "is_question_keyword" in metrics

    def test_calculate_overall_opportunity_score(self, service):
        """Test overall opportunity score calculation."""
        discovered = [
            {"keyword": "seo", "keyword_difficulty": 25, "search_volume": 5000},
            {"keyword": "seo tools", "keyword_difficulty": 35, "search_volume": 2000},
        ]
        long_tail = [
            {"keyword": "best seo tools for beginners", "keyword_difficulty": 20, "search_volume": 500},
        ]
        questions = [
            {"keyword": "how to do seo", "keyword_difficulty": 30, "search_volume": 1000},
        ]
        score = service._calculate_overall_opportunity_score(discovered, long_tail, questions)
        assert 0 <= score <= 100
