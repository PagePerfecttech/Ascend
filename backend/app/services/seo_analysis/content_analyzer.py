"""Content analyzer for SEO analysis."""
import logging
import re
from typing import Any, Dict, List, Optional
from bs4 import BeautifulSoup
from app.schemas.seo_analysis import ContentAnalysisResult
from .base_analyzer import BaseAnalyzer

logger = logging.getLogger(__name__)


class ContentAnalyzer(BaseAnalyzer):
    """Analyzer for content quality and optimization."""

    async def analyze(self, url: str, target_keywords: Optional[List[str]] = None, **kwargs) -> ContentAnalysisResult:
        """Analyze content quality and optimization.

        Args:
            url: URL to analyze
            target_keywords: Target keywords to check for
            **kwargs: Additional arguments

        Returns:
            Content analysis result
        """
        html_content = await self.fetch_url(url)
        if not html_content:
            logger.warning(f"Could not fetch content for {url}")
            return self._create_empty_result(url)

        soup = BeautifulSoup(html_content, "html.parser")
        target_keywords = target_keywords or []

        # Extract content
        title = self._extract_title(soup)
        content_text = self._extract_content(soup)
        word_count = len(content_text.split())

        # Calculate scores
        keyword_optimization_score = self._calculate_keyword_optimization(content_text, target_keywords)
        semantic_relevance_score = self._calculate_semantic_relevance(content_text, target_keywords)
        readability_score = self._calculate_readability(content_text)
        originality_score = kwargs.get("originality_score", 85.0)
        engagement_potential = self._calculate_engagement_potential(soup, content_text)

        # Find keywords
        target_keywords_found = self._find_keywords_in_content(content_text, target_keywords)
        missing_keywords = [k for k in target_keywords if k not in target_keywords_found]

        # Identify content gaps
        content_gaps = self._identify_content_gaps(content_text, target_keywords)

        # Generate recommendations
        recommendations = self._generate_recommendations(
            keyword_optimization_score, semantic_relevance_score, readability_score,
            originality_score, engagement_potential, missing_keywords, content_gaps
        )

        # Calculate overall score
        overall_score = self._calculate_overall_score(
            keyword_optimization_score, semantic_relevance_score, readability_score,
            originality_score, engagement_potential
        )

        return ContentAnalysisResult(
            url=url,
            title=title or "Untitled",
            word_count=word_count,
            keyword_optimization_score=keyword_optimization_score,
            semantic_relevance_score=semantic_relevance_score,
            readability_score=readability_score,
            originality_score=originality_score,
            engagement_potential=engagement_potential,
            target_keywords_found=target_keywords_found,
            missing_keywords=missing_keywords,
            content_gaps=content_gaps,
            recommendations=recommendations,
            overall_score=overall_score,
        )

    def _extract_title(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract page title."""
        title_tag = soup.find("title")
        return title_tag.string if title_tag else None

    def _extract_content(self, soup: BeautifulSoup) -> str:
        """Extract main content from page."""
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()

        # Get text
        text = soup.get_text()

        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = " ".join(chunk for chunk in chunks if chunk)

        return text

    def _calculate_keyword_optimization(self, content: str, keywords: List[str]) -> float:
        """Calculate keyword optimization score."""
        if not keywords or not content:
            return 0.0

        content_lower = content.lower()
        word_count = len(content.split())

        if word_count == 0:
            return 0.0

        # Count keyword occurrences
        keyword_count = 0
        for keyword in keywords:
            keyword_lower = keyword.lower()
            count = content_lower.count(keyword_lower)
            keyword_count += count

        # Calculate density
        density = (keyword_count / word_count) * 100

        # Optimal density is 1-3%
        if 1 <= density <= 3:
            return 100.0
        elif 0.5 <= density < 1 or 3 < density <= 5:
            return 75.0
        elif 0.1 <= density < 0.5 or 5 < density <= 10:
            return 50.0
        else:
            return 25.0

    def _calculate_semantic_relevance(self, content: str, keywords: List[str]) -> float:
        """Calculate semantic relevance score."""
        if not keywords or not content:
            return 0.0

        content_lower = content.lower()
        score = 0.0

        for keyword in keywords:
            keyword_lower = keyword.lower()
            words = keyword_lower.split()

            # Check if all words appear in content
            if all(word in content_lower for word in words):
                score += 20.0

        return min(100.0, score)

    def _calculate_readability(self, content: str) -> float:
        """Calculate readability score."""
        if not content:
            return 0.0

        sentences = len(re.split(r"[.!?]+", content))
        words = len(content.split())

        if sentences == 0 or words == 0:
            return 0.0

        avg_words_per_sentence = words / sentences
        avg_word_length = sum(len(word) for word in content.split()) / words

        # Flesch Reading Ease approximation
        score = 206.835 - 1.015 * avg_words_per_sentence - 84.6 * (avg_word_length / 5)
        return max(0.0, min(100.0, score))

    def _calculate_engagement_potential(self, soup: BeautifulSoup, content: str) -> float:
        """Calculate engagement potential score."""
        score = 0.0

        # Check for multimedia (images, videos)
        images = len(soup.find_all("img"))
        videos = len(soup.find_all("iframe"))
        score += min(20, (images + videos) * 2)

        # Check for headings (structure)
        headings = len(soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6"]))
        score += min(20, headings * 3)

        # Check for lists
        lists = len(soup.find_all(["ul", "ol"]))
        score += min(15, lists * 5)

        # Check for links
        links = len(soup.find_all("a"))
        score += min(15, links * 1)

        # Check for word count (longer content typically engages more)
        word_count = len(content.split())
        if word_count > 2000:
            score += 20
        elif word_count > 1000:
            score += 15
        elif word_count > 500:
            score += 10
        else:
            score += 5

        # Check for formatting (bold, italic)
        bold_tags = len(soup.find_all("strong")) + len(soup.find_all("b"))
        italic_tags = len(soup.find_all("em")) + len(soup.find_all("i"))
        score += min(10, (bold_tags + italic_tags) * 0.5)

        return min(100.0, score)

    def _find_keywords_in_content(self, content: str, keywords: List[str]) -> List[str]:
        """Find which target keywords appear in content."""
        content_lower = content.lower()
        found = []

        for keyword in keywords:
            if keyword.lower() in content_lower:
                found.append(keyword)

        return found

    def _identify_content_gaps(self, content: str, keywords: List[str]) -> List[str]:
        """Identify content gaps."""
        gaps = []

        # Check for missing keyword variations
        for keyword in keywords:
            words = keyword.split()
            if len(words) > 1:
                # Check if individual words appear
                for word in words:
                    if word.lower() not in content.lower():
                        gaps.append(f"Missing keyword component: {word}")

        # Check for missing common related terms
        related_terms = {
            "benefits": ["advantage", "benefit", "profit"],
            "how to": ["tutorial", "guide", "steps", "process"],
            "best": ["top", "excellent", "superior"],
            "cheap": ["affordable", "inexpensive", "budget"],
        }

        for keyword in keywords:
            keyword_lower = keyword.lower()
            for term, related in related_terms.items():
                if term in keyword_lower:
                    if not any(r in content.lower() for r in related):
                        gaps.append(f"Missing related term for '{term}'")

        return list(set(gaps))[:5]  # Return top 5 gaps

    def _generate_recommendations(
        self,
        keyword_optimization_score: float,
        semantic_relevance_score: float,
        readability_score: float,
        originality_score: float,
        engagement_potential: float,
        missing_keywords: List[str],
        content_gaps: List[str],
    ) -> List[str]:
        """Generate content recommendations."""
        recommendations = []

        # Keyword optimization
        if keyword_optimization_score < 75:
            recommendations.append("Improve keyword optimization by naturally incorporating target keywords")

        # Semantic relevance
        if semantic_relevance_score < 75:
            recommendations.append("Enhance semantic relevance by including keyword variations and related terms")

        # Readability
        if readability_score < 60:
            recommendations.append("Improve readability by using shorter sentences and simpler language")

        # Originality
        if originality_score < 80:
            recommendations.append("Increase content originality and unique value proposition")

        # Engagement
        if engagement_potential < 60:
            recommendations.append("Add multimedia (images, videos) and better formatting to improve engagement")

        # Missing keywords
        if missing_keywords:
            recommendations.append(f"Incorporate missing keywords: {', '.join(missing_keywords[:3])}")

        # Content gaps
        if content_gaps:
            recommendations.append(f"Address content gaps: {content_gaps[0]}")

        # Word count
        recommendations.append("Aim for 1,500-2,500 words for comprehensive coverage")

        return recommendations

    def _calculate_overall_score(
        self,
        keyword_optimization_score: float,
        semantic_relevance_score: float,
        readability_score: float,
        originality_score: float,
        engagement_potential: float,
    ) -> float:
        """Calculate overall content score."""
        weights = {
            "keyword": 0.25,
            "semantic": 0.20,
            "readability": 0.20,
            "originality": 0.20,
            "engagement": 0.15,
        }

        metrics = {
            "keyword": keyword_optimization_score,
            "semantic": semantic_relevance_score,
            "readability": readability_score,
            "originality": originality_score,
            "engagement": engagement_potential,
        }

        return self._calculate_score(metrics, weights)

    def _create_empty_result(self, url: str) -> ContentAnalysisResult:
        """Create an empty result when analysis fails."""
        return ContentAnalysisResult(
            url=url,
            title="Untitled",
            word_count=0,
            keyword_optimization_score=0.0,
            semantic_relevance_score=0.0,
            readability_score=0.0,
            originality_score=0.0,
            engagement_potential=0.0,
            overall_score=0.0,
        )
