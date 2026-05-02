"""Unit tests for content optimization services."""
import pytest
import asyncio
from app.services.content_optimization import (
    ContentGenerationService,
    ContentOptimizationService,
    ContentQualityScorer,
    BrandVoiceLearner,
    ContentVariationGenerator,
    PublishingWorkflowManager,
    ContentPerformanceTracker,
    ABTestingFramework,
    ContentOptimizationCacheManager,
)


class TestContentQualityScorer:
    """Tests for content quality scorer."""

    def setup_method(self):
        """Setup test fixtures."""
        self.scorer = ContentQualityScorer()

    def test_score_content_basic(self):
        """Test basic content scoring."""
        content = """
        # Main Heading
        
        This is a test article about SEO optimization. SEO is important for ranking.
        
        ## Subheading
        
        SEO optimization involves many factors. Keywords are crucial for SEO success.
        """
        title = "SEO Optimization Guide"
        keywords = ["SEO", "optimization"]

        result = self.scorer.score_content(content, title, keywords)

        assert "scores" in result
        assert "overall_score" in result
        assert result["overall_score"] >= 0
        assert result["overall_score"] <= 100
        assert "strengths" in result
        assert "weaknesses" in result

    def test_keyword_optimization_score(self):
        """Test keyword optimization scoring."""
        content = "SEO optimization is important. SEO helps with rankings. Optimization improves visibility."
        title = "SEO Optimization"
        keywords = ["SEO", "optimization"]

        score = self.scorer._score_keyword_optimization(content, title, keywords)

        assert score > 0
        assert score <= 100

    def test_readability_score(self):
        """Test readability scoring."""
        content = "This is a simple sentence. Another simple sentence. And another one."

        score = self.scorer._score_readability(content)

        assert score >= 0
        assert score <= 100

    def test_originality_score(self):
        """Test originality scoring."""
        content = "Unique content with different words and phrases. Not repetitive at all."

        score = self.scorer._score_originality(content)

        assert score >= 0
        assert score <= 100

    def test_engagement_potential_score(self):
        """Test engagement potential scoring."""
        content = """
        # Heading
        
        - List item 1
        - List item 2
        
        **Bold text** and *italic text*.
        
        What about questions? Yes, they help engagement!
        """

        score = self.scorer._score_engagement_potential(content)

        assert score > 50  # Should be higher due to engagement elements

    def test_seo_friendliness_score(self):
        """Test SEO friendliness scoring."""
        content = "# Main Heading\n\n" + " ".join(["word"] * 1500)  # 1500+ words
        title = "SEO Friendly Title"

        score = self.scorer._score_seo_friendliness(content, title)

        assert score > 50  # Should be higher due to good structure


class TestPublishingWorkflowManager:
    """Tests for publishing workflow manager."""

    @pytest.mark.asyncio
    async def test_create_workflow(self):
        """Test workflow creation."""
        manager = PublishingWorkflowManager()

        workflow = await manager.create_publishing_workflow(
            content_id="test-123",
            title="Test Article",
            content="Test content",
            target_url="https://example.com/test",
            require_approval=True,
        )

        assert workflow["workflow_id"]
        assert workflow["content_id"] == "test-123"
        assert workflow["status"] == "in_progress"
        assert len(workflow["steps"]) > 0

    @pytest.mark.asyncio
    async def test_advance_workflow(self):
        """Test workflow advancement."""
        manager = PublishingWorkflowManager()

        workflow = await manager.create_publishing_workflow(
            content_id="test-123",
            title="Test Article",
            content="Test content",
            target_url="https://example.com/test",
        )

        workflow_id = workflow["workflow_id"]
        initial_step = workflow["current_step_index"]

        updated = await manager.advance_workflow(workflow_id)

        assert updated["current_step_index"] > initial_step

    @pytest.mark.asyncio
    async def test_reject_workflow(self):
        """Test workflow rejection."""
        manager = PublishingWorkflowManager()

        workflow = await manager.create_publishing_workflow(
            content_id="test-123",
            title="Test Article",
            content="Test content",
            target_url="https://example.com/test",
        )

        workflow_id = workflow["workflow_id"]

        # Advance to next step first
        await manager.advance_workflow(workflow_id)

        rejected = await manager.reject_workflow(
            workflow_id,
            rejection_reason="Content needs revision",
            revert_to_step=0,
        )

        assert rejected["steps"][1]["status"] == "rejected"


class TestContentPerformanceTracker:
    """Tests for content performance tracker."""

    @pytest.mark.asyncio
    async def test_track_performance(self):
        """Test performance tracking."""
        tracker = ContentPerformanceTracker()

        result = await tracker.track_performance(
            content_id="test-123",
            published_url="https://example.com/test",
        )

        assert result["content_id"] == "test-123"
        assert result["published_url"] == "https://example.com/test"

    @pytest.mark.asyncio
    async def test_record_metric(self):
        """Test metric recording."""
        tracker = ContentPerformanceTracker()

        await tracker.track_performance("test-123", "https://example.com/test")

        result = await tracker.record_metric(
            content_id="test-123",
            metric_name="organic_traffic",
            metric_value=100,
            metric_unit="visits",
        )

        assert result["organic_traffic"] == 100

    @pytest.mark.asyncio
    async def test_record_keyword_ranking(self):
        """Test keyword ranking recording."""
        tracker = ContentPerformanceTracker()

        await tracker.track_performance("test-123", "https://example.com/test")

        result = await tracker.record_keyword_ranking(
            content_id="test-123",
            keyword="test keyword",
            ranking_position=5,
        )

        assert result["keyword_rankings"]["test keyword"] == 5

    @pytest.mark.asyncio
    async def test_simulate_performance_data(self):
        """Test performance data simulation."""
        tracker = ContentPerformanceTracker()

        await tracker.track_performance("test-123", "https://example.com/test")

        result = await tracker.simulate_performance_data("test-123")

        assert result["organic_traffic"] > 0
        assert result["engagement_rate"] >= 0
        assert result["conversion_rate"] >= 0


