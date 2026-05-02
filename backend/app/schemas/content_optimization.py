"""Schemas for Content Optimization Engine."""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class ContentType(str, Enum):
    """Content type enumeration."""
    BLOG_POST = "blog_post"
    LANDING_PAGE = "landing_page"
    GUIDE = "guide"
    CASE_STUDY = "case_study"
    WHITEPAPER = "whitepaper"
    INFOGRAPHIC = "infographic"
    VIDEO_SCRIPT = "video_script"
    SOCIAL_POST = "social_post"


class ContentStatus(str, Enum):
    """Content status enumeration."""
    DRAFT = "draft"
    OPTIMIZED = "optimized"
    PENDING_REVIEW = "pending_review"
    APPROVED = "approved"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class BrandVoiceProfile(BaseModel):
    """Brand voice profile."""
    tone: str = Field(..., description="Tone of voice (e.g., professional, casual, friendly)")
    style: str = Field(..., description="Writing style (e.g., formal, conversational)")
    vocabulary_level: str = Field(..., description="Vocabulary level (e.g., simple, technical)")
    key_phrases: List[str] = Field(default_factory=list, description="Key phrases used by brand")
    avoid_phrases: List[str] = Field(default_factory=list, description="Phrases to avoid")
    brand_values: List[str] = Field(default_factory=list, description="Brand values to emphasize")
    target_audience: str = Field(..., description="Target audience description")
    unique_selling_points: List[str] = Field(default_factory=list, description="USPs to highlight")


class ContentGenerationRequest(BaseModel):
    """Request for content generation."""
    topic: str = Field(..., description="Content topic")
    keywords: List[str] = Field(..., description="Target keywords")
    content_type: ContentType = Field(default=ContentType.BLOG_POST, description="Type of content")
    target_audience: str = Field(..., description="Target audience")
    tone: str = Field(default="professional", description="Desired tone")
    length: int = Field(default=2000, ge=500, le=10000, description="Target word count")
    include_cta: bool = Field(default=True, description="Include call-to-action")
    include_internal_links: bool = Field(default=True, description="Include internal link suggestions")
    include_schema_markup: bool = Field(default=True, description="Include schema markup suggestions")
    brand_voice_profile: Optional[BrandVoiceProfile] = None


class ContentOptimizationRecommendation(BaseModel):
    """Content optimization recommendation."""
    recommendation_type: str = Field(..., description="Type of recommendation")
    current_value: Optional[str] = None
    recommended_value: str
    impact: str = Field(..., description="Expected impact on SEO")
    priority: str = Field(..., description="Priority level (low, medium, high, critical)")
    implementation_guidance: str


class ContentQualityScore(BaseModel):
    """Content quality score breakdown."""
    keyword_optimization: float = Field(..., ge=0, le=100, description="Keyword optimization score")
    readability: float = Field(..., ge=0, le=100, description="Readability score")
    originality: float = Field(..., ge=0, le=100, description="Originality score")
    engagement_potential: float = Field(..., ge=0, le=100, description="Engagement potential score")
    seo_friendliness: float = Field(..., ge=0, le=100, description="SEO friendliness score")
    brand_voice_alignment: float = Field(..., ge=0, le=100, description="Brand voice alignment score")
    overall_score: float = Field(..., ge=0, le=100, description="Overall quality score")


class ContentGenerationResponse(BaseModel):
    """Response from content generation."""
    content_id: str
    title: str
    content: str
    content_type: ContentType
    word_count: int
    keywords_used: List[str]
    quality_score: ContentQualityScore
    recommendations: List[ContentOptimizationRecommendation]
    internal_link_suggestions: List[Dict[str, str]]
    schema_markup_suggestions: List[Dict[str, Any]]
    cta_suggestions: List[str]
    estimated_reading_time: int


class ContentOptimizationRequest(BaseModel):
    """Request for content optimization."""
    content_id: str
    content: str
    title: str
    target_keywords: List[str]
    current_url: Optional[str] = None
    brand_voice_profile: Optional[BrandVoiceProfile] = None


class ContentOptimizationResponse(BaseModel):
    """Response from content optimization."""
    content_id: str
    optimized_content: str
    optimized_title: str
    quality_score: ContentQualityScore
    recommendations: List[ContentOptimizationRecommendation]
    changes_made: List[str]
    estimated_ranking_improvement: float = Field(..., ge=0, le=100, description="Estimated ranking improvement %")


class ContentVariation(BaseModel):
    """Content variation for A/B testing."""
    variation_id: str
    variation_type: str = Field(..., description="Type of variation (title, intro, cta, etc.)")
    original_content: str
    variation_content: str
    expected_impact: str = Field(..., description="Expected impact on engagement/conversions")


