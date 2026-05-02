"""Brand voice learning service."""
import logging
from typing import List, Dict, Any, Optional
from app.services.llm.unified_client import UnifiedLLMClient
from app.services.llm.base_client import LLMRequest
import re
from collections import Counter

logger = logging.getLogger(__name__)


class BrandVoiceLearner:
    """Service for learning and applying brand voice."""

    def __init__(self, llm_client: Optional[UnifiedLLMClient] = None):
        """Initialize brand voice learner.

        Args:
            llm_client: Unified LLM client for analysis
        """
        self.llm_client = llm_client

    async def learn_brand_voice(
        self,
        sample_content: List[str],
        brand_name: str,
        industry: str,
        target_audience: str,
    ) -> Dict[str, Any]:
        """Learn brand voice from sample content.

        Args:
            sample_content: Sample content to learn from
            brand_name: Brand name
            industry: Industry
            target_audience: Target audience

        Returns:
            Learned brand voice profile
        """
        logger.info(f"Learning brand voice from {len(sample_content)} samples")

        # Analyze samples
        analysis = self._analyze_samples(sample_content)

        # Use LLM to generate profile
        if self.llm_client:
            profile = await self._generate_profile_with_llm(
                sample_content=sample_content,
                brand_name=brand_name,
                industry=industry,
                target_audience=target_audience,
                analysis=analysis,
            )
        else:
            profile = self._generate_profile_from_analysis(
                brand_name=brand_name,
                industry=industry,
                target_audience=target_audience,
                analysis=analysis,
            )

        return {
            "brand_voice_profile": profile,
            "confidence_score": self._calculate_confidence_score(analysis),
            "key_characteristics": self._extract_key_characteristics(profile),
            "recommendations": self._generate_recommendations(profile),
        }

    def _analyze_samples(self, sample_content: List[str]) -> Dict[str, Any]:
        """Analyze sample content.

        Args:
            sample_content: Sample content to analyze

        Returns:
            Analysis results
        """
        combined_text = " ".join(sample_content)
        words = combined_text.split()
        sentences = re.split(r"[.!?]+", combined_text)

        analysis = {
            "total_samples": len(sample_content),
            "total_words": len(words),
            "avg_sentence_length": len(words) / len(sentences) if sentences else 0,
            "avg_word_length": sum(len(w) for w in words) / len(words) if words else 0,
            "unique_words": len(set(words)),
            "vocabulary_richness": len(set(words)) / len(words) if words else 0,
            "common_words": Counter(words).most_common(20),
            "question_count": len(re.findall(r"\?", combined_text)),
            "exclamation_count": len(re.findall(r"!", combined_text)),
            "has_contractions": bool(re.search(r"\b\w+n't\b|\b\w+'s\b", combined_text)),
            "has_slang": self._detect_slang(combined_text),
            "has_technical_terms": self._detect_technical_terms(combined_text),
        }

        return analysis

    async def _generate_profile_with_llm(
        self,
        sample_content: List[str],
        brand_name: str,
        industry: str,
        target_audience: str,
        analysis: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Generate brand voice profile using LLM.

        Args:
            sample_content: Sample content
            brand_name: Brand name
            industry: Industry
            target_audience: Target audience
            analysis: Content analysis

        Returns:
            Brand voice profile
        """
        samples_text = "\n\n".join(sample_content[:3])  # Use first 3 samples

        prompt = f"""Analyze the following sample content from {brand_name} (a {industry} company targeting {target_audience}) and create a detailed brand voice profile.

Sample Content:
{samples_text}

Please provide a JSON response with the following structure:
{{
  "tone": "description of tone (e.g., professional, casual, friendly, authoritative)",
  "style": "description of writing style (e.g., formal, conversational, narrative)",
  "vocabulary_level": "vocabulary level (simple, moderate, technical)",
  "key_phrases": ["list", "of", "key", "phrases"],
  "avoid_phrases": ["list", "of", "phrases", "to", "avoid"],
  "brand_values": ["list", "of", "brand", "values"],
  "unique_selling_points": ["list", "of", "USPs"]
}}

Provide only the JSON response, no additional text."""

        request = LLMRequest(
            prompt=prompt,
            system_prompt="You are an expert brand strategist. Analyze writing samples and create detailed brand voice profiles.",
            temperature=0.5,
            max_tokens=1000,
        )

        response = await self.llm_client.generate(request)

        # Parse JSON response
        try:
            import json
            profile_data = json.loads(response.content)
            return {
                "tone": profile_data.get("tone", "professional"),
                "style": profile_data.get("style", "formal"),
                "vocabulary_level": profile_data.get("vocabulary_level", "moderate"),
                "key_phrases": profile_data.get("key_phrases", []),
                "avoid_phrases": profile_data.get("avoid_phrases", []),
                "brand_values": profile_data.get("brand_values", []),
                "target_audience": target_audience,
                "unique_selling_points": profile_data.get("unique_selling_points", []),
            }
        except Exception as e:
            logger.error(f"Failed to parse LLM response: {str(e)}")
            return self._generate_profile_from_analysis(
                brand_name, industry, target_audience, analysis
            )

    def _generate_profile_from_analysis(
        self,
        brand_name: str,
        industry: str,
        target_audience: str,
        analysis: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Generate brand voice profile from analysis.

        Args:
            brand_name: Brand name
            industry: Industry
            target_audience: Target audience
            analysis: Content analysis

        Returns:
            Brand voice profile
        """
        # Determine tone based on analysis
        if analysis["question_count"] > 5:
            tone = "conversational"
        elif analysis["exclamation_count"] > 5:
            tone = "enthusiastic"
        else:
            tone = "professional"

        # Determine style
        if analysis["avg_sentence_length"] > 20:
            style = "formal"
        else:
            style = "conversational"

        # Determine vocabulary level
        if analysis["vocabulary_richness"] > 0.7:
            vocabulary_level = "technical"
        elif analysis["vocabulary_richness"] > 0.5:
            vocabulary_level = "moderate"
        else:
            vocabulary_level = "simple"

        # Extract key phrases
        key_phrases = [word for word, _ in analysis["common_words"][:10]]

        return {
            "tone": tone,
            "style": style,
            "vocabulary_level": vocabulary_level,
            "key_phrases": key_phrases,
            "avoid_phrases": [],
            "brand_values": [industry, "quality", "innovation"],
            "target_audience": target_audience,
            "unique_selling_points": [f"{brand_name} expertise", "customer focus"],
        }

    def _calculate_confidence_score(self, analysis: Dict[str, Any]) -> float:
        """Calculate confidence score for learned profile.

        Args:
            analysis: Content analysis

        Returns:
            Confidence score (0-100)
        """
        score = 50.0

        # More samples = higher confidence
        score += min(20, analysis["total_samples"] * 5)

        # More words = higher confidence
        score += min(15, analysis["total_words"] / 1000)

        # Higher vocabulary richness = higher confidence
        score += analysis["vocabulary_richness"] * 15

        return min(100.0, score)

    def _extract_key_characteristics(self, profile: Dict[str, Any]) -> List[str]:
        """Extract key characteristics from profile.

        Args:
            profile: Brand voice profile

        Returns:
            List of key characteristics
        """
        characteristics = []

        characteristics.append(f"Tone: {profile.get('tone', 'professional')}")
        characteristics.append(f"Style: {profile.get('style', 'formal')}")
        characteristics.append(f"Vocabulary: {profile.get('vocabulary_level', 'moderate')}")

        if profile.get("key_phrases"):
            characteristics.append(f"Key phrases: {', '.join(profile['key_phrases'][:3])}")

        if profile.get("brand_values"):
            characteristics.append(f"Values: {', '.join(profile['brand_values'][:3])}")

        return characteristics

    def _generate_recommendations(self, profile: Dict[str, Any]) -> List[str]:
        """Generate recommendations for maintaining brand voice.

        Args:
            profile: Brand voice profile

        Returns:
            List of recommendations
        """
        recommendations = []

        recommendations.append(f"Maintain a {profile.get('tone', 'professional')} tone throughout content")
        recommendations.append(f"Use {profile.get('style', 'formal')} writing style")
        recommendations.append(f"Keep vocabulary at {profile.get('vocabulary_level', 'moderate')} level")

        if profile.get("key_phrases"):
            recommendations.append(f"Incorporate key phrases naturally: {', '.join(profile['key_phrases'][:3])}")

        if profile.get("avoid_phrases"):
            recommendations.append(f"Avoid phrases: {', '.join(profile['avoid_phrases'][:3])}")

        recommendations.append("Ensure consistency across all content pieces")
        recommendations.append("Review content against brand voice profile before publishing")

        return recommendations

    def _detect_slang(self, text: str) -> bool:
        """Detect if text contains slang.

        Args:
            text: Text to analyze

        Returns:
            True if slang detected
        """
        slang_patterns = [
            r"\bgotta\b", r"\bwanna\b", r"\bkinda\b", r"\blotta\b",
            r"\bain't\b", r"\byall\b", r"\bfixin'\b",
        ]

        for pattern in slang_patterns:
            if re.search(pattern, text.lower()):
                return True

        return False

    def _detect_technical_terms(self, text: str) -> bool:
        """Detect if text contains technical terms.

        Args:
            text: Text to analyze

        Returns:
            True if technical terms detected
        """
        technical_patterns = [
            r"\bAPI\b", r"\bJSON\b", r"\bSQL\b", r"\bHTTP\b",
            r"\bcloud\b", r"\binfrastructure\b", r"\balgorithm\b",
        ]

        for pattern in technical_patterns:
            if re.search(pattern, text.lower()):
                return True

        return False

    async def apply_brand_voice(
        self,
        content: str,
        brand_voice_profile: Dict[str, Any],
    ) -> str:
        """Apply brand voice to content.

        Args:
            content: Content to apply brand voice to
            brand_voice_profile: Brand voice profile

        Returns:
            Content with brand voice applied
        """
        logger.info("Applying brand voice to content")

        if not self.llm_client:
            return content

        prompt = f"""Rewrite the following content to match this brand voice profile:

Tone: {brand_voice_profile.get('tone', 'professional')}
Style: {brand_voice_profile.get('style', 'formal')}
Vocabulary Level: {brand_voice_profile.get('vocabulary_level', 'moderate')}
Key Phrases to Use: {', '.join(brand_voice_profile.get('key_phrases', []))}
Phrases to Avoid: {', '.join(brand_voice_profile.get('avoid_phrases', []))}

Original Content:
{content}

Please rewrite the content to match the brand voice while preserving all key information."""

        request = LLMRequest(
            prompt=prompt,
            system_prompt="You are an expert copywriter. Rewrite content to match specific brand voice profiles.",
            temperature=0.7,
            max_tokens=len(content.split()) * 2,
        )

        response = await self.llm_client.generate(request)
        return response.content

    async def close(self) -> None:
        """Close service resources."""
        logger.info("Brand voice learner closed")
