"""Main LLM Service - High-level interface for LLM operations."""
import logging
from typing import Optional, Dict, Any

from app.core.config import settings
from app.services.llm.unified_client import UnifiedLLMClient, FallbackStrategy
from app.services.llm.base_client import LLMRequest, LLMModel
from app.services.llm.prompt_engine import PromptEngine, PromptTemplate
from app.services.llm.cache_manager import LLMCacheManager

logger = logging.getLogger(__name__)


class LLMService:
    """High-level service for LLM operations."""

    _instance: Optional["LLMService"] = None
    _client: Optional[UnifiedLLMClient] = None

    def __new__(cls):
        """Singleton pattern."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        """Initialize LLM service."""
        if self._initialized:
            return

        # Initialize cache manager
        cache_manager = LLMCacheManager(ttl=settings.LLM_CACHE_TTL)

        # Initialize unified client
        self._client = UnifiedLLMClient(
            openai_api_key=settings.OPENAI_API_KEY,
            anthropic_api_key=settings.ANTHROPIC_API_KEY,
            default_model=settings.LLM_DEFAULT_MODEL,
            fallback_models=settings.LLM_FALLBACK_MODELS,
            cache_manager=cache_manager,
            cost_threshold=settings.LLM_COST_THRESHOLD,
            fallback_strategy=FallbackStrategy.SEQUENTIAL,
        )

        self._initialized = True
        logger.info("LLM Service initialized")

    async def generate_content(
        self,
        prompt: str,
        model: Optional[str] = None,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        use_cache: bool = True,
    ) -> str:
        """Generate content using LLM.
        
        Args:
            prompt: User prompt
            model: Model to use (uses default if not specified)
            system_prompt: System prompt for context
            temperature: Temperature for generation
            max_tokens: Maximum tokens to generate
            use_cache: Whether to use caching
            
        Returns:
            Generated content
        """
        request = LLMRequest(
            prompt=prompt,
            model=model or settings.LLM_DEFAULT_MODEL,
            system_prompt=system_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        response = await self._client.generate(request, use_cache=use_cache)
        return response.content

    async def generate_blog_post(
        self,
        topic: str,
        keyword: str,
        word_count: int = 2000,
        model: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Generate SEO-optimized blog post.
        
        Args:
            topic: Blog post topic
            keyword: Target keyword
            word_count: Target word count
            model: Model to use
            
        Returns:
            Dictionary with title, meta_description, and content
        """
        prompt = PromptEngine.generate_prompt(
            PromptTemplate.BLOG_POST_GENERATION,
            topic=topic,
            keyword=keyword,
            word_count=word_count,
        )

        system_prompt = PromptEngine.get_system_prompt("content_writer")

        content = await self.generate_content(
            prompt=prompt,
            model=model,
            system_prompt=system_prompt,
            temperature=0.7,
            max_tokens=word_count,
        )

        return {"content": content}

    async def optimize_content(
        self,
        content: str,
        keywords: list,
        ranking_position: int,
        model: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Optimize existing content for SEO.
        
        Args:
            content: Content to optimize
            keywords: Target keywords
            ranking_position: Current ranking position
            model: Model to use
            
        Returns:
            Dictionary with optimization recommendations
        """
        prompt = PromptEngine.generate_prompt(
            PromptTemplate.CONTENT_OPTIMIZATION,
            content=content,
            keywords=", ".join(keywords),
            ranking_position=ranking_position,
        )

        system_prompt = PromptEngine.get_system_prompt("seo_expert")

        recommendations = await self.generate_content(
            prompt=prompt,
            model=model,
            system_prompt=system_prompt,
            temperature=0.5,
            max_tokens=2000,
        )

        return {"recommendations": recommendations}

    async def generate_outreach_message(
        self,
        target_website: str,
        target_topic: str,
        our_website: str,
        our_content: str,
        anchor_text: str,
        model: Optional[str] = None,
    ) -> str:
        """Generate personalized outreach message for link building.
        
        Args:
            target_website: Target website URL
            target_topic: Topic of target website
            our_website: Our website URL
            our_content: Our content description
            anchor_text: Proposed anchor text
            model: Model to use
            
        Returns:
            Outreach message
        """
        prompt = PromptEngine.generate_prompt(
            PromptTemplate.OUTREACH_MESSAGE,
            target_website=target_website,
            target_topic=target_topic,
            our_website=our_website,
            our_content=our_content,
            anchor_text=anchor_text,
        )

        system_prompt = PromptEngine.get_system_prompt("link_builder")

        message = await self.generate_content(
            prompt=prompt,
            model=model,
            system_prompt=system_prompt,
            temperature=0.7,
            max_tokens=500,
        )

        return message

    async def generate_meta_description(
        self,
        title: str,
        summary: str,
        keywords: list,
        model: Optional[str] = None,
    ) -> list:
        """Generate SEO-optimized meta descriptions.
        
        Args:
            title: Page title
            summary: Content summary
            keywords: Target keywords
            model: Model to use
            
        Returns:
            List of meta description variations
        """
        prompt = PromptEngine.generate_prompt(
            PromptTemplate.META_DESCRIPTION,
            title=title,
            summary=summary,
            keywords=", ".join(keywords),
        )

        system_prompt = PromptEngine.get_system_prompt("content_writer")

        response = await self.generate_content(
            prompt=prompt,
            model=model,
            system_prompt=system_prompt,
            temperature=0.8,
            max_tokens=500,
        )

        return response.split("\n")

    async def analyze_keywords(
        self,
        keywords: list,
        rankings: Dict[str, int],
        industry: str,
        model: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Analyze keywords for SEO opportunity.
        
        Args:
            keywords: Keywords to analyze
            rankings: Current rankings for keywords
            industry: Target industry
            model: Model to use
            
        Returns:
            Keyword analysis results
        """
        prompt = PromptEngine.generate_prompt(
            PromptTemplate.KEYWORD_ANALYSIS,
            keywords=", ".join(keywords),
            rankings=str(rankings),
            industry=industry,
        )

        system_prompt = PromptEngine.get_system_prompt("seo_expert")

        analysis = await self.generate_content(
            prompt=prompt,
            model=model,
            system_prompt=system_prompt,
            temperature=0.5,
            max_tokens=2000,
        )

        return {"analysis": analysis}

    async def get_seo_recommendations(
        self,
        rankings: Dict[str, int],
        traffic_data: Dict[str, Any],
        technical_issues: list,
        content_gaps: list,
        model: Optional[str] = None,
    ) -> list:
        """Get SEO recommendations based on audit data.
        
        Args:
            rankings: Current rankings
            traffic_data: Traffic metrics
            technical_issues: List of technical issues
            content_gaps: List of content gaps
            model: Model to use
            
        Returns:
            List of recommendations
        """
        prompt = PromptEngine.generate_prompt(
            PromptTemplate.SEO_RECOMMENDATIONS,
            rankings=str(rankings),
            traffic_data=str(traffic_data),
            technical_issues=", ".join(technical_issues),
            content_gaps=", ".join(content_gaps),
        )

        system_prompt = PromptEngine.get_system_prompt("seo_expert")

        recommendations = await self.generate_content(
            prompt=prompt,
            model=model,
            system_prompt=system_prompt,
            temperature=0.5,
            max_tokens=3000,
        )

        return recommendations.split("\n")

    def count_tokens(self, text: str, model: Optional[str] = None) -> int:
        """Count tokens in text.
        
        Args:
            text: Text to count tokens for
            model: Model to use
            
        Returns:
            Number of tokens
        """
        return self._client.count_tokens(text, model)

    def calculate_cost(self, tokens: int, model: Optional[str] = None) -> float:
        """Calculate cost for tokens.
        
        Args:
            tokens: Number of tokens
            model: Model to use
            
        Returns:
            Cost in USD
        """
        return self._client.calculate_cost(tokens, model)

    def get_cost_summary(self) -> Dict[str, Any]:
        """Get cost tracking summary.
        
        Returns:
            Cost summary
        """
        return self._client.get_cost_summary()

    def reset_cost_tracking(self) -> None:
        """Reset cost tracking."""
        self._client.reset_cost_tracking()

    def get_available_models(self) -> list:
        """Get available models.
        
        Returns:
            List of available models
        """
        return self._client.get_available_models()


# Singleton instance
llm_service = LLMService()
