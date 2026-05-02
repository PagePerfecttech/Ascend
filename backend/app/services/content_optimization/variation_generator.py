"""Content variation generation service."""
import logging
from typing import List, Dict, Any, Optional
from app.services.llm.unified_client import UnifiedLLMClient
from app.services.llm.base_client import LLMRequest
import uuid

logger = logging.getLogger(__name__)


class ContentVariationGenerator:
    """Service for generating content variations for A/B testing."""

    def __init__(self, llm_client: Optional[UnifiedLLMClient] = None):
        """Initialize variation generator.

        Args:
            llm_client: Unified LLM client for generation
        """
        self.llm_client = llm_client

    async def generate_variations(
        self,
        content: str,
        title: str,
        variation_count: int = 3,
        variation_types: Optional[List[str]] = None,
        brand_voice_profile: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Generate content variations for A/B testing.

        Args:
            content: Original content
            title: Original title
            variation_count: Number of variations to generate
            variation_types: Types of variations (title, intro, cta, etc.)
            brand_voice_profile: Brand voice profile (optional)

        Returns:
            Generated variations
        """
        logger.info(f"Generating {variation_count} content variations")

        if not variation_types:
            variation_types = ["title", "intro", "cta"]

        variations = []

        for variation_type in variation_types[:variation_count]:
            if variation_type == "title":
                title_variations = await self._generate_title_variations(
                    title, variation_count
                )
                for i, var_title in enumerate(title_variations):
                    variations.append({
                        "variation_id": str(uuid.uuid4()),
                        "variation_type": "title",
                        "original_content": title,
                        "variation_content": var_title,
                        "expected_impact": "Improved CTR and engagement",
                    })

            elif variation_type == "intro":
                intro_variations = await self._generate_intro_variations(
                    content, variation_count
                )
                for i, var_intro in enumerate(intro_variations):
                    variations.append({
                        "variation_id": str(uuid.uuid4()),
                        "variation_type": "intro",
                        "original_content": self._extract_intro(content),
                        "variation_content": var_intro,
                        "expected_impact": "Improved engagement and time on page",
                    })

            elif variation_type == "cta":
                cta_variations = await self._generate_cta_variations(variation_count)
                for i, var_cta in enumerate(cta_variations):
                    variations.append({
                        "variation_id": str(uuid.uuid4()),
                        "variation_type": "cta",
                        "original_content": self._extract_cta(content),
                        "variation_content": var_cta,
                        "expected_impact": "Improved conversion rate",
                    })

            elif variation_type == "structure":
                structure_variations = await self._generate_structure_variations(
                    content, variation_count
                )
                for i, var_structure in enumerate(structure_variations):
                    variations.append({
                        "variation_id": str(uuid.uuid4()),
                        "variation_type": "structure",
                        "original_content": content[:200],
                        "variation_content": var_structure[:200],
                        "expected_impact": "Improved readability and engagement",
                    })

        return {
            "variations": variations[:variation_count],
            "variation_count": len(variations[:variation_count]),
        }

    async def _generate_title_variations(
        self,
        title: str,
        count: int = 3,
    ) -> List[str]:
        """Generate title variations.

        Args:
            title: Original title
            count: Number of variations

        Returns:
            List of title variations
        """
        if not self.llm_client:
            return [f"{title} - {i+1}" for i in range(count)]

        prompt = f"""Generate {count} alternative titles for the following title. Each title should:
1. Be compelling and click-worthy
2. Include the main keyword
3. Be under 60 characters
4. Be unique and different from the original

Original Title: {title}

Please provide only the titles, one per line, without numbering or additional text."""

        request = LLMRequest(
            prompt=prompt,
            system_prompt="You are an expert copywriter specializing in SEO titles and headlines.",
            temperature=0.8,
            max_tokens=300,
        )

        response = await self.llm_client.generate(request)
        titles = [t.strip() for t in response.content.split("\n") if t.strip()]
        return titles[:count]

    async def _generate_intro_variations(
        self,
        content: str,
        count: int = 3,
    ) -> List[str]:
        """Generate intro variations.

        Args:
            content: Original content
            count: Number of variations

        Returns:
            List of intro variations
        """
        if not self.llm_client:
            return [f"Intro variation {i+1}" for i in range(count)]

        intro = self._extract_intro(content)

        prompt = f"""Generate {count} alternative introductions for the following content. Each introduction should:
1. Hook the reader immediately
2. Clearly state the value proposition
3. Be 2-3 sentences
4. Maintain the same tone and style

Original Introduction:
{intro}

Please provide only the introductions, separated by blank lines, without numbering or additional text."""

        request = LLMRequest(
            prompt=prompt,
            system_prompt="You are an expert copywriter specializing in engaging introductions.",
            temperature=0.8,
            max_tokens=500,
        )

        response = await self.llm_client.generate(request)
        intros = [i.strip() for i in response.content.split("\n\n") if i.strip()]
        return intros[:count]

    async def _generate_cta_variations(self, count: int = 3) -> List[str]:
        """Generate CTA variations.

        Args:
            count: Number of variations

        Returns:
            List of CTA variations
        """
        if not self.llm_client:
            return [f"CTA {i+1}" for i in range(count)]

        prompt = f"""Generate {count} compelling call-to-action (CTA) variations. Each CTA should:
1. Be action-oriented
2. Create urgency or value
3. Be 3-8 words
4. Be unique and different

Please provide only the CTAs, one per line, without numbering or additional text."""

        request = LLMRequest(
            prompt=prompt,
            system_prompt="You are an expert copywriter specializing in high-converting CTAs.",
            temperature=0.8,
            max_tokens=200,
        )

        response = await self.llm_client.generate(request)
        ctas = [c.strip() for c in response.content.split("\n") if c.strip()]
        return ctas[:count]

    async def _generate_structure_variations(
        self,
        content: str,
        count: int = 3,
    ) -> List[str]:
        """Generate structure variations.

        Args:
            content: Original content
            count: Number of variations

        Returns:
            List of structure variations
        """
        if not self.llm_client:
            return [content for _ in range(count)]

        prompt = f"""Reorganize the following content in {count} different ways while maintaining all information. Each variation should:
1. Use a different structure (e.g., problem-solution, chronological, importance-based)
2. Maintain the same tone and key messages
3. Be approximately the same length

Original Content:
{content[:500]}

Please provide {count} different versions with different structures, separated by "---"."""

        request = LLMRequest(
            prompt=prompt,
            system_prompt="You are an expert content strategist specializing in content structure and organization.",
            temperature=0.7,
            max_tokens=1000,
        )

        response = await self.llm_client.generate(request)
        structures = [s.strip() for s in response.content.split("---") if s.strip()]
        return structures[:count]

    def _extract_intro(self, content: str) -> str:
        """Extract introduction from content.

        Args:
            content: Content to extract from

        Returns:
            Introduction text
        """
        # Get first paragraph
        paragraphs = content.split("\n\n")
        if paragraphs:
            return paragraphs[0][:200]
        return content[:200]

    def _extract_cta(self, content: str) -> str:
        """Extract CTA from content.

        Args:
            content: Content to extract from

        Returns:
            CTA text
        """
        # Look for common CTA patterns
        import re
        cta_patterns = [
            r"(?:Click|Learn|Sign|Get|Download|Subscribe|Join|Start).*?(?:\.|$)",
        ]

        for pattern in cta_patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                return match.group(0)

        # Default CTA
        return "Learn more"

    async def close(self) -> None:
        """Close service resources."""
        logger.info("Variation generator closed")
