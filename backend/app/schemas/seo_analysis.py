"""Schemas for SEO Analysis Engine."""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class OnPageSEOIssue(str, Enum):
    """On-page SEO issue types."""
    MISSING_TITLE = "missing_title"
    MISSING_META_DESCRIPTION = "missing_meta_description"
    MISSING_H1 = "missing_h1"
    MULTIPLE_H1 = "multiple_h1"
    MISSING_ALT_TEXT = "missing_alt_text"
    POOR_KEYWORD_DENSITY = "poor_keyword_density"
    MISSING_INTERNAL_LINKS = "missing_internal_links"
    POOR_READABILITY = "poor_readability"
    MISSING_SCHEMA_MARKUP = "missing_schema_markup"
    SLOW_PAGE_SPEED = "slow_page_speed"


class TechnicalSEOIssue(str, Enum):
    """Technical SEO issue types."""
    MISSING_SITEMAP = "missing_sitemap"
    MISSING_ROBOTS_TXT = "missing_robots_txt"
    NOT_MOBILE_FRIENDLY = "not_mobile_friendly"
    SLOW_CORE_WEB_VITALS = "slow_core_web_vitals"
    BROKEN_LINKS = "broken_links"
    DUPLICATE_CONTENT = "duplicate_content"
    MISSING_CANONICAL = "missing_canonical"
    SSL_NOT_CONFIGURED = "ssl_not_configured"
    CRAWL_ERRORS = "crawl_errors"
    INDEXATION_ISSUES = "indexation_issues"


class OnPageSEORecommendation(BaseModel):
    """On-page SEO recommendation."""
    issue: OnPageSEOIssue
    severity: str = Field(..., description="low, medium, high, critical")
    current_value: Optional[str] = None
    recommended_value: str
    implementation_guidance: str
    estimated_impact: str = Field(..., description="Estimated impact on rankings")


class OnPageSEOAnalysisResult(BaseModel):
    """Result of on-page SEO analysis."""
    url: str
    title: Optional[str] = None
    meta_description: Optional[str] = None
    h1_tags: List[str] = []
    keyword_density: Dict[str, float] = {}
    internal_links_count: int = 0
    external_links_count: int = 0
    images_count: int = 0
    images_with_alt_text: int = 0
    readability_score: float = Field(..., ge=0, le=100)
    schema_markup_found: bool = False
    page_speed_score: float = Field(..., ge=0, le=100)
    issues: List[OnPageSEORecommendation] = []
    overall_score: float = Field(..., ge=0, le=100)
    recommendations: List[str] = []


class TechnicalSEORecommendation(BaseModel):
    """Technical SEO recommendation."""
    issue: TechnicalSEOIssue
    severity: str = Field(..., description="low, medium, high, critical")
    description: str
    fix_guidance: str
    estimated_impact: str


class TechnicalSEOAuditResult(BaseModel):
    """Result of technical SEO audit."""
    domain: str
    has_sitemap: bool
    has_robots_txt: bool
    is_mobile_friendly: bool
    core_web_vitals_score: float = Field(..., ge=0, le=100)
    broken_links_count: int = 0
    duplicate_content_pages: int = 0
    missing_canonical_count: int = 0
    ssl_configured: bool = False
    crawl_errors_count: int = 0
    indexation_coverage: float = Field(..., ge=0, le=100)
    issues: List[TechnicalSEORecommendation] = []
    overall_score: float = Field(..., ge=0, le=100)
    recommendations: List[str] = []


class KeywordMetrics(BaseModel):
    """Metrics for a keyword."""
    keyword: str
    search_volume: int
    keyword_difficulty: float = Field(..., ge=0, le=100)
    search_intent: str = Field(..., description="commercial, informational, navigational, transactional")
    trend: str = Field(..., description="rising, stable, declining")
    cpc: Optional[float] = None
    competition_level: str = Field(..., description="low, medium, high")


