"""LLM API Endpoints."""
import logging
from fastapi import APIRouter, HTTPException, status

from app.services.llm_service import llm_service
from app.schemas.llm import (
    LLMGenerateRequest,
    LLMGenerateResponse,
    BlogPostGenerationRequest,
    BlogPostGenerationResponse,
    ContentOptimizationRequest,
    ContentOptimizationResponse,
    OutreachMessageGenerationRequest,
    OutreachMessageGenerationResponse,
    MetaDescriptionGenerationRequest,
    MetaDescriptionGenerationResponse,
    KeywordAnalysisRequest,
    KeywordAnalysisResponse,
    SEORecommendationsRequest,
    SEORecommendationsResponse,
    TokenCountRequest,
    TokenCountResponse,
    CostCalculationRequest,
    CostCalculationResponse,
    CostSummaryResponse,
    AvailableModelsResponse,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/llm", tags=["LLM"])


@router.post("/generate", response_model=LLMGenerateResponse)
async def generate_text(request: LLMGenerateRequest) -> LLMGenerateResponse:
    """Generate text using LLM.
    
    Args:
        request: Generation request
        
    Returns:
        Generated text response
    """
    try:
        content = await llm_service.generate_content(
            prompt=request.prompt,
            model=request.model,
            system_prompt=request.system_prompt,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
            use_cache=request.use_cache,
        )

        cost = llm_service.calculate_cost(
            llm_service.count_tokens(content, request.model),
            request.model
        )

        return LLMGenerateResponse(
            content=content,
            model=request.model or "gpt-4",
            tokens_used=llm_service.count_tokens(content, request.model),
            cost=cost,
            cached=False,
        )
    except Exception as e:
        logger.error(f"Text generation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Text generation failed: {str(e)}"
        )


@router.post("/blog-post", response_model=BlogPostGenerationResponse)
async def generate_blog_post(request: BlogPostGenerationRequest) -> BlogPostGenerationResponse:
    """Generate SEO-optimized blog post.
    
    Args:
        request: Blog post generation request
        
    Returns:
        Generated blog post response
    """
    try:
        result = await llm_service.generate_blog_post(
            topic=request.topic,
            keyword=request.keyword,
            word_count=request.word_count,
            model=request.model,
        )

        tokens = llm_service.count_tokens(result["content"], request.model)
        cost = llm_service.calculate_cost(tokens, request.model)

        return BlogPostGenerationResponse(
            title="Generated Blog Post",
            meta_description="Generated meta description",
            content=result["content"],
            internal_links=[],
            tokens_used=tokens,
            cost=cost,
        )
    except Exception as e:
        logger.error(f"Blog post generation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Blog post generation failed: {str(e)}"
        )


@router.post("/optimize-content", response_model=ContentOptimizationResponse)
async def optimize_content(request: ContentOptimizationRequest) -> ContentOptimizationResponse:
    """Optimize content for SEO.
    
    Args:
        request: Content optimization request
        
    Returns:
        Optimization recommendations response
    """
    try:
        result = await llm_service.optimize_content(
            content=request.content,
            keywords=request.keywords,
            ranking_position=request.ranking_position,
            model=request.model,
        )

        tokens = llm_service.count_tokens(result["recommendations"], request.model)
        cost = llm_service.calculate_cost(tokens, request.model)

        return ContentOptimizationResponse(
            recommendations=[{"recommendation": result["recommendations"]}],
            tokens_used=tokens,
            cost=cost,
        )
    except Exception as e:
        logger.error(f"Content optimization failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Content optimization failed: {str(e)}"
        )


@router.post("/outreach-message", response_model=OutreachMessageGenerationResponse)
async def generate_outreach_message(
    request: OutreachMessageGenerationRequest,
) -> OutreachMessageGenerationResponse:
    """Generate personalized outreach message.
    
    Args:
        request: Outreach message generation request
        
    Returns:
        Generated outreach message response
    """
    try:
        message = await llm_service.generate_outreach_message(
            target_website=request.target_website,
            target_topic=request.target_topic,
            our_website=request.our_website,
            our_content=request.our_content,
            anchor_text=request.anchor_text,
            model=request.model,
        )

        tokens = llm_service.count_tokens(message, request.model)
        cost = llm_service.calculate_cost(tokens, request.model)

        return OutreachMessageGenerationResponse(
            message=message,
            tokens_used=tokens,
            cost=cost,
        )
    except Exception as e:
        logger.error(f"Outreach message generation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Outreach message generation failed: {str(e)}"
        )


@router.post("/meta-descriptions", response_model=MetaDescriptionGenerationResponse)
async def generate_meta_descriptions(
    request: MetaDescriptionGenerationRequest,
) -> MetaDescriptionGenerationResponse:
    """Generate SEO-optimized meta descriptions.
    
    Args:
        request: Meta description generation request
        
    Returns:
        Generated meta descriptions response
    """
    try:
        descriptions = await llm_service.generate_meta_description(
            title=request.title,
            summary=request.summary,
            keywords=request.keywords,
            model=request.model,
        )

        tokens = llm_service.count_tokens("\n".join(descriptions), request.model)
        cost = llm_service.calculate_cost(tokens, request.model)

        return MetaDescriptionGenerationResponse(
            descriptions=descriptions,
            tokens_used=tokens,
            cost=cost,
        )
    except Exception as e:
        logger.error(f"Meta description generation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Meta description generation failed: {str(e)}"
        )


@router.post("/analyze-keywords", response_model=KeywordAnalysisResponse)
async def analyze_keywords(request: KeywordAnalysisRequest) -> KeywordAnalysisResponse:
    """Analyze keywords for SEO opportunity.
    
    Args:
        request: Keyword analysis request
        
    Returns:
        Keyword analysis response
    """
    try:
        result = await llm_service.analyze_keywords(
            keywords=request.keywords,
            rankings=request.rankings,
            industry=request.industry,
            model=request.model,
        )

        tokens = llm_service.count_tokens(result["analysis"], request.model)
        cost = llm_service.calculate_cost(tokens, request.model)

        return KeywordAnalysisResponse(
            analysis=result["analysis"],
            tokens_used=tokens,
            cost=cost,
        )
    except Exception as e:
        logger.error(f"Keyword analysis failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Keyword analysis failed: {str(e)}"
        )


@router.post("/seo-recommendations", response_model=SEORecommendationsResponse)
async def get_seo_recommendations(
    request: SEORecommendationsRequest,
) -> SEORecommendationsResponse:
    """Get SEO recommendations based on audit data.
    
    Args:
        request: SEO recommendations request
        
    Returns:
        SEO recommendations response
    """
    try:
        recommendations = await llm_service.get_seo_recommendations(
            rankings=request.rankings,
            traffic_data=request.traffic_data,
            technical_issues=request.technical_issues,
            content_gaps=request.content_gaps,
            model=request.model,
        )

        tokens = llm_service.count_tokens("\n".join(recommendations), request.model)
        cost = llm_service.calculate_cost(tokens, request.model)

        return SEORecommendationsResponse(
            recommendations=recommendations,
            tokens_used=tokens,
            cost=cost,
        )
    except Exception as e:
        logger.error(f"SEO recommendations failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"SEO recommendations failed: {str(e)}"
        )


@router.post("/count-tokens", response_model=TokenCountResponse)
async def count_tokens(request: TokenCountRequest) -> TokenCountResponse:
    """Count tokens in text.
    
    Args:
        request: Token count request
        
    Returns:
        Token count response
    """
    try:
        tokens = llm_service.count_tokens(request.text, request.model)
        return TokenCountResponse(
            tokens=tokens,
            model=request.model or "gpt-4",
        )
    except Exception as e:
        logger.error(f"Token counting failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Token counting failed: {str(e)}"
        )


@router.post("/calculate-cost", response_model=CostCalculationResponse)
async def calculate_cost(request: CostCalculationRequest) -> CostCalculationResponse:
    """Calculate cost for tokens.
    
    Args:
        request: Cost calculation request
        
    Returns:
        Cost calculation response
    """
    try:
        cost = llm_service.calculate_cost(request.tokens, request.model)
        return CostCalculationResponse(
            cost=cost,
            model=request.model or "gpt-4",
            tokens=request.tokens,
        )
    except Exception as e:
        logger.error(f"Cost calculation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Cost calculation failed: {str(e)}"
        )


@router.get("/cost-summary", response_model=CostSummaryResponse)
async def get_cost_summary() -> CostSummaryResponse:
    """Get cost tracking summary.
    
    Returns:
        Cost summary response
    """
    try:
        summary = llm_service.get_cost_summary()
        return CostSummaryResponse(**summary)
    except Exception as e:
        logger.error(f"Cost summary retrieval failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Cost summary retrieval failed: {str(e)}"
        )


@router.post("/reset-cost-tracking")
async def reset_cost_tracking():
    """Reset cost tracking.
    
    Returns:
        Success message
    """
    try:
        llm_service.reset_cost_tracking()
        return {"message": "Cost tracking reset successfully"}
    except Exception as e:
        logger.error(f"Cost tracking reset failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Cost tracking reset failed: {str(e)}"
        )


@router.get("/available-models", response_model=AvailableModelsResponse)
async def get_available_models() -> AvailableModelsResponse:
    """Get available LLM models.
    
    Returns:
        Available models response
    """
    try:
        models = llm_service.get_available_models()
        return AvailableModelsResponse(
            models=models,
            default_model="gpt-4",
        )
    except Exception as e:
        logger.error(f"Available models retrieval failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Available models retrieval failed: {str(e)}"
        )
