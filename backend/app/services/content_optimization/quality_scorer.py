"""Content quality scoring service."""
import logging
from typing import List, Dict, Any
import re

logger = logging.getLogger(__name__)


class ContentQualityScorer:
    """Service for scoring content quality."""

    def __init__(self):
        """Initialize quality scorer."""
        self.weights = {
            "keyword_optimization": 0.20,
            "readability": 0.20,
            "originality": 0.15,
            "engagement_potential": 0.20,
            "seo_friendliness": 0.15,
            "brand_voice_alignment": 0.10,
        }

    def score_content(
        self,
        content: str,
        title: str,
        target_keywords: List[str],
        brand_voice_profile: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Score content quality.

        Args:
            content: Content to score
            title: Content title
            target_keywords: Target keywords
            brand_voice_profile: Brand voice profile (optional)

        Returns:
            Quality score breakdown
        """
        logger.info("Scoring content quality")

        scores = {
            "keyword_optimization": self._score_keyword_optimization(content, title, target_keywords),
            "readability": self._score_readability(content),
            "originality": self._score_originality(content),
            "engagement_potential": self._score_engagement_potential(content),
            "seo_friendliness": self._score_seo_friendliness(content, title),
            "brand_voice_alignment": self._score_brand_voice_alignment(
                content, brand_voice_profile
            ) if brand_voice_profile else 75.0,
        }

        # Calculate overall score
        overall_score = sum(
            scores[key] * self.weights[key]
            for key in scores
        )

        return {
            "scores": scores,
            "overall_score": overall_score,
            "strengths": self._identify_strengths(scores),
            "weaknesses": self._identify_weaknesses(scores),
        }

    def _score_keyword_optimization(
        self,
        content: str,
        title: str,
        target_keywords: List[str],
    ) -> float:
        """Score keyword optimization (0-100).

        Args:
            content: Content to score
            title: Content title
            target_keywords: Target keywords

        Returns:
            Keyword optimization score
        """
        score = 0.0
        content_lower = content.lower()
        title_lower = title.lower()

        if not target_keywords:
            return 50.0

        # Check keyword presence
        keywords_found = 0
        for keyword in target_keywords:
            if keyword.lower() in content_lower:
                keywords_found += 1

        keyword_coverage = (keywords_found / len(target_keywords)) * 100
        score += keyword_coverage * 0.4

        # Check keyword in title
        if target_keywords and target_keywords[0].lower() in title_lower:
            score += 20

        # Check keyword density
        primary_keyword = target_keywords[0] if target_keywords else ""
        if primary_keyword:
            count = content_lower.count(primary_keyword.lower())
            word_count = len(content.split())
            if word_count > 0:
                density = (count / word_count) * 100
                # Optimal density is 0.5-2%
                if 0.5 <= density <= 2:
                    score += 20
                elif 0.1 <= density <= 3:
                    score += 10

        # Check keyword in first 100 words
        first_100_words = " ".join(content.split()[:100]).lower()
        if primary_keyword and primary_keyword.lower() in first_100_words:
            score += 10

        # Check keyword in headings
        headings = re.findall(r"^#+\s+(.+)$", content, re.MULTILINE)
        for heading in headings:
            if primary_keyword and primary_keyword.lower() in heading.lower():
                score += 10
                break

        return min(100.0, score)

    def _score_readability(self, content: str) -> float:
        """Score readability (0-100).

        Args:
            content: Content to score

        Returns:
            Readability score
        """
        # Calculate Flesch Reading Ease
        sentences = len(re.split(r"[.!?]+", content))
        words = len(content.split())
        syllables = self._count_syllables(content)

        if sentences == 0 or words == 0:
            return 50.0

        # Flesch Reading Ease formula
        score = 206.835 - 1.015 * (words / sentences) - 84.6 * (syllables / words)
        score = max(0, min(100, score))

        return score

    def _score_originality(self, content: str) -> float:
        """Score originality (0-100).

        Args:
            content: Content to score

        Returns:
            Originality score
        """
        # Simple originality check based on unique phrases
        words = content.split()
        unique_words = len(set(words))
        total_words = len(words)

        if total_words == 0:
            return 50.0

        uniqueness_ratio = unique_words / total_words
        score = uniqueness_ratio * 100

        # Penalize very short content
        if total_words < 300:
            score *= 0.8

        return min(100.0, score)

    def _score_engagement_potential(self, content: str) -> float:
        """Score engagement potential (0-100).

        Args:
            content: Content to score

        Returns:
            Engagement potential score
        """
        score = 50.0

        # Check for questions
        questions = len(re.findall(r"\?", content))
        score += min(20, questions * 2)

        # Check for lists
        lists = len(re.findall(r"^[-*]\s+", content, re.MULTILINE))
        score += min(15, lists * 1.5)

        # Check for emphasis (bold, italic)
        emphasis = len(re.findall(r"\*\*.*?\*\*|\*.*?\*|__.*?__|_.*?_", content))
        score += min(10, emphasis * 1)

        # Check for headings
        headings = len(re.findall(r"^#+\s+", content, re.MULTILINE))
        score += min(15, headings * 2)

        # Check for images
        images = len(re.findall(r"!\[.*?\]\(.*?\)", content))
        score += min(10, images * 3)

        return min(100.0, score)

    def _score_seo_friendliness(self, content: str, title: str) -> float:
        """Score SEO friendliness (0-100).

        Args:
            content: Content to score
            title: Content title

        Returns:
            SEO friendliness score
        """
        score = 50.0

        # Title length (optimal: 50-60 characters)
        title_length = len(title)
        if 50 <= title_length <= 60:
            score += 15
        elif 30 <= title_length <= 70:
            score += 10

        # Content length (optimal: 1500+ words)
        word_count = len(content.split())
        if word_count >= 1500:
            score += 15
        elif word_count >= 1000:
            score += 10
        elif word_count >= 500:
            score += 5

        # Heading structure
        h1_count = len(re.findall(r"^#\s+", content, re.MULTILINE))
        h2_count = len(re.findall(r"^##\s+", content, re.MULTILINE))
        if h1_count == 1 and h2_count >= 2:
            score += 15
        elif h1_count >= 1 and h2_count >= 1:
            score += 10

        # Internal links
        internal_links = len(re.findall(r"\[.*?\]\(/.*?\)", content))
        if internal_links >= 3:
            score += 10
        elif internal_links >= 1:
            score += 5

        # External links
        external_links = len(re.findall(r"\[.*?\]\(https?://.*?\)", content))
        if external_links >= 2:
            score += 10
        elif external_links >= 1:
            score += 5

        return min(100.0, score)

    def _score_brand_voice_alignment(
        self,
        content: str,
        brand_voice_profile: Dict[str, Any],
    ) -> float:
        """Score brand voice alignment (0-100).

        Args:
            content: Content to score
            brand_voice_profile: Brand voice profile

        Returns:
            Brand voice alignment score
        """
        score = 50.0

        if not brand_voice_profile:
            return score

        # Check for key phrases
        key_phrases = brand_voice_profile.get("key_phrases", [])
        phrases_found = sum(
            1 for phrase in key_phrases
            if phrase.lower() in content.lower()
        )
        score += min(20, phrases_found * 5)

        # Check for avoided phrases
        avoid_phrases = brand_voice_profile.get("avoid_phrases", [])
        phrases_avoided = sum(
            1 for phrase in avoid_phrases
            if phrase.lower() not in content.lower()
        )
        if avoid_phrases:
            score += (phrases_avoided / len(avoid_phrases)) * 20

        # Check for brand values
        brand_values = brand_voice_profile.get("brand_values", [])
        values_found = sum(
            1 for value in brand_values
            if value.lower() in content.lower()
        )
        score += min(20, values_found * 5)

        return min(100.0, score)

    def _identify_strengths(self, scores: Dict[str, float]) -> List[str]:
        """Identify content strengths.

        Args:
            scores: Quality scores

        Returns:
            List of strengths
        """
        strengths = []

        for metric, score in scores.items():
            if score >= 80:
                if metric == "keyword_optimization":
                    strengths.append("Excellent keyword optimization")
                elif metric == "readability":
                    strengths.append("Highly readable content")
                elif metric == "originality":
                    strengths.append("Original and unique content")
                elif metric == "engagement_potential":
                    strengths.append("High engagement potential")
                elif metric == "seo_friendliness":
                    strengths.append("SEO-friendly structure")
                elif metric == "brand_voice_alignment":
                    strengths.append("Strong brand voice alignment")

        return strengths

    def _identify_weaknesses(self, scores: Dict[str, float]) -> List[str]:
        """Identify content weaknesses.

        Args:
            scores: Quality scores

        Returns:
            List of weaknesses
        """
        weaknesses = []

        for metric, score in scores.items():
            if score < 60:
                if metric == "keyword_optimization":
                    weaknesses.append("Weak keyword optimization")
                elif metric == "readability":
                    weaknesses.append("Poor readability")
                elif metric == "originality":
                    weaknesses.append("Low originality")
                elif metric == "engagement_potential":
                    weaknesses.append("Low engagement potential")
                elif metric == "seo_friendliness":
                    weaknesses.append("Poor SEO structure")
                elif metric == "brand_voice_alignment":
                    weaknesses.append("Weak brand voice alignment")

        return weaknesses

    def _count_syllables(self, text: str) -> int:
        """Count syllables in text (approximation).

        Args:
            text: Text to count syllables in

        Returns:
            Approximate syllable count
        """
        syllable_count = 0
        vowels = "aeiouy"
        previous_was_vowel = False

        for char in text.lower():
            is_vowel = char in vowels
            if is_vowel and not previous_was_vowel:
                syllable_count += 1
            previous_was_vowel = is_vowel

        return max(1, syllable_count)
