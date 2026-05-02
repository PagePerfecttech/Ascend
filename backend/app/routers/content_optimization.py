"""Router for Content Optimization Engine endpoints."""
import logging
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query
from app.schemas.content_optimization import (
    ContentGenerationRequest,
    ContentGenerationResponse,
    ContentOptimizationRequest,
    ContentOptimizationResponse,
    ContentQualityScoringRequest,
    ContentQualityScoringResponse,
    BrandVoiceLearningRequest,
    BrandVoiceLearningResponse,
    ContentVariationGenerationRequest,
    ContentVariationGenerationResponse,
    ContentPublishingRequest,
    ContentPublishingResponse,
    ContentPerformanceTrackingResponse,
    ABTestingRequest,
    ABTestingResponse,
    BrandVoiceProfile,
)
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
from app.services.llm.unified_client import UnifiedLLMClient
from uuid import uuid4
from datetime import datetime
import os

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/content-optimization", tags=["content-optimization"])

# Initialize LLM client
openai_key = os.getenv("OPENAI_API_KEY")
anthropic_key = os.getenv("ANTHROPIC_API_KEY")
llm_client = UnifiedLLMClient(
    openai_api_key=openai_key,
    anthropic_api_key=anthropic_key,
) if (openai_key or anthropic_key) else None

# Initialize services
content_generator = ContentGenerationService(llm_client=llm_client)
content_optimizer = ContentOptimizationService(llm_client=llm_client)
quality_scorer = ContentQualityScorer()
brand_voice_learner = BrandVoiceLearner(llm_client=llm_client)
variation_generator = ContentVariationGenerator(llm_client=llm_client)
publishing_manager = PublishingWorkflowManager()
performance_tracker = ContentPerformanceTracker()
ab_testing_framework = ABTestingFramework()
cache_manager = ContentOptimizationCacheManager()


@router.post("/generate", response_model=ContentGenerationResponse)
async def generate_content(request: ContentGenerationRequest) -> ContentGenerationResponse:
    """Generate SEO-optimized content.

    Args:
        request: Content generation request

    Returns:
        Generated content with metadata
    """
    try:
        logger.info(f"Generating content for topic: {request.topic}")

        # Check cache
        cache_key = f"generate_{request.topic}_{','.join(request.keywords)}"
        cached = cache_manager.get(cache_key)
        if cached:
            return ContentGenerationResponse(
                content_id=str(uuid4()),
                **cached
            )

        # Generate content
        result = await content_generator.generate_content(
            topic=request.topic,
            keywords=request.keywords,
            content_type=request.content_type.value,
            target_audience=request.target_audience,
            tone=request.tone,
            length=request.length,
            include_cta=request.include_cta,
            include_internal_links=request.include_internal_links,
            include_schema_markup=request.include_schema_markup,
        )

        # Score content quality
        quality_result = quality_scorer.score_content(
            content=result["content"],
            title=result["title"],
            target_keywords=request.keywords,
            brand_voice_profile=request.brand_voice_profile.dict() if request.brand_voice_profile else None,
        )

        response = ContentGenerationResponse(
            content_id=str(uuid4()),
            title=result["title"],
            content=result["content"],
            content_type=request.content_type,
            word_count=result["word_count"],
            keywords_used=result["keywords_used"],
            quality_score=quality_result["scores"],
            recommendations=[],
            internal_link_suggestions=result["internal_link_suggestions"],
            schema_markup_suggestions=result["schema_markup_suggestions"],
            cta_suggestions=result["cta_suggestions"],
            estimated_reading_time=result["estimated_reading_time"],
        )

        # Cache result
        cache_manager.set(cache_key, response.dict())

        return response

    except Exception as e:
        logger.error(f"Content generation error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/optimize", response_model=ContentOptimizationResponse)
