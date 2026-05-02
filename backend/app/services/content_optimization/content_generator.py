"""Content generation service using LLM."""
import logging
from typing import List, Dict, Any, Optional
from app.services.llm.unified_client import UnifiedLLMClient
from app.services.llm.base_client import LLMRequest
import json
import re

logger = logging.getLogger(__name__)


class ContentGenerationService:
    """Service for generating SEO-optimized content using LLM."""

    def __init__(self, llm_client: Optional[UnifiedLLMClient] = None):
        """Initialize content generation service.

        Args:
            llm_client: Unified LLM client for content generation
        """
        self.llm_client = llm_client

    async def generate_content(
        self,
        topic: str,
        keywords: List[str],
        content_type: str = "blog_post",
        target_audience: str = "general",
        tone: str = "professional",
        length: int = 2000,
        include_cta: bool = True,
        include_internal_links: bool = True,
        include_schema_markup: bool = True,
    ) -> Dict[str, Any]:
        """Generate SEO-optimized content.

        Args:
            topic: Content topic
            keywords: Target keywords
            content_type: Type of content (blog_post, landing_page, guide, etc.)
            target_audience: Target audience description
            tone: Desired tone (professional, casual, friendly, etc.)
            length: Target word count
            include_cta: Include call-to-action
            include_internal_links: Include internal link suggestions
            include_schema_markup: Include schema markup suggestions

        Returns:
            Generated content with metadata
        """
        logger.info(f"Generating {content_type} content for topic: {topic}")

        # Build prompt for content generation
        prompt = self._build_generation_prompt(
            topic=topic,
            keywords=keywords,
            content_type=content_type,
            target_audience=target_audience,
            tone=tone,
            length=length,
            include_cta=include_cta,
            include_internal_links=include_internal_links,
            include_schema_markup=include_schema_markup,
        )

        # Generate content using LLM
        if not self.llm_client:
            logger.error("LLM client not initialized")
            raise Exception("LLM client not initialized")

        request = LLMRequest(
            prompt=prompt,
            system_prompt="You are an expert SEO content writer. Generate high-quality, SEO-optimized content that ranks well in search engines.",
            temperature=0.7,
            max_tokens=int(length * 1.5),  # Allow extra tokens for formatting
        )

        response = await self.llm_client.generate(request)
        content = response.content

        # Parse generated content
        parsed_content = self._parse_generated_content(
            content,
            include_cta=include_cta,
            include_internal_links=include_internal_links,
            include_schema_markup=include_schema_markup,
        )

        # Extract title
        title = self._extract_title(parsed_content.get("content", ""), topic)

        # Calculate word count
        word_count = len(parsed_content.get("content", "").split())

        # Extract keywords used
        keywords_used = self._extract_keywords_used(
            parsed_content.get("content", ""), keywords
        )

        return {
            "title": title,
            "content": parsed_content.get("content", ""),
            "word_count": word_count,
            "keywords_used": keywords_used,
            "cta_suggestions": parsed_content.get("cta_suggestions", []),
            "internal_link_suggestions": parsed_content.get("internal_link_suggestions", []),
            "schema_markup_suggestions": parsed_content.get("schema_markup_suggestions", []),
            "estimated_reading_time": max(1, word_count // 200),
        }

    def _build_generation_prompt(
        self,
        topic: str,
        keywords: List[str],
        content_type: str,
        target_audience: str,
        tone: str,
        length: int,
        include_cta: bool,
        include_internal_links: bool,
        include_schema_markup: bool,
    ) -> str:
        """Build prompt for content generation.

        Args:
            topic: Content topic
            keywords: Target keywords
            content_type: Type of content
            target_audience: Target audience
            tone: Desired tone
            length: Target word count
            include_cta: Include CTA
            include_internal_links: Include internal links
            include_schema_markup: Include schema markup

        Returns:
            Formatted prompt
        """
        keywords_str = ", ".join(keywords)

        prompt = f"""Create a high-quality, SEO-optimized {content_type} about "{topic}".

Target Keywords: {keywords_str}
Target Audience: {target_audience}
Tone: {tone}
Target Word Count: {length} words
Content Type: {content_type}

Requirements:
1. Naturally incorporate all target keywords throughout the content
2. Use clear, engaging language appropriate for the target audience
3. Structure content with proper headings (H1, H2, H3)
4. Include an engaging introduction and conclusion
5. Use short paragraphs and bullet points for readability
6. Ensure content is factually accurate and well-researched
7. Write in a {tone} tone
"""

        if include_cta:
            prompt += "8. Include a compelling call-to-action at the end\n"

        if include_internal_links:
            prompt += "9. Suggest 3-5 internal link opportunities with anchor text\n"

        if include_schema_markup:
            prompt += "10. Suggest relevant schema markup (Article, FAQPage, etc.)\n"

        prompt += f"""
Please generate the content now. Format the output as follows:
- Start with the main content
- If including CTAs, add a section labeled "CTA_SUGGESTIONS:" with bullet points
- If including internal links, add a section labeled "INTERNAL_LINKS:" with format "anchor text -> target page"
- If including schema markup, add a section labeled "SCHEMA_MARKUP:" with JSON suggestions
"""

        return prompt

    def _parse_generated_content(
        self,
        content: str,
        include_cta: bool = True,
        include_internal_links: bool = True,
        include_schema_markup: bool = True,
    ) -> Dict[str, Any]:
        """Parse generated content into structured format.

        Args:
            content: Generated content
            include_cta: Parse CTA suggestions
            include_internal_links: Parse internal link suggestions
            include_schema_markup: Parse schema markup suggestions

        Returns:
            Parsed content
        """
        result = {
            "content": content,
            "cta_suggestions": [],
            "internal_link_suggestions": [],
            "schema_markup_suggestions": [],
        }

        # Extract CTA suggestions
        if include_cta and "CTA_SUGGESTIONS:" in content:
            cta_section = content.split("CTA_SUGGESTIONS:")[1].split("\n\n")[0]
            result["cta_suggestions"] = [
                line.strip().lstrip("- ").lstrip("* ")
                for line in cta_section.split("\n")
                if line.strip()
            ]
            result["content"] = content.split("CTA_SUGGESTIONS:")[0]

        # Extract internal link suggestions
        if include_internal_links and "INTERNAL_LINKS:" in content:
            links_section = content.split("INTERNAL_LINKS:")[1].split("\n\n")[0]
            for line in links_section.split("\n"):
                if "->" in line:
                    parts = line.split("->")
                    if len(parts) == 2:
                        result["internal_link_suggestions"].append({
                            "anchor_text": parts[0].strip().lstrip("- ").lstrip("* "),
                            "target_page": parts[1].strip(),
                        })

        # Extract schema markup suggestions
        if include_schema_markup and "SCHEMA_MARKUP:" in content:
            markup_section = content.split("SCHEMA_MARKUP:")[1]
            try:
                # Try to parse JSON
                json_match = re.search(r"\{.*\}", markup_section, re.DOTALL)
                if json_match:
                    result["schema_markup_suggestions"] = [
                        json.loads(json_match.group())
                    ]
            except json.JSONDecodeError:
                logger.warning("Failed to parse schema markup JSON")

        return result

    def _extract_title(self, content: str, topic: str) -> str:
        """Extract or generate title from content.

        Args:
            content: Generated content
            topic: Content topic

        Returns:
            Title
        """
        # Try to extract H1 from content
        h1_match = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
        if h1_match:
            return h1_match.group(1).strip()

        # Try to extract first heading
        heading_match = re.search(r"^#+\s+(.+)$", content, re.MULTILINE)
        if heading_match:
            return heading_match.group(1).strip()

        # Fallback to topic
        return topic

    def _extract_keywords_used(self, content: str, keywords: List[str]) -> List[str]:
        """Extract which keywords are used in content.

        Args:
            content: Generated content
            keywords: Target keywords

        Returns:
            Keywords found in content
        """
        content_lower = content.lower()
        keywords_used = []

        for keyword in keywords:
            if keyword.lower() in content_lower:
                keywords_used.append(keyword)

        return keywords_used

    async def close(self) -> None:
        """Close service resources."""
        logger.info("Content generation service closed")
