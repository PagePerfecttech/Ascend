"""Unit tests for SEO Analysis Engine."""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.services.seo_analysis import (
    OnPageAnalyzer,
    TechnicalAnalyzer,
    KeywordAnalyzer,
    ContentAnalyzer,
    BacklinkAnalyzer,
    CompetitorAnalyzer,
    ScoringSystem,
    AnalysisCacheManager,
)
from app.schemas.seo_analysis import (
    OnPageSEOAnalysisResult,
    TechnicalSEOAuditResult,
    KeywordAnalysisResult,
    ContentAnalysisResult,
    BacklinkAnalysisResult,
    CompetitorAnalysisResult,
    SEOScoringResult,
)


class TestOnPageAnalyzer:
    """Tests for on-page SEO analyzer."""

    @pytest.mark.asyncio
    async def test_analyze_on_page_with_valid_url(self):
        """Test on-page analysis with valid URL."""
        analyzer = OnPageAnalyzer()

        # Mock the fetch_url method
        html_content = """
        <html>
            <head>
                <title>Test Page</title>
                <meta name="description" content="Test description">
            </head>
            <body>
                <h1>Main Heading</h1>
                <p>This is test content with keywords.</p>
                <img src="test.jpg" alt="Test image">
                <a href="/internal">Internal link</a>
            </body>
        </html>
        """

        with patch.object(analyzer, 'fetch_url', return_value=html_content):
            result = await analyzer.analyze(
                "https://example.com",
                target_keywords=["test", "keywords"]
            )

        assert isinstance(result, OnPageSEOAnalysisResult)
        assert result.url == "https://example.com"
        assert result.title == "Test Page"
        assert result.meta_description == "Test description"
        assert len(result.h1_tags) > 0
        assert result.overall_score >= 0
        assert result.overall_score <= 100

    @pytest.mark.asyncio
    async def test_analyze_on_page_missing_elements(self):
        """Test on-page analysis detects missing elements."""
        analyzer = OnPageAnalyzer()

        html_content = "<html><body><p>No title or meta</p></body></html>"

        with patch.object(analyzer, 'fetch_url', return_value=html_content):
            result = await analyzer.analyze("https://example.com")

        assert result.title is None
        assert result.meta_description is None
        assert len(result.h1_tags) == 0
        assert len(result.issues) > 0

    @pytest.mark.asyncio
    async def test_on_page_score_calculation(self):
        """Test on-page score calculation."""
        analyzer = OnPageAnalyzer()

        html_content = """
        <html>
            <head>
                <title>Perfect Title Tag</title>
                <meta name="description" content="Perfect meta description for search results">
            </head>
            <body>
                <h1>Main Heading</h1>
                <p>Content with keywords and more keywords here.</p>
                <img src="test.jpg" alt="Descriptive alt text">
                <a href="/internal">Internal link</a>
                <a href="/internal2">Another link</a>
            </body>
        </html>
        """

        with patch.object(analyzer, 'fetch_url', return_value=html_content):
            result = await analyzer.analyze(
                "https://example.com",
                target_keywords=["keywords"],
                page_speed_score=90.0
            )

        assert result.overall_score > 50  # Should have decent score


class TestTechnicalAnalyzer:
    """Tests for technical SEO analyzer."""

    @pytest.mark.asyncio
    async def test_analyze_technical_audit(self):
        """Test technical SEO audit."""
        analyzer = TechnicalAnalyzer()

        with patch.object(analyzer, '_check_sitemap', return_value=True), \
             patch.object(analyzer, '_check_robots_txt', return_value=True), \
             patch.object(analyzer, '_check_mobile_friendly', return_value=True), \
             patch.object(analyzer, '_check_ssl', return_value=True), \
             patch.object(analyzer, 'fetch_url', return_value="<html></html>"):

            result = await analyzer.analyze(
                "example.com",
                core_web_vitals_score=85.0,
                crawl_errors_count=0,
                indexation_coverage=95.0
            )

        assert isinstance(result, TechnicalSEOAuditResult)
        assert result.domain == "https://example.com"
        assert result.has_sitemap is True
        assert result.has_robots_txt is True
        assert result.is_mobile_friendly is True
        assert result.ssl_configured is True
        assert result.overall_score > 0

    @pytest.mark.asyncio
    async def test_technical_audit_detects_issues(self):
        """Test technical audit detects issues."""
        analyzer = TechnicalAnalyzer()

        with patch.object(analyzer, '_check_sitemap', return_value=False), \
             patch.object(analyzer, '_check_robots_txt', return_value=False), \
             patch.object(analyzer, '_check_mobile_friendly', return_value=False), \
             patch.object(analyzer, '_check_ssl', return_value=False), \
             patch.object(analyzer, 'fetch_url', return_value="<html></html>"):

            result = await analyzer.analyze(
                "example.com",
                core_web_vitals_score=30.0,
                crawl_errors_count=10,
                indexation_coverage=50.0
            )

        assert len(result.issues) > 0
        assert result.overall_score < 50