class TestABTestingFramework:
    """Tests for A/B testing framework."""

    @pytest.mark.asyncio
    async def test_create_test(self):
        """Test A/B test creation."""
        framework = ABTestingFramework()

        test = await framework.create_test(
            content_id="test-123",
            test_name="Title Test",
            variant_a="Original Title",
            variant_b="New Title",
        )

        assert test["test_id"]
        assert test["status"] == "running"
        assert len(test["variants"]) == 2

    @pytest.mark.asyncio
    async def test_record_visitor(self):
        """Test visitor recording."""
        framework = ABTestingFramework()

        test = await framework.create_test(
            content_id="test-123",
            test_name="Title Test",
            variant_a="Original Title",
            variant_b="New Title",
        )

        variant_id = test["variants"][0]["variant_id"]

        updated = await framework.record_visitor(test["test_id"], variant_id)

        assert updated["variants"][0]["visitors"] == 1

    @pytest.mark.asyncio
    async def test_record_conversion(self):
        """Test conversion recording."""
        framework = ABTestingFramework()

        test = await framework.create_test(
            content_id="test-123",
            test_name="Title Test",
            variant_a="Original Title",
            variant_b="New Title",
        )

        variant_id = test["variants"][0]["variant_id"]

        # Record some visitors first
        for _ in range(10):
            await framework.record_visitor(test["test_id"], variant_id)

        # Record conversions
        updated = await framework.record_conversion(
            test["test_id"],
            variant_id,
            revenue=100.0,
        )

        assert updated["variants"][0]["conversions"] == 1
        assert updated["variants"][0]["revenue"] == 100.0

    @pytest.mark.asyncio
    async def test_simulate_test_data(self):
        """Test test data simulation."""
        framework = ABTestingFramework()

        test = await framework.create_test(
            content_id="test-123",
            test_name="Title Test",
            variant_a="Original Title",
            variant_b="New Title",
        )

        result = await framework.simulate_test_data(test["test_id"])

        assert result["variants"][0]["visitors"] > 0
        assert result["variants"][1]["visitors"] > 0
        # Winner may be None if scores are equal, so just check it's a valid result
        assert "winner" in result


class TestContentOptimizationCacheManager:
    """Tests for cache manager."""

    def test_cache_set_and_get(self):
        """Test cache set and get."""
        cache = ContentOptimizationCacheManager()

        cache.set("test_key", {"data": "test_value"})
        result = cache.get("test_key")

        assert result == {"data": "test_value"}

    def test_cache_miss(self):
        """Test cache miss."""
        cache = ContentOptimizationCacheManager()

        result = cache.get("nonexistent_key")

        assert result is None

    def test_cache_invalidate(self):
        """Test cache invalidation."""
        cache = ContentOptimizationCacheManager()

        cache.set("test_key", {"data": "test_value"})
        cache.invalidate("test_key")
        result = cache.get("test_key")

        assert result is None

    def test_cache_stats(self):
        """Test cache statistics."""
        cache = ContentOptimizationCacheManager()

        cache.set("key1", "value1")
        cache.get("key1")  # Hit
        cache.get("key2")  # Miss

        stats = cache.get_cache_stats()

        assert stats["hits"] == 1
        assert stats["misses"] == 1
        assert stats["sets"] == 1


class TestBrandVoiceLearner:
    """Tests for brand voice learner."""

    def test_analyze_samples(self):
        """Test sample analysis."""
        learner = BrandVoiceLearner()

        samples = [
            "This is a professional article about business.",
            "Another professional piece on corporate strategy.",
            "Professional content about enterprise solutions.",
        ]

        analysis = learner._analyze_samples(samples)

        assert analysis["total_samples"] == 3
        assert analysis["total_words"] > 0
        assert analysis["vocabulary_richness"] > 0

    def test_generate_profile_from_analysis(self):
        """Test profile generation from analysis."""
        learner = BrandVoiceLearner()

        samples = [
            "Professional business content.",
            "Corporate strategy article.",
            "Enterprise solutions guide.",
        ]

        analysis = learner._analyze_samples(samples)

        profile = learner._generate_profile_from_analysis(
            brand_name="TechCorp",
            industry="Technology",
            target_audience="Enterprise",
            analysis=analysis,
        )

        assert profile["tone"]
        assert profile["style"]
        assert profile["vocabulary_level"]
        assert profile["target_audience"] == "Enterprise"

    def test_detect_slang(self):
        """Test slang detection."""
        learner = BrandVoiceLearner()

        text_with_slang = "I gotta tell you, this is gonna be awesome!"
        text_without_slang = "I have to tell you, this is going to be excellent."

        assert learner._detect_slang(text_with_slang) is True
        assert learner._detect_slang(text_without_slang) is False

    def test_detect_technical_terms(self):
        """Test technical term detection."""
        learner = BrandVoiceLearner()

        text_with_tech = "The infrastructure uses cloud computing and algorithms."
        text_without_tech = "The system returns data via the web."

        assert learner._detect_technical_terms(text_with_tech) is True
        assert learner._detect_technical_terms(text_without_tech) is False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
