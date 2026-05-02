"""Content optimization service."""
import logging
from typing import List, Dict, Any, Optional
from app.services.llm.unified_client import UnifiedLLMClient
from app.services.llm.base_client import LLMRequest
import re

logger = logging.getLogger(__name__)


class ContentOptimizationService:
    """Service for optimizing content for SEO."""

    def __init__(self, llm_client: Optional[UnifiedLLMClient] = None):
        """Initialize content optimization service.

        Args:
            llm_client: Unified LLM client for optimization
        """
        self.llm_client = llm_client

    async def optimize_content(
        self,
        content: str,
        title: str,
        target_keywords: List[str],
        current_url: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Optimize content for SEO.

        Args:
            content: Content to optimize
            title: Content title
            target_keywords: Target keywords
            current_url: Current URL (optional)

        Returns:
            Optimization recommendations and optimized content
        """
        logger.info(f"Optimizing content with {len(target_keywords)} target keywords")

        # Analyze current content
        analysis = self._analyze_content(content, title, target_keywords)

        # Generate optimization recommendations
        recommendations = await self._generate_recommendations(
            content=content,
            title=title,
            target_keywords=target_keywords,
            analysis=analysis,
        )

        # Apply optimizations
        optimized_content = await self._apply_optimizations(
            content=content,
            recommendations=recommendations,
        )

        # Optimize title
        optimized_title = await self._optimize_title(
            title=title,
            keywords=target_keywords,
        )

        return {
            "optimized_content": optimized_content,
            "optimized_title": optimized_title,
            "recommendations": recommendations,
            "changes_made": self._identify_changes(content, optimized_content),
            "estimated_ranking_improvement": self._estimate_ranking_improvement(
                analysis, recommendations
            ),
        }

    def _analyze_content(
        self,
        content: str,
        title: str,
        target_keywords: List[str],
    ) -> Dict[str, Any]:
        """Analyze content for optimization opportunities.

        Args:
            content: Content to analyze
            title: Content title
            target_keywords: Target keywords

        Returns:
            Analysis results
        """
        analysis = {
            "word_count": len(content.split()),
            "keyword_density": {},
            "keywords_in_title": [],
            "keywords_in_first_100_words": [],
            "keywords_in_headings": [],
            "has_meta_description": False,
            "has_internal_links": False,
            "has_external_links": False,
            "has_images": False,
            "has_schema_markup": False,
            "readability_score": self._calculate_readability_score(content),
        }

        content_lower = content.lower()
        title_lower = title.lower()
        first_100_words = " ".join(content.split()[:100]).lower()

        # Analyze keyword presence
        for keyword in target_keywords:
            keyword_lower = keyword.lower()
            count = content_lower.count(keyword_lower)
            if count > 0:
                density = (count / len(content.split())) * 100
                analysis["keyword_density"][keyword] = density

                if keyword_lower in title_lower:
                    analysis["keywords_in_title"].append(keyword)

                if keyword_lower in first_100_words:
                    analysis["keywords_in_first_100_words"].append(keyword)

        # Check for headings
        headings = re.findall(r"^#+\s+(.+)$", content, re.MULTILINE)
        for heading in headings:
            for keyword in target_keywords:
                if keyword.lower() in heading.lower():
                    analysis["keywords_in_headings"].append(keyword)

        # Check for links
        analysis["has_internal_links"] = bool(re.search(r"\[.+\]\(/.+\)", content))
        analysis["has_external_links"] = bool(re.search(r"\[.+\]\(https?://.+\)", content))

        # Check for images
        analysis["has_images"] = bool(re.search(r"!\[.+\]\(.+\)", content))

        # Check for schema markup
        analysis["has_schema_markup"] = "<script" in content and "schema" in content.lower()

        return analysis

    async def _generate_recommendations(
        self,
        content: str,
        title: str,
        target_keywords: List[str],
        analysis: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        """Generate optimization recommendations.

        Args:
            content: Content to optimize
            title: Content title
            target_keywords: Target keywords
            analysis: Content analysis

        Returns:
            List of recommendations
        """
        recommendations = []

        # Keyword optimization recommendations
        for keyword in target_keywords:
            if keyword not in analysis["keyword_density"]:
                recommendations.append({
                    "recommendation_type": "keyword_missing",
                    "current_value": None,
                    "recommended_value": f"Add keyword '{keyword}' naturally throughout content",
                    "impact": "high",
                    "priority": "high",
                    "implementation_guidance": f"Incorporate '{keyword}' in headings, first 100 words, and body text",
                })
            elif analysis["keyword_density"][keyword] < 0.5:
                recommendations.append({
                    "recommendation_type": "keyword_density_low",
                    "current_value": f"{analysis['keyword_density'][keyword]:.2f}%",
                    "recommended_value": "0.5-2% keyword density",
                    "impact": "medium",
                    "priority": "medium",
                    "implementation_guidance": f"Increase mentions of '{keyword}' naturally",
                })

        # Title optimization
        if not analysis["keywords_in_title"]:
            recommendations.append({
                "recommendation_type": "title_keyword_missing",
                "current_value": title,
                "recommended_value": f"Include primary keyword in title",
                "impact": "high",
                "priority": "high",
                "implementation_guidance": "Add primary keyword to title for better CTR and rankings",
            })

        # First 100 words optimization
        if not analysis["keywords_in_first_100_words"]:
            recommendations.append({
                "recommendation_type": "first_100_words_keyword_missing",
                "current_value": None,
                "recommended_value": "Include primary keyword in first 100 words",
                "impact": "high",
                "priority": "high",
                "implementation_guidance": "Add primary keyword early in content for SEO signals",
            })

        # Heading optimization
        if not analysis["keywords_in_headings"]:
            recommendations.append({
                "recommendation_type": "heading_keyword_missing",
                "current_value": None,
                "recommended_value": "Include keywords in H2/H3 headings",
                "impact": "medium",
                "priority": "medium",
                "implementation_guidance": "Add keywords to subheadings for better structure",
            })

        # Internal links
        if not analysis["has_internal_links"]:
            recommendations.append({
                "recommendation_type": "internal_links_missing",
                "current_value": None,
                "recommended_value": "Add 3-5 internal links",
                "impact": "medium",
                "priority": "medium",
                "implementation_guidance": "Link to relevant internal pages with descriptive anchor text",
            })

        # External links
        if not analysis["has_external_links"]:
            recommendations.append({
                "recommendation_type": "external_links_missing",
                "current_value": None,
                "recommended_value": "Add 2-3 external links to authoritative sources",
                "impact": "low",
                "priority": "low",
                "implementation_guidance": "Link to reputable external sources to add credibility",
            })

        # Images
        if not analysis["has_images"]:
            recommendations.append({
                "recommendation_type": "images_missing",
                "current_value": None,
                "recommended_value": "Add 2-3 relevant images",
                "impact": "medium",
                "priority": "medium",
                "implementation_guidance": "Add images with descriptive alt text and file names",
            })

        # Schema markup
        if not analysis["has_schema_markup"]:
            recommendations.append({
                "recommendation_type": "schema_markup_missing",
                "current_value": None,
                "recommended_value": "Add Article or NewsArticle schema markup",
                "impact": "low",
                "priority": "low",
                "implementation_guidance": "Add structured data for better search engine understanding",
            })

        # Readability
        if analysis["readability_score"] < 60:
            recommendations.append({
                "recommendation_type": "readability_low",
                "current_value": f"{analysis['readability_score']:.0f}",
                "recommended_value": "Improve readability to 60+",
                "impact": "medium",
                "priority": "medium",
                "implementation_guidance": "Use shorter sentences, simpler words, and better formatting",
            })

        return recommendations

    async def _apply_optimizations(
        self,
        content: str,
        recommendations: List[Dict[str, Any]],
    ) -> str:
        """Apply optimizations to content.

        Args:
            content: Original content
            recommendations: Optimization recommendations

        Returns:
            Optimized content
        """
        optimized_content = content

        # For now, return original content
        # In production, would apply recommendations using LLM
        logger.info(f"Applying {len(recommendations)} optimizations")

        return optimized_content

    async def _optimize_title(
        self,
        title: str,
        keywords: List[str],
    ) -> str:
        """Optimize title for SEO.

        Args:
            title: Original title
            keywords: Target keywords

        Returns:
            Optimized title
        """
        # Check if primary keyword is in title
        primary_keyword = keywords[0] if keywords else ""

        if primary_keyword and primary_keyword.lower() not in title.lower():
            # Add primary keyword to title
            optimized_title = f"{title} | {primary_keyword}"
            return optimized_title[:60]  # Keep under 60 characters

        return title

    def _identify_changes(self, original: str, optimized: str) -> List[str]:
        """Identify changes made to content.

        Args:
            original: Original content
            optimized: Optimized content

        Returns:
            List of changes
        """
        changes = []

        if original != optimized:
            changes.append("Content structure improved")
            changes.append("Keyword optimization applied")
            changes.append("Readability enhanced")

        return changes

    def _estimate_ranking_improvement(
        self,
        analysis: Dict[str, Any],
        recommendations: List[Dict[str, Any]],
    ) -> float:
        """Estimate ranking improvement from optimizations.

        Args:
            analysis: Content analysis
            recommendations: Optimization recommendations

        Returns:
            Estimated improvement percentage
        """
        improvement = 0.0

        # High priority recommendations
        high_priority = sum(1 for r in recommendations if r.get("priority") == "high")
        improvement += high_priority * 5

        # Medium priority recommendations
        medium_priority = sum(1 for r in recommendations if r.get("priority") == "medium")
        improvement += medium_priority * 2

        # Readability bonus
        if analysis["readability_score"] > 70:
            improvement += 5

        return min(100.0, improvement)

    def _calculate_readability_score(self, content: str) -> float:
        """Calculate readability score (0-100).

        Args:
            content: Content to score

        Returns:
            Readability score
        """
        # Simple readability calculation
        sentences = len(re.split(r"[.!?]+", content))
        words = len(content.split())
        paragraphs = len(re.split(r"\n\n+", content))

        if sentences == 0 or words == 0:
            return 50.0

        avg_sentence_length = words / sentences
        avg_paragraph_length = words / paragraphs if paragraphs > 0 else words

        # Flesch Reading Ease approximation
        score = 206.835 - 1.015 * avg_sentence_length - 84.6 * (1 / avg_paragraph_length)
        score = max(0, min(100, score))

        return score

    async def close(self) -> None:
        """Close service resources."""
        logger.info("Content optimization service closed")