class TestKeywordAnalyzer:
    """Tests for keyword analyzer."""

    @pytest.mark.asyncio
    async def test_analyze_keywords(self):
        """Test keyword analysis."""
        analyzer = KeywordAnalyzer()

        keywords = ["python programming", "web development", "how to learn python"]

        result = await analyzer.analyze(keywords)

        assert isinstance(result, KeywordAnalysisResult)
        assert result.target_keywords == keywords
        assert len(result.analyzed_keywords) > 0
        assert result.opportunity_score >= 0
        assert result.opportunity_score <= 100

    @pytest.mark.asyncio
    async def test_keyword_analysis_identifies_long_tail(self):
        """Test keyword analysis identifies long-tail keywords."""
        analyzer = KeywordAnalyzer()

        keywords = ["python", "python programming", "how to learn python programming"]

        result = await analyzer.analyze(keywords)

        # Long-tail keywords should be identified
        assert len(result.long_tail_keywords) > 0

    @pytest.mark.asyncio
    async def test_keyword_analysis_identifies_questions(self):
        """Test keyword analysis identifies question-based keywords."""
        analyzer = KeywordAnalyzer()

        keywords = ["how to learn python", "what is web development", "why use python"]

        result = await analyzer.analyze(keywords)

        # Question keywords should be identified
        assert len(result.question_keywords) > 0


class TestContentAnalyzer:
    """Tests for content analyzer."""

    @pytest.mark.asyncio
    async def test_analyze_content(self):
        """Test content analysis."""
        analyzer = ContentAnalyzer()

        html_content = """
        <html>
            <head><title>Test Article</title></head>
            <body>
                <h1>Main Title</h1>
                <p>This is a comprehensive article about python programming.
                   Python is a great language for web development.
                   Learning python is easy and fun.</p>
                <img src="test.jpg" alt="Python code">
                <h2>Subheading</h2>
                <p>More content here about python and programming.</p>
            </body>
        </html>
        """

        with patch.object(analyzer, 'fetch_url', return_value=html_content):
            result = await analyzer.analyze(
                "https://example.com/article",
                target_keywords=["python", "programming"]
            )

        assert isinstance(result, ContentAnalysisResult)
        assert result.url == "https://example.com/article"
        assert result.word_count > 0
        assert result.overall_score >= 0
        assert result.overall_score <= 100

    @pytest.mark.asyncio
    async def test_content_analysis_finds_keywords(self):
        """Test content analysis finds target keywords."""
        analyzer = ContentAnalyzer()

        html_content = "<html><body><p>Python programming is great.</p></body></html>"

        with patch.object(analyzer, 'fetch_url', return_value=html_content):
            result = await analyzer.analyze(
                "https://example.com",
                target_keywords=["python", "programming", "missing"]
            )

        assert "python" in result.target_keywords_found
        assert "programming" in result.target_keywords_found
        assert "missing" in result.missing_keywords


class TestBacklinkAnalyzer:
    """Tests for backlink analyzer."""

    @pytest.mark.asyncio
    async def test_analyze_backlinks(self):
        """Test backlink analysis."""
        analyzer = BacklinkAnalyzer()

        result = await analyzer.analyze(
            "example.com",
            backlink_data={
                "total_backlinks": 150,
                "referring_domains": 45,
                "dofollow_links": 120,
                "nofollow_links": 30,
                "backlinks": [],
                "lost_backlinks": [],
                "new_links_last_month": 5,
                "lost_links_last_month": 2,
            }
        )

        assert isinstance(result, BacklinkAnalysisResult)
        assert result.domain == "example.com"
        assert result.total_backlinks == 150
        assert result.referring_domains == 45
        assert result.overall_score > 0

    @pytest.mark.asyncio
    async def test_backlink_analysis_identifies_opportunities(self):
        """Test backlink analysis identifies opportunities."""
        analyzer = BacklinkAnalyzer()

        result = await analyzer.analyze(
            "example.com",
            competitor_domains=["competitor1.com", "competitor2.com"]
        )

        assert len(result.backlink_opportunities) > 0


class TestCompetitorAnalyzer:
    """Tests for competitor analyzer."""

    @pytest.mark.asyncio
    async def test_analyze_competitor(self):
        """Test competitor analysis."""
        analyzer = CompetitorAnalyzer()

        result = await analyzer.analyze(
            "example.com",
            "competitor.com",
            target_keywords=["python", "programming"],
            competitor_data={
                "competitor.com": {
                    "keywords": [
                        {"keyword": "python", "ranking_position": 3, "search_volume": 5000, "traffic_estimate": 500},
                        {"keyword": "programming", "ranking_position": 5, "search_volume": 3000, "traffic_estimate": 300},
                    ],
                    "content_types": {"blog_posts": 50, "guides": 10, "videos": 5},
                    "link_sources": {"guest_posts": 15, "resource_pages": 8},
                }
            },
            target_data={
                "example.com": {
                    "keywords": {
                        "python": {"ranking_position": 15, "search_volume": 5000, "traffic_estimate": 200},
                        "programming": {"ranking_position": 20, "search_volume": 3000, "traffic_estimate": 100},
                    }
                }
            }
        )

        assert isinstance(result, CompetitorAnalysisResult)
        assert result.competitor_domain == "competitor.com"
        assert result.target_domain == "example.com"
        assert result.overall_competitiveness_score >= 0