class ContentVariationGenerationRequest(BaseModel):
    """Request for content variation generation."""
    content_id: str
    content: str
    title: str
    variation_count: int = Field(default=3, ge=1, le=10, description="Number of variations to generate")
    variation_types: List[str] = Field(
        default_factory=lambda: ["title", "intro", "cta"],
        description="Types of variations to generate"
    )
    brand_voice_profile: Optional[BrandVoiceProfile] = None


class ContentVariationGenerationResponse(BaseModel):
    """Response from content variation generation."""
    content_id: str
    variations: List[ContentVariation]
    variation_count: int


class PublishingWorkflowStep(BaseModel):
    """Step in publishing workflow."""
    step_id: str
    step_name: str
    status: str = Field(..., description="Status (pending, in_progress, completed, failed)")
    assigned_to: Optional[str] = None
    due_date: Optional[str] = None
    notes: Optional[str] = None


class ContentPublishingRequest(BaseModel):
    """Request for content publishing."""
    content_id: str
    title: str
    content: str
    target_url: str
    publish_date: Optional[str] = None
    require_approval: bool = Field(default=True, description="Require approval before publishing")
    cms_platform: str = Field(default="wordpress", description="CMS platform (wordpress, medium, substack, etc.)")
    cms_credentials: Optional[Dict[str, str]] = None
    tags: List[str] = Field(default_factory=list)
    categories: List[str] = Field(default_factory=list)
    featured_image_url: Optional[str] = None


class ContentPublishingResponse(BaseModel):
    """Response from content publishing."""
    content_id: str
    published_url: str
    publish_status: str
    published_at: str
    workflow_steps: List[PublishingWorkflowStep]


class ContentPerformanceMetric(BaseModel):
    """Content performance metric."""
    metric_name: str
    metric_value: float
    metric_unit: str
    recorded_at: str
    comparison_value: Optional[float] = None
    trend: str = Field(..., description="Trend (up, down, stable)")


class ContentPerformanceTrackingResponse(BaseModel):
    """Response from content performance tracking."""
    content_id: str
    published_url: str
    metrics: List[ContentPerformanceMetric]
    organic_traffic: int
    keyword_rankings: Dict[str, int]
    engagement_rate: float
    conversion_rate: float
    estimated_revenue: float
    performance_score: float = Field(..., ge=0, le=100)


class ABTestingVariant(BaseModel):
    """A/B testing variant."""
    variant_id: str
    variant_name: str
    content: str
    traffic_percentage: float = Field(..., ge=0, le=100)
    conversions: int = Field(default=0)
    conversion_rate: float = Field(default=0, ge=0, le=100)
    revenue: float = Field(default=0)


class ABTestingRequest(BaseModel):
    """Request for A/B testing."""
    content_id: str
    test_name: str
    variant_a: str
    variant_b: str
    test_duration_days: int = Field(default=14, ge=1, le=90)
    success_metric: str = Field(default="conversion_rate", description="Metric to optimize for")
    traffic_split: float = Field(default=50, ge=10, le=90, description="Traffic % for variant A")


class ABTestingResponse(BaseModel):
    """Response from A/B testing."""
    test_id: str
    content_id: str
    test_name: str
    status: str = Field(..., description="Status (running, completed, paused)")
    variants: List[ABTestingVariant]
    winner: Optional[str] = None
    confidence_level: float = Field(default=0, ge=0, le=100, description="Statistical confidence %")
    recommendation: Optional[str] = None


class BrandVoiceLearningRequest(BaseModel):
    """Request for brand voice learning."""
    sample_content: List[str] = Field(..., description="Sample content to learn from")
    brand_name: str = Field(..., description="Brand name")
    industry: str = Field(..., description="Industry")
    target_audience: str = Field(..., description="Target audience")


class BrandVoiceLearningResponse(BaseModel):
    """Response from brand voice learning."""
    brand_voice_profile: BrandVoiceProfile
    confidence_score: float = Field(..., ge=0, le=100, description="Confidence in learned profile")
    key_characteristics: List[str]
    recommendations: List[str]


class ContentQualityScoringRequest(BaseModel):
    """Request for content quality scoring."""
    content: str
    title: str
    target_keywords: List[str]
    content_type: ContentType = ContentType.BLOG_POST


class ContentQualityScoringResponse(BaseModel):
    """Response from content quality scoring."""
    quality_score: ContentQualityScore
    strengths: List[str]
    weaknesses: List[str]
    recommendations: List[ContentOptimizationRecommendation]