async def optimize_content(request: ContentOptimizationRequest) -> ContentOptimizationResponse:
    """Optimize content for SEO.

    Args:
        request: Content optimization request

    Returns:
        Optimization recommendations and optimized content
    """
    try:
        logger.info(f"Optimizing content: {request.content_id}")

        # Optimize content
        result = await content_optimizer.optimize_content(
            content=request.content,
            title=request.title,
            target_keywords=request.target_keywords,
            current_url=request.current_url,
        )

        # Score optimized content
        quality_result = quality_scorer.score_content(
            content=result["optimized_content"],
            title=result["optimized_title"],
            target_keywords=request.target_keywords,
            brand_voice_profile=request.brand_voice_profile.dict() if request.brand_voice_profile else None,
        )

        return ContentOptimizationResponse(
            content_id=request.content_id,
            optimized_content=result["optimized_content"],
            optimized_title=result["optimized_title"],
            quality_score=quality_result["scores"],
            recommendations=result["recommendations"],
            changes_made=result["changes_made"],
            estimated_ranking_improvement=result["estimated_ranking_improvement"],
        )

    except Exception as e:
        logger.error(f"Content optimization error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/score", response_model=ContentQualityScoringResponse)
async def score_content_quality(request: ContentQualityScoringRequest) -> ContentQualityScoringResponse:
    """Score content quality.

    Args:
        request: Content quality scoring request

    Returns:
        Quality score and recommendations
    """
    try:
        logger.info(f"Scoring content quality")

        result = quality_scorer.score_content(
            content=request.content,
            title=request.title,
            target_keywords=request.target_keywords,
        )

        return ContentQualityScoringResponse(
            quality_score=result["scores"],
            strengths=result["strengths"],
            weaknesses=result["weaknesses"],
            recommendations=[],
        )

    except Exception as e:
        logger.error(f"Content quality scoring error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/brand-voice/learn", response_model=BrandVoiceLearningResponse)
async def learn_brand_voice(request: BrandVoiceLearningRequest) -> BrandVoiceLearningResponse:
    """Learn brand voice from sample content.

    Args:
        request: Brand voice learning request

    Returns:
        Learned brand voice profile
    """
    try:
        logger.info(f"Learning brand voice for: {request.brand_name}")

        result = await brand_voice_learner.learn_brand_voice(
            sample_content=request.sample_content,
            brand_name=request.brand_name,
            industry=request.industry,
            target_audience=request.target_audience,
        )

        return BrandVoiceLearningResponse(
            brand_voice_profile=result["brand_voice_profile"],
            confidence_score=result["confidence_score"],
            key_characteristics=result["key_characteristics"],
            recommendations=result["recommendations"],
        )

    except Exception as e:
        logger.error(f"Brand voice learning error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/variations/generate", response_model=ContentVariationGenerationResponse)
async def generate_variations(request: ContentVariationGenerationRequest) -> ContentVariationGenerationResponse:
    """Generate content variations for A/B testing.

    Args:
        request: Content variation generation request

    Returns:
        Generated variations
    """
    try:
        logger.info(f"Generating {request.variation_count} content variations")

        result = await variation_generator.generate_variations(
            content=request.content,
            title=request.title,
            variation_count=request.variation_count,
            variation_types=request.variation_types,
            brand_voice_profile=request.brand_voice_profile.dict() if request.brand_voice_profile else None,
        )

        return ContentVariationGenerationResponse(
            content_id=request.content_id,
            variations=result["variations"],
            variation_count=result["variation_count"],
        )

    except Exception as e:
        logger.error(f"Content variation generation error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/publish", response_model=ContentPublishingResponse)
async def publish_content(request: ContentPublishingRequest) -> ContentPublishingResponse:
    """Publish content through workflow.

    Args:
        request: Content publishing request

    Returns:
        Publishing result
    """
    try:
        logger.info(f"Publishing content: {request.content_id}")

        # Create publishing workflow
        workflow = await publishing_manager.create_publishing_workflow(
            content_id=request.content_id,
            title=request.title,
            content=request.content,
            target_url=request.target_url,
            require_approval=request.require_approval,
            cms_platform=request.cms_platform,
            tags=request.tags,
            categories=request.categories,
        )

        # Auto-advance through workflow steps if no approval required
        if not request.require_approval:
            while workflow["status"] != "completed":
                workflow = await publishing_manager.advance_workflow(workflow["workflow_id"])

        # Publish content
        publish_result = await publishing_manager.publish_content(
            workflow["workflow_id"],
            cms_credentials=request.cms_credentials,
        )

        return ContentPublishingResponse(
            content_id=request.content_id,
            published_url=publish_result["published_url"],
            publish_status=publish_result["publish_status"],
            published_at=publish_result["published_at"],
            workflow_steps=workflow["steps"],
        )

    except Exception as e:
        logger.error(f"Content publishing error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/performance/track")