class KeywordAnalysisResult(BaseModel):
    """Result of keyword analysis."""
    target_keywords: List[str]
    analyzed_keywords: List[KeywordMetrics] = []
    long_tail_keywords: List[KeywordMetrics] = []
    question_keywords: List[KeywordMetrics] = []
    semantic_variations: List[str] = []
    keyword_gaps: List[KeywordMetrics] = []
    opportunity_score: float = Field(..., ge=0, le=100)
    recommendations: List[str] = []


class ContentAnalysisResult(BaseModel):
    """Result of content analysis."""
    url: str
    title: str
    word_count: int
    keyword_optimization_score: float = Field(..., ge=0, le=100)
    semantic_relevance_score: float = Field(..., ge=0, le=100)
    readability_score: float = Field(..., ge=0, le=100)
    originality_score: float = Field(..., ge=0, le=100)
    engagement_potential: float = Field(..., ge=0, le=100)
    target_keywords_found: List[str] = []
    missing_keywords: List[str] = []
    content_gaps: List[str] = []
    recommendations: List[str] = []
    overall_score: float = Field(..., ge=0, le=100)


class BacklinkMetrics(BaseModel):
    """Metrics for a backlink."""
    source_url: str
    target_url: str
    anchor_text: str
    domain_authority: float = Field(..., ge=0, le=100)
    page_authority: float = Field(..., ge=0, le=100)
    link_type: str = Field(..., description="dofollow, nofollow")
    relevance_score: float = Field(..., ge=0, le=100)
    quality_score: float = Field(..., ge=0, le=100)


class BacklinkAnalysisResult(BaseModel):
    """Result of backlink analysis."""
    domain: str
    total_backlinks: int
    referring_domains: int
    dofollow_links: int
    nofollow_links: int
    backlinks: List[BacklinkMetrics] = []
    top_backlinks: List[BacklinkMetrics] = []
    backlink_opportunities: List[Dict[str, Any]] = []
    lost_backlinks: List[BacklinkMetrics] = []
    link_velocity: str = Field(..., description="positive, neutral, negative")
    overall_score: float = Field(..., ge=0, le=100)
    recommendations: List[str] = []


class CompetitorKeywordRanking(BaseModel):
    """Keyword ranking for a competitor."""
    keyword: str
    ranking_position: int
    search_volume: int
    traffic_estimate: int


class CompetitorAnalysisResult(BaseModel):
    """Result of competitor analysis."""
    competitor_domain: str
    target_domain: str
    competitor_keywords: List[CompetitorKeywordRanking] = []
    target_keywords: List[CompetitorKeywordRanking] = []
    content_gap_keywords: List[str] = []
    backlink_gap: int = 0
    estimated_traffic_gap: int = 0
    content_strategy_summary: str
    link_building_strategy_summary: str
    competitive_advantage_areas: List[str] = []
    competitive_disadvantage_areas: List[str] = []
    recommendations: List[str] = []
    overall_competitiveness_score: float = Field(..., ge=0, le=100)


class SEOScoringResult(BaseModel):
    """Overall SEO scoring result."""
    domain: str
    on_page_score: float = Field(..., ge=0, le=100)
    technical_score: float = Field(..., ge=0, le=100)
    keyword_score: float = Field(..., ge=0, le=100)
    content_score: float = Field(..., ge=0, le=100)
    backlink_score: float = Field(..., ge=0, le=100)
    competitor_score: float = Field(..., ge=0, le=100)
    overall_seo_score: float = Field(..., ge=0, le=100)
    score_breakdown: Dict[str, float] = {}
    top_priorities: List[str] = []
    quick_wins: List[str] = []
    long_term_strategies: List[str] = []


class SEOAnalysisRequest(BaseModel):
    """Request for SEO analysis."""
    domain: str
    target_keywords: List[str] = []
    analyze_on_page: bool = True
    analyze_technical: bool = True
    analyze_keywords: bool = True
    analyze_content: bool = True
    analyze_backlinks: bool = True
    analyze_competitors: bool = False
    competitor_domains: List[str] = []


