"""Router for SEO Analysis Engine endpoints."""
import logging
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query
from app.schemas.seo_analysis import (
    SEOAnalysisRequest,
    SEOAnalysisResponse,
    OnPageSEOAnalysisResult,
    TechnicalSEOAuditResult,
    KeywordAnalysisResult,
    ContentAnalysisResult,
    BacklinkAnalysisResult,
    CompetitorAnalysisResult,
)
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
from uuid import uuid4
from datetime import datetime

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/seo-analysis", tags=["SEO Analysis"])

# Initialize analyzers and cache
on_page_analyzer = OnPageAnalyzer()
technical_analyzer = TechnicalAnalyzer()
keyword_analyzer = KeywordAnalyzer()
content_analyzer = ContentAnalyzer()
backlink_analyzer = BacklinkAnalyzer()
competitor_analyzer = CompetitorAnalyzer()
scoring_system = ScoringSystem()
cache_manager = AnalysisCacheManager()


@router.post("/analyze", response_model=SEOAnalysisResponse)
async def analyze_seo(request: SEOAnalysisRequest) -> SEOAnalysisResponse:
    """Perform comprehensive SEO analysis.

    Args:
        request: SEO analysis request

    Returns:
        Comprehensive SEO analysis response
    """
    try:
        analysis_id = str(uuid4())
        timestamp = datetime.utcnow().isoformat()

        # Check cache
        cache_key = {
            "domain": request.domain,
            "keywords": request.target_keywords,
            "competitors": request.competitor_domains,
        }
        cached_result = cache_manager.get("comprehensive", request.domain, cache_key)
        if cached_result:
            cached_result["cache_hit"] = True
            return SEOAnalysisResponse(**cached_result)

        # Perform analyses
        on_page_result = None
        technical_result = None
        keyword_result = None
        content_result = None
        backlink_result = None
        competitor_results = None

        if request.analyze_on_page:
            on_page_result = await on_page_analyzer.analyze(
                request.domain,
                target_keywords=request.target_keywords,
            )

        if request.analyze_technical:
            technical_result = await technical_analyzer.analyze(request.domain)

        if request.analyze_keywords:
            keyword_result = await keyword_analyzer.analyze(request.target_keywords)

        if request.analyze_content:
            content_result = await content_analyzer.analyze(
                request.domain,
                target_keywords=request.target_keywords,
            )

        if request.analyze_backlinks:
            backlink_result = await backlink_analyzer.analyze(request.domain)

        if request.analyze_competitors and request.competitor_domains:
            competitor_results = []
            for competitor_domain in request.competitor_domains:
                comp_result = await competitor_analyzer.analyze(
                    request.domain,
                    competitor_domain,
                    target_keywords=request.target_keywords,
                )
                competitor_results.append(comp_result)

        # Calculate overall scoring
        overall_scoring = scoring_system.calculate_overall_score(
            request.domain,
            on_page_result=on_page_result,
            technical_result=technical_result,
            keyword_result=keyword_result,
            content_result=content_result,
            backlink_result=backlink_result,
            competitor_results=competitor_results,
        )

        # Create response
        response = SEOAnalysisResponse(
            domain=request.domain,
            analysis_id=analysis_id,
            timestamp=timestamp,
            on_page_analysis=on_page_result,
            technical_audit=technical_result,
            keyword_analysis=keyword_result,
            content_analysis=content_result,
            backlink_analysis=backlink_result,
            competitor_analysis=competitor_results,
            overall_scoring=overall_scoring,
            cache_hit=False,
        )

        # Cache result
        cache_manager.set("comprehensive", request.domain, cache_key, response.dict())

        return response

    except Exception as e:
        logger.error(f"Error performing SEO analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.post("/on-page", response_model=OnPageSEOAnalysisResult)
async def analyze_on_page(
    url: str = Query(..., description="URL to analyze"),
    keywords: Optional[List[str]] = Query(None, description="Target keywords"),
) -> OnPageSEOAnalysisResult:
    """Perform on-page SEO analysis.

    Args:
        url: URL to analyze
        keywords: Target keywords

    Returns:
        On-page SEO analysis result
    """
    try:
        result = await on_page_analyzer.analyze(url, target_keywords=keywords or [])
        return result
    except Exception as e:
        logger.error(f"Error performing on-page analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.post("/technical", response_model=TechnicalSEOAuditResult)
async def audit_technical(
    domain: str = Query(..., description="Domain to audit"),
) -> TechnicalSEOAuditResult:
    """Perform technical SEO audit.

    Args:
        domain: Domain to audit

    Returns:
        Technical SEO audit result
    """
    try:
        result = await technical_analyzer.analyze(domain)
        return result
    except Exception as e:
        logger.error(f"Error performing technical audit: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Audit failed: {str(e)}")


@router.post("/keywords", response_model=KeywordAnalysisResult)
async def analyze_keywords(
    keywords: List[str] = Query(..., description="Keywords to analyze"),
) -> KeywordAnalysisResult:
    """Perform keyword analysis.

    Args:
        keywords: Keywords to analyze

    Returns:
        Keyword analysis result
    """
    try:
        result = await keyword_analyzer.analyze(keywords)
        return result
    except Exception as e:
        logger.error(f"Error performing keyword analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.post("/content", response_model=ContentAnalysisResult)
async def analyze_content(
    url: str = Query(..., description="URL to analyze"),
    keywords: Optional[List[str]] = Query(None, description="Target keywords"),
) -> ContentAnalysisResult:
    """Perform content analysis.

    Args:
        url: URL to analyze
        keywords: Target keywords

    Returns:
        Content analysis result
    """
    try:
        result = await content_analyzer.analyze(url, target_keywords=keywords or [])
        return result
    except Exception as e:
        logger.error(f"Error performing content analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.post("/backlinks", response_model=BacklinkAnalysisResult)
async def analyze_backlinks(
    domain: str = Query(..., description="Domain to analyze"),
) -> BacklinkAnalysisResult:
    """Perform backlink analysis.

    Args:
        domain: Domain to analyze

    Returns:
        Backlink analysis result
    """
    try:
        result = await backlink_analyzer.analyze(domain)
        return result
    except Exception as e:
        logger.error(f"Error performing backlink analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.post("/competitor", response_model=List[CompetitorAnalysisResult])
async def analyze_competitors(
    target_domain: str = Query(..., description="Target domain"),
    competitor_domains: List[str] = Query(..., description="Competitor domains"),
    keywords: Optional[List[str]] = Query(None, description="Target keywords"),
) -> List[CompetitorAnalysisResult]:
    """Perform competitor analysis.

    Args:
        target_domain: Target domain
        competitor_domains: Competitor domains to analyze
        keywords: Target keywords

    Returns:
        List of competitor analysis results
    """
    try:
        results = []
        for competitor_domain in competitor_domains:
            result = await competitor_analyzer.analyze(
                target_domain,
                competitor_domain,
                target_keywords=keywords or [],
            )
            results.append(result)
        return results
    except Exception as e:
        logger.error(f"Error performing competitor analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.get("/cache/stats")
async def get_cache_stats() -> dict:
    """Get cache statistics.

    Returns:
        Cache statistics
    """
    try:
        stats = cache_manager.get_cache_stats()
        return stats
    except Exception as e:
        logger.error(f"Error getting cache stats: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get stats: {str(e)}")


@router.post("/cache/clear")
async def clear_cache(domain: Optional[str] = Query(None, description="Domain to clear cache for")) -> dict:
    """Clear analysis cache.

    Args:
        domain: Optional domain to clear cache for

    Returns:
        Status message
    """
    try:
        if domain:
            cache_manager.invalidate_all(domain)
            return {"status": "success", "message": f"Cache cleared for {domain}"}
        else:
            cache_manager.clear_all()
            return {"status": "success", "message": "All cache cleared"}
    except Exception as e:
        logger.error(f"Error clearing cache: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to clear cache: {str(e)}")


@router.on_event("shutdown")
async def shutdown_analyzers():
    """Close analyzer connections on shutdown."""
    await on_page_analyzer.close()
    await technical_analyzer.close()
    await keyword_analyzer.close()
    await content_analyzer.close()
    await backlink_analyzer.close()
    await competitor_analyzer.close()
    cache_manager.close()