async def track_performance(
    content_id: str = Query(..., description="Content ID"),
    published_url: str = Query(..., description="Published URL"),
) -> dict:
    """Start tracking content performance.

    Args:
        content_id: Content ID
        published_url: Published URL

    Returns:
        Performance tracking data
    """
    try:
        logger.info(f"Starting performance tracking for: {content_id}")

        result = await performance_tracker.track_performance(
            content_id=content_id,
            published_url=published_url,
        )

        return result

    except Exception as e:
        logger.error(f"Performance tracking error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/performance/{content_id}", response_model=ContentPerformanceTrackingResponse)
async def get_performance(content_id: str) -> ContentPerformanceTrackingResponse:
    """Get content performance summary.

    Args:
        content_id: Content ID

    Returns:
        Performance summary
    """
    try:
        logger.info(f"Getting performance for: {content_id}")

        result = await performance_tracker.get_performance_summary(content_id)

        return ContentPerformanceTrackingResponse(
            content_id=result["content_id"],
            published_url=result["published_url"],
            metrics=result["metrics"],
            organic_traffic=result["organic_traffic"],
            keyword_rankings=result["keyword_rankings"],
            engagement_rate=result["engagement_rate"],
            conversion_rate=result["conversion_rate"],
            estimated_revenue=result["estimated_revenue"],
            performance_score=result["performance_score"],
        )

    except Exception as e:
        logger.error(f"Performance retrieval error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ab-testing/create", response_model=ABTestingResponse)
async def create_ab_test(request: ABTestingRequest) -> ABTestingResponse:
    """Create A/B test.

    Args:
        request: A/B testing request

    Returns:
        Created test
    """
    try:
        logger.info(f"Creating A/B test: {request.test_name}")

        result = await ab_testing_framework.create_test(
            content_id=request.content_id,
            test_name=request.test_name,
            variant_a=request.variant_a,
            variant_b=request.variant_b,
            test_duration_days=request.test_duration_days,
            success_metric=request.success_metric,
            traffic_split=request.traffic_split,
        )

        return ABTestingResponse(
            test_id=result["test_id"],
            content_id=result["content_id"],
            test_name=result["test_name"],
            status=result["status"],
            variants=result["variants"],
            winner=result["winner"],
            confidence_level=result["confidence_level"],
            recommendation=result["recommendation"],
        )

    except Exception as e:
        logger.error(f"A/B test creation error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/ab-testing/{test_id}", response_model=ABTestingResponse)
async def get_ab_test_results(test_id: str) -> ABTestingResponse:
    """Get A/B test results.

    Args:
        test_id: Test ID

    Returns:
        Test results
    """
    try:
        logger.info(f"Getting A/B test results: {test_id}")

        result = await ab_testing_framework.get_test_results(test_id)

        return ABTestingResponse(
            test_id=result["test_id"],
            content_id=result["content_id"],
            test_name=result["test_name"],
            status=result["status"],
            variants=result["variants"],
            winner=result["winner"],
            confidence_level=result["confidence_level"],
            recommendation=result["recommendation"],
        )

    except Exception as e:
        logger.error(f"A/B test retrieval error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check() -> dict:
    """Health check endpoint.

    Returns:
        Health status
    """
    return {"status": "healthy", "service": "content-optimization"}


@router.on_event("shutdown")
async def shutdown_services():
    """Close service connections on shutdown."""
    await content_generator.close()
    await content_optimizer.close()
    await brand_voice_learner.close()
    await variation_generator.close()
    await publishing_manager.close()
    await performance_tracker.close()
    await ab_testing_framework.close()
    cache_manager.close()