class TestScoringSystem:
    """Tests for SEO scoring system."""

    def test_calculate_overall_score(self):
        """Test overall score calculation."""
        system = ScoringSystem()

        # Create mock results
        on_page_result = MagicMock()
        on_page_result.overall_score = 80.0
        on_page_result.issues = []
        on_page_result.title = "Test"
        on_page_result.meta_description = "Test"
        on_page_result.h1_tags = ["Test"]
        on_page_result.images_count = 5
        on_page_result.images_with_alt_text = 5
        on_page_result.word_count = 1000
        on_page_result.readability_score = 75.0

        technical_result = MagicMock()
        technical_result.overall_score = 75.0
        technical_result.issues = []
        technical_result.has_sitemap = True
        technical_result.has_robots_txt = True
        technical_result.is_mobile_friendly = True
        technical_result.ssl_configured = True
        technical_result.core_web_vitals_score = 80.0

        keyword_result = MagicMock()
        keyword_result.opportunity_score = 70.0
        keyword_result.analyzed_keywords = []
        keyword_result.long_tail_keywords = []
        keyword_result.keyword_gaps = []

        content_result = MagicMock()
        content_result.overall_score = 85.0
        content_result.word_count = 1500
        content_result.readability_score = 80.0

        backlink_result = MagicMock()
        backlink_result.overall_score = 65.0
        backlink_result.total_backlinks = 100
        backlink_result.lost_backlinks = []
        backlink_result.backlink_opportunities = []

        result = system.calculate_overall_score(
            "example.com",
            on_page_result=on_page_result,
            technical_result=technical_result,
            keyword_result=keyword_result,
            content_result=content_result,
            backlink_result=backlink_result,
        )

        assert isinstance(result, SEOScoringResult)
        assert result.domain == "example.com"
        assert result.overall_seo_score > 0
        assert result.overall_seo_score <= 100
        assert len(result.top_priorities) >= 0
        assert len(result.quick_wins) >= 0
        assert len(result.long_term_strategies) >= 0

    def test_score_interpretation(self):
        """Test score interpretation."""
        system = ScoringSystem()

        assert "Excellent" in system.get_score_interpretation(85.0)
        assert "Good" in system.get_score_interpretation(65.0)
        assert "Fair" in system.get_score_interpretation(45.0)
        assert "Poor" in system.get_score_interpretation(25.0)
        assert "Critical" in system.get_score_interpretation(10.0)


class TestAnalysisCacheManager:
    """Tests for analysis cache manager."""

    def test_cache_manager_initialization(self):
        """Test cache manager initialization."""
        manager = AnalysisCacheManager(redis_url=None)
        assert manager.ttl_seconds == 24 * 3600

    def test_generate_cache_key(self):
        """Test cache key generation."""
        manager = AnalysisCacheManager(redis_url=None)

        key1 = manager._generate_cache_key("on_page", "example.com", {"url": "https://example.com"})
        key2 = manager._generate_cache_key("on_page", "example.com", {"url": "https://example.com"})

        # Same parameters should generate same key
        assert key1 == key2

        # Different parameters should generate different key
        key3 = manager._generate_cache_key("on_page", "example.com", {"url": "https://other.com"})
        assert key1 != key3

    def test_cache_get_without_redis(self):
        """Test cache get without Redis."""
        manager = AnalysisCacheManager(redis_url=None)

        result = manager.get("on_page", "example.com", {})
        assert result is None

    def test_cache_set_without_redis(self):
        """Test cache set without Redis."""
        manager = AnalysisCacheManager(redis_url=None)

        result = manager.set("on_page", "example.com", {}, {"test": "data"})
        assert result is False


@pytest.mark.asyncio
async def test_seo_analysis_integration():
    """Integration test for SEO analysis."""
    on_page_analyzer = OnPageAnalyzer()
    keyword_analyzer = KeywordAnalyzer()
    scoring_system = ScoringSystem()

    # Mock on-page analysis
    html_content = """
    <html>
        <head>
            <title>Test Page</title>
            <meta name="description" content="Test description">
        </head>
        <body>
            <h1>Main Heading</h1>
            <p>This is test content with keywords.</p>
        </body>
    </html>
    """

    with patch.object(on_page_analyzer, 'fetch_url', return_value=html_content):
        on_page_result = await on_page_analyzer.analyze(
            "https://example.com",
            target_keywords=["test", "keywords"]
        )

    # Perform keyword analysis
    keyword_result = await keyword_analyzer.analyze(["test", "keywords"])

    # Calculate overall score
    overall_result = scoring_system.calculate_overall_score(
        "example.com",
        on_page_result=on_page_result,
        keyword_result=keyword_result,
    )

    assert overall_result.overall_seo_score > 0
    assert len(overall_result.long_term_strategies) > 0
