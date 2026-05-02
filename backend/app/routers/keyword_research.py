"""Keyword research API endpoints."""
import logging
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from app.services.keyword_research import KeywordResearchService
from app.schemas.seo_analysis import (
    KeywordResearchRequest,
    KeywordResearchResult,
    KeywordDifficultyRequest,
    KeywordDifficultyResponse,
    KeywordClusteringRequest,
    KeywordClusteringResponse,
    TrendAnalysisRequest,
    TrendAnalysisResponse,
    KeywordMetrics,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/keyword-research", tags=["keyword-research"])

# Initialize service
keyword_service = KeywordResearchService()


class KeywordGapAnalysisRequest(BaseModel):
    """Request for keyword gap analysis."""
    target_keywords: List[str]
    competitor_keywords: List[str]


class KeywordGapAnalysisResponse(BaseModel):
    """Response from keyword gap analysis."""
    target_keywords_count: int
    competitor_keywords_count: int
    gap_keywords_count: int
    gap_percentage: float
    opportunity_score: float
    total_gap_search_volume: int
    average_gap_difficulty: float
    gap_keywords: List[KeywordMetrics]


class KeywordMetricsRequest(BaseModel):
    """Request for keyword metrics."""
    keyword: str


class KeywordMetricsResponse(BaseModel):
    """Response with keyword metrics."""
    keyword: str
    search_volume: int
    keyword_difficulty: float
    cpc: Optional[float] = None
    is_long_tail: bool
    is_question_keyword: bool
    featured_snippet_potential: float
    api_sources: List[str]


@router.post("/research", response_model=KeywordResearchResult)
async def conduct_keyword_research(request: KeywordResearchRequest) -> KeywordResearchResult:
    """Conduct comprehensive keyword research.

    Args:
        request: Keyword research request

    Returns:
        Comprehensive keyword research result
    """
    try:
        logger.info(f"Starting keyword research for {len(request.seed_keywords)} seed keywords")

        result = await keyword_service.conduct_comprehensive_research(
            seed_keywords=request.seed_keywords,
            include_long_tail=request.include_long_tail,
            include_questions=request.include_questions,
            include_clustering=request.include_clustering,
            include_trends=request.include_trends,
            include_gap_analysis=request.include_gap_analysis,
            max_keywords=request.max_keywords,
        )

        return KeywordResearchResult(
            domain=request.target_domain or "unknown",
            seed_keywords=request.seed_keywords,
            discovered_keywords=result.get("discovered_keywords", []),
            long_tail_keywords=[
                {
                    "keyword": kw.get("keyword", ""),
                    "word_count": len(kw.get("keyword", "").split()),
                    "search_volume": kw.get("search_volume", 0),
                    "keyword_difficulty": kw.get("keyword_difficulty", 0),
                    "search_intent": kw.get("search_intent", "informational"),
                    "traffic_potential": kw.get("search_volume", 0),
                    "conversion_potential": 0.5,
                }
                for kw in result.get("long_tail_keywords", [])
            ],
            question_keywords=[
                {
                    "question": kw.get("keyword", ""),
                    "keyword_form": kw.get("keyword", ""),
                    "search_volume": kw.get("search_volume", 0),
                    "keyword_difficulty": kw.get("keyword_difficulty", 0),
                    "featured_snippet_opportunity": True,
                    "answer_length_estimate": 300,
                    "search_intent": "informational",
                }
                for kw in result.get("question_keywords", [])
            ],
            keyword_clusters=[
                {
                    "cluster_id": cluster.get("cluster_id", ""),
                    "cluster_name": cluster.get("primary_keyword", ""),
                    "keywords": cluster.get("keywords", []),
                    "primary_keyword": cluster.get("primary_keyword", ""),
                    "search_intent": "informational",
                    "average_difficulty": 50.0,
                    "average_search_volume": 1000,
                    "cluster_size": len(cluster.get("keywords", [])),
                }
                for cluster in result.get("clusters", [])
            ],
            keyword_trends=[],
            gap_analysis=None,
            total_keywords_discovered=result.get("total_keywords_discovered", 0),
            total_opportunity_score=result.get("opportunity_score", 0),
            recommendations=result.get("recommendations", []),
        )
    except Exception as e:
        logger.error(f"Keyword research error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/difficulty", response_model=KeywordDifficultyResponse)
async def calculate_keyword_difficulty(request: KeywordDifficultyRequest) -> KeywordDifficultyResponse:
    """Calculate keyword difficulty for multiple keywords.

    Args:
        request: Keyword difficulty request

    Returns:
        Keyword difficulty scores
    """
    try:
        logger.info(f"Calculating difficulty for {len(request.keywords)} keywords")

        difficulties = await keyword_service.difficulty_calculator.calculate_difficulties_batch(
            request.keywords
        )

        avg_difficulty = sum(difficulties.values()) / len(difficulties) if difficulties else 0

        return KeywordDifficultyResponse(
            keywords=difficulties,
            average_difficulty=avg_difficulty,
        )
    except Exception as e:
        logger.error(f"Difficulty calculation error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/clustering", response_model=KeywordClusteringResponse)
async def cluster_keywords(request: KeywordClusteringRequest) -> KeywordClusteringResponse:
    """Cluster keywords by semantic similarity.

    Args:
        request: Keyword clustering request

    Returns:
        Keyword clusters
    """
    try:
        logger.info(f"Clustering {len(request.keywords)} keywords")

        if request.clustering_method == "semantic":
            clusters = keyword_service.clustering_engine.cluster_by_semantic_similarity(
                request.keywords
            )
        elif request.clustering_method == "volume-based":
            # Convert to dict format for volume-based clustering
            keyword_dicts = [{"keyword": kw} for kw in request.keywords]
            clusters = keyword_service.clustering_engine.cluster_by_search_volume(
                keyword_dicts
            )
        elif request.clustering_method == "intent-based":
            keyword_dicts = [{"keyword": kw, "search_intent": "informational"} for kw in request.keywords]
            clusters = keyword_service.clustering_engine.cluster_by_search_intent(
                keyword_dicts
            )
        else:
            clusters = keyword_service.clustering_engine.cluster_by_semantic_similarity(
                request.keywords
            )

        return KeywordClusteringResponse(
            clusters=[
                {
                    "cluster_id": cluster.get("cluster_id", ""),
                    "cluster_name": cluster.get("primary_keyword", cluster.get("cluster_id", "")),
                    "keywords": cluster.get("keywords", []),
                    "primary_keyword": cluster.get("primary_keyword", ""),
                    "search_intent": "informational",
                    "average_difficulty": 50.0,
                    "average_search_volume": 1000,
                    "cluster_size": len(cluster.get("keywords", [])),
                }
                for cluster in clusters
            ],
            cluster_count=len(clusters),
        )
    except Exception as e:
        logger.error(f"Clustering error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/gap-analysis", response_model=KeywordGapAnalysisResponse)
async def analyze_keyword_gap(request: KeywordGapAnalysisRequest) -> KeywordGapAnalysisResponse:
    """Analyze keyword gap between target and competitor.

    Args:
        request: Gap analysis request

    Returns:
        Gap analysis result
    """
    try:
        logger.info("Analyzing keyword gap")

        target_kws = [{"keyword": kw} for kw in request.target_keywords]
        competitor_kws = [{"keyword": kw} for kw in request.competitor_keywords]

        gap_analysis = keyword_service.gap_analyzer.analyze_keyword_gap(
            target_kws, competitor_kws
        )

        return KeywordGapAnalysisResponse(
            target_keywords_count=gap_analysis.get("target_keywords_count", 0),
            competitor_keywords_count=gap_analysis.get("competitor_keywords_count", 0),
            gap_keywords_count=gap_analysis.get("gap_keywords_count", 0),
            gap_percentage=gap_analysis.get("gap_percentage", 0),
            opportunity_score=gap_analysis.get("opportunity_score", 0),
            total_gap_search_volume=gap_analysis.get("total_gap_search_volume", 0),
            average_gap_difficulty=gap_analysis.get("average_gap_difficulty", 0),
            gap_keywords=[
                KeywordMetrics(
                    keyword=kw.get("keyword", ""),
                    search_volume=kw.get("search_volume", 0),
                    keyword_difficulty=kw.get("keyword_difficulty", 0),
                    search_intent="informational",
                    trend="stable",
                    cpc=None,
                    competition_level="medium",
                )
                for kw in gap_analysis.get("gap_keywords", [])[:20]
            ],
        )
    except Exception as e:
        logger.error(f"Gap analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/metrics", response_model=KeywordMetricsResponse)
async def get_keyword_metrics(request: KeywordMetricsRequest) -> KeywordMetricsResponse:
    """Get comprehensive metrics for a keyword.

    Args:
        request: Keyword metrics request

    Returns:
        Keyword metrics
    """
    try:
        logger.info(f"Getting metrics for keyword: {request.keyword}")

        metrics = await keyword_service.get_keyword_metrics(request.keyword)

        return KeywordMetricsResponse(
            keyword=metrics.get("keyword", ""),
            search_volume=metrics.get("search_volume", 0),
            keyword_difficulty=metrics.get("keyword_difficulty", 0),
            cpc=metrics.get("cpc"),
            is_long_tail=metrics.get("is_long_tail", False),
            is_question_keyword=metrics.get("is_question_keyword", False),
            featured_snippet_potential=metrics.get("featured_snippet_potential", 0),
            api_sources=metrics.get("api_sources", []),
        )
    except Exception as e:
        logger.error(f"Metrics retrieval error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/long-tail/{keyword}")
async def get_long_tail_keywords(
    keyword: str = Query(..., description="Seed keyword"),
    limit: int = Query(20, ge=1, le=100, description="Maximum number of keywords"),
) -> dict:
    """Get long-tail keyword opportunities.

    Args:
        keyword: Seed keyword
        limit: Maximum number of keywords

    Returns:
        Long-tail keyword opportunities
    """
    try:
        logger.info(f"Getting long-tail keywords for: {keyword}")

        # Discover keywords
        discovered = await keyword_service.discovery_engine.discover_keywords(
            [keyword], max_keywords=limit * 2
        )

        # Identify long-tail
        long_tail = keyword_service.long_tail_identifier.get_long_tail_opportunities(
            discovered, limit=limit
        )

        return {
            "seed_keyword": keyword,
            "long_tail_keywords": long_tail,
            "count": len(long_tail),
        }
    except Exception as e:
        logger.error(f"Long-tail keywords error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/questions/{keyword}")
async def get_question_keywords(
    keyword: str = Query(..., description="Seed keyword"),
    limit: int = Query(20, ge=1, le=100, description="Maximum number of keywords"),
) -> dict:
    """Get question-based keyword opportunities.

    Args:
        keyword: Seed keyword
        limit: Maximum number of keywords

    Returns:
        Question-based keyword opportunities
    """
    try:
        logger.info(f"Getting question keywords for: {keyword}")

        # Discover keywords
        discovered = await keyword_service.discovery_engine.discover_keywords(
            [keyword], max_keywords=limit * 2
        )

        # Identify questions
        questions = keyword_service.question_identifier.get_featured_snippet_opportunities(
            discovered, limit=limit
        )

        return {
            "seed_keyword": keyword,
            "question_keywords": questions,
            "count": len(questions),
        }
    except Exception as e:
        logger.error(f"Question keywords error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check() -> dict:
    """Health check endpoint.

    Returns:
        Health status
    """
    return {"status": "healthy", "service": "keyword-research"}