class SEOAnalysisResponse(BaseModel):
    """Response from SEO analysis."""
    domain: str
    analysis_id: str
    timestamp: str
    on_page_analysis: Optional[OnPageSEOAnalysisResult] = None
    technical_audit: Optional[TechnicalSEOAuditResult] = None
    keyword_analysis: Optional[KeywordAnalysisResult] = None
    content_analysis: Optional[ContentAnalysisResult] = None
    backlink_analysis: Optional[BacklinkAnalysisResult] = None
    competitor_analysis: Optional[List[CompetitorAnalysisResult]] = None
    overall_scoring: SEOScoringResult
    cache_hit: bool = False


# Keyword Research Module Schemas

class KeywordCluster(BaseModel):
    """A cluster of related keywords."""
    cluster_id: str
    cluster_name: str
    keywords: List[str]
    primary_keyword: str
    search_intent: str
    average_difficulty: float = Field(..., ge=0, le=100)
    average_search_volume: int
    cluster_size: int


class LongTailKeyword(BaseModel):
    """Long-tail keyword with metrics."""
    keyword: str
    word_count: int
    search_volume: int
    keyword_difficulty: float = Field(..., ge=0, le=100)
    search_intent: str
    traffic_potential: int
    conversion_potential: float = Field(..., ge=0, le=100)


class QuestionKeyword(BaseModel):
    """Question-based keyword for featured snippets."""
    question: str
    keyword_form: str
    search_volume: int
    keyword_difficulty: float = Field(..., ge=0, le=100)
    featured_snippet_opportunity: bool
    answer_length_estimate: int
    search_intent: str


class KeywordTrend(BaseModel):
    """Keyword trend data."""
    keyword: str
    date: str
    search_volume: int
    trend_direction: str = Field(..., description="rising, stable, declining")
    trend_percentage: float = Field(..., description="Percentage change from previous period")


class KeywordGapAnalysis(BaseModel):
    """Keyword gap analysis result."""
    target_domain: str
    competitor_domain: str
    competitor_keywords: List[KeywordMetrics]
    target_keywords: List[KeywordMetrics]
    gap_keywords: List[KeywordMetrics]
    gap_count: int
    opportunity_score: float = Field(..., ge=0, le=100)
    recommendations: List[str]


class KeywordResearchResult(BaseModel):
    """Comprehensive keyword research result."""
    domain: str
    seed_keywords: List[str]
    discovered_keywords: List[KeywordMetrics]
    long_tail_keywords: List[LongTailKeyword]
    question_keywords: List[QuestionKeyword]
    keyword_clusters: List[KeywordCluster]
    keyword_trends: List[KeywordTrend]
    gap_analysis: Optional[KeywordGapAnalysis] = None
    total_keywords_discovered: int
    total_opportunity_score: float = Field(..., ge=0, le=100)
    recommendations: List[str]


class KeywordResearchRequest(BaseModel):
    """Request for keyword research."""
    seed_keywords: List[str]
    target_domain: Optional[str] = None
    competitor_domains: Optional[List[str]] = None
    include_long_tail: bool = True
    include_questions: bool = True
    include_clustering: bool = True
    include_trends: bool = True
    include_gap_analysis: bool = False
    max_keywords: int = 100


class KeywordDifficultyRequest(BaseModel):
    """Request for keyword difficulty calculation."""
    keywords: List[str]


class KeywordDifficultyResponse(BaseModel):
    """Response with keyword difficulty scores."""
    keywords: Dict[str, float]
    average_difficulty: float = Field(..., ge=0, le=100)


class KeywordClusteringRequest(BaseModel):
    """Request for keyword clustering."""
    keywords: List[str]
    clustering_method: str = Field(default="semantic", description="semantic, volume-based, intent-based")


class KeywordClusteringResponse(BaseModel):
    """Response with keyword clusters."""
    clusters: List[KeywordCluster]
    cluster_count: int


class TrendAnalysisRequest(BaseModel):
    """Request for keyword trend analysis."""
    keywords: List[str]
    time_period: str = Field(default="12m", description="1m, 3m, 6m, 12m")


class TrendAnalysisResponse(BaseModel):
    """Response with trend analysis."""
    keywords: List[str]
    trends: Dict[str, List[KeywordTrend]]
    analysis_period: str
