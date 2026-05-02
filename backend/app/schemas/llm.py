"""LLM API Schemas."""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class LLMGenerateRequest(BaseModel):
    """Request for LLM text generation."""
    prompt: str = Field(..., description="User prompt")
    model: Optional[str] = Field(None, description="Model to use")
    system_prompt: Optional[str] = Field(None, description="System prompt for context")
    temperature: float = Field(0.7, ge=0.0, le=2.0, description="Temperature for generation")
    max_tokens: int = Field(4096, ge=1, le=8192, description="Maximum tokens to generate")
    use_cache: bool = Field(True, description="Whether to use caching")


class LLMGenerateResponse(BaseModel):
    """Response from LLM text generation."""
    content: str = Field(..., description="Generated content")
    model: str = Field(..., description="Model used")
    tokens_used: int = Field(..., description="Tokens used")
    cost: float = Field(..., description="Cost in USD")
    cached: bool = Field(False, description="Whether response was cached")


class BlogPostGenerationRequest(BaseModel):
    """Request for blog post generation."""
    topic: str = Field(..., description="Blog post topic")
    keyword: str = Field(..., description="Target keyword")
    word_count: int = Field(2000, ge=500, le=5000, description="Target word count")
    model: Optional[str] = Field(None, description="Model to use")


class BlogPostGenerationResponse(BaseModel):
    """Response from blog post generation."""
    title: str = Field(..., description="Generated title")
    meta_description: str = Field(..., description="Generated meta description")
    content: str = Field(..., description="Generated blog post content")
    internal_links: List[Dict[str, str]] = Field(..., description="Internal linking suggestions")
    tokens_used: int = Field(..., description="Tokens used")
    cost: float = Field(..., description="Cost in USD")


class ContentOptimizationRequest(BaseModel):
    """Request for content optimization."""
    content: str = Field(..., description="Content to optimize")
    keywords: List[str] = Field(..., description="Target keywords")
    ranking_position: int = Field(..., ge=1, description="Current ranking position")
    model: Optional[str] = Field(None, description="Model to use")


class ContentOptimizationResponse(BaseModel):
    """Response from content optimization."""
    recommendations: List[Dict[str, Any]] = Field(..., description="Optimization recommendations")
    tokens_used: int = Field(..., description="Tokens used")
    cost: float = Field(..., description="Cost in USD")


class OutreachMessageGenerationRequest(BaseModel):
    """Request for outreach message generation."""
    target_website: str = Field(..., description="Target website URL")
    target_topic: str = Field(..., description="Topic of target website")
    our_website: str = Field(..., description="Our website URL")
    our_content: str = Field(..., description="Our content description")
    anchor_text: str = Field(..., description="Proposed anchor text")
    model: Optional[str] = Field(None, description="Model to use")


class OutreachMessageGenerationResponse(BaseModel):
    """Response from outreach message generation."""
    message: str = Field(..., description="Generated outreach message")
    tokens_used: int = Field(..., description="Tokens used")
    cost: float = Field(..., description="Cost in USD")


class MetaDescriptionGenerationRequest(BaseModel):
    """Request for meta description generation."""
    title: str = Field(..., description="Page title")
    summary: str = Field(..., description="Content summary")
    keywords: List[str] = Field(..., description="Target keywords")
    model: Optional[str] = Field(None, description="Model to use")


class MetaDescriptionGenerationResponse(BaseModel):
    """Response from meta description generation."""
    descriptions: List[str] = Field(..., description="Generated meta descriptions")
    tokens_used: int = Field(..., description="Tokens used")
    cost: float = Field(..., description="Cost in USD")


class KeywordAnalysisRequest(BaseModel):
    """Request for keyword analysis."""
    keywords: List[str] = Field(..., description="Keywords to analyze")
    rankings: Dict[str, int] = Field(..., description="Current rankings")
    industry: str = Field(..., description="Target industry")
    model: Optional[str] = Field(None, description="Model to use")


class KeywordAnalysisResponse(BaseModel):
    """Response from keyword analysis."""
    analysis: str = Field(..., description="Keyword analysis results")
    tokens_used: int = Field(..., description="Tokens used")
    cost: float = Field(..., description="Cost in USD")


class SEORecommendationsRequest(BaseModel):
    """Request for SEO recommendations."""
    rankings: Dict[str, int] = Field(..., description="Current rankings")
    traffic_data: Dict[str, Any] = Field(..., description="Traffic metrics")
    technical_issues: List[str] = Field(..., description="Technical issues")
    content_gaps: List[str] = Field(..., description="Content gaps")
    model: Optional[str] = Field(None, description="Model to use")


class SEORecommendationsResponse(BaseModel):
    """Response from SEO recommendations."""
    recommendations: List[str] = Field(..., description="SEO recommendations")
    tokens_used: int = Field(..., description="Tokens used")
    cost: float = Field(..., description="Cost in USD")


class TokenCountRequest(BaseModel):
    """Request for token counting."""
    text: str = Field(..., description="Text to count tokens for")
    model: Optional[str] = Field(None, description="Model to use")


class TokenCountResponse(BaseModel):
    """Response from token counting."""
    tokens: int = Field(..., description="Number of tokens")
    model: str = Field(..., description="Model used")


class CostCalculationRequest(BaseModel):
    """Request for cost calculation."""
    tokens: int = Field(..., ge=1, description="Number of tokens")
    model: Optional[str] = Field(None, description="Model to use")


class CostCalculationResponse(BaseModel):
    """Response from cost calculation."""
    cost: float = Field(..., description="Cost in USD")
    model: str = Field(..., description="Model used")
    tokens: int = Field(..., description="Number of tokens")


class CostSummaryResponse(BaseModel):
    """Response with cost summary."""
    total_tokens: int = Field(..., description="Total tokens used")
    total_cost: float = Field(..., description="Total cost in USD")
    usage_by_model: Dict[str, Dict[str, Any]] = Field(..., description="Usage by model")
    usage_count: int = Field(..., description="Number of requests")


class AvailableModelsResponse(BaseModel):
    """Response with available models."""
    models: List[str] = Field(..., description="Available models")
    default_model: str = Field(..., description="Default model")
