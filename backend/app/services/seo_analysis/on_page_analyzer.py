"""On-page SEO analyzer."""
import logging
import re
from typing import Any, Dict, List, Optional
from bs4 import BeautifulSoup
from app.schemas.seo_analysis import (
    OnPageSEOAnalysisResult,
    OnPageSEORecommendation,
    OnPageSEOIssue,
)
from .base_analyzer import BaseAnalyzer

logger = logging.getLogger(__name__)


class OnPageAnalyzer(BaseAnalyzer):
    """Analyzer for on-page SEO factors."""

    async def analyze(self, url: str, target_keywords: Optional[List[str]] = None, **kwargs) -> OnPageSEOAnalysisResult:
        """Analyze on-page SEO factors.

        Args:
            url: URL to analyze
            target_keywords: Target keywords to check for
            **kwargs: Additional arguments

        Returns:
            On-page SEO analysis result
        """
        html_content = await self.fetch_url(url)
        if not html_content:
            logger.warning(f"Could not fetch content for {url}")
            return self._create_empty_result(url)

        soup = BeautifulSoup(html_content, "html.parser")
        target_keywords = target_keywords or []

        # Extract on-page elements
        title = self._extract_title(soup)
        meta_description = self._extract_meta_description(soup)
        h1_tags = self._extract_h1_tags(soup)
        keyword_density = self._calculate_keyword_density(soup, target_keywords)
        internal_links = self._count_internal_links(soup, url)
        external_links = self._count_external_links(soup)
        images_info = self._analyze_images(soup)
        readability_score = self._calculate_readability_score(soup)
        page_speed_score = kwargs.get("page_speed_score", 75.0)
        schema_markup = self._check_schema_markup(soup)

        # Generate recommendations
        issues, recommendations = self._generate_recommendations(
            title, meta_description, h1_tags, keyword_density,
            internal_links, external_links, images_info,
            readability_score, page_speed_score, schema_markup
        )

        # Calculate overall score
        overall_score = self._calculate_overall_score(
            title, meta_description, h1_tags, keyword_density,
            internal_links, external_links, images_info,
            readability_score, page_speed_score, schema_markup
        )

        return OnPageSEOAnalysisResult(
            url=url,
            title=title,
            meta_description=meta_description,
            h1_tags=h1_tags,
            keyword_density=keyword_density,
            internal_links_count=internal_links,
            external_links_count=external_links,
            images_count=images_info["total"],
            images_with_alt_text=images_info["with_alt"],
            readability_score=readability_score,
            schema_markup_found=schema_markup,
            page_speed_score=page_speed_score,
            issues=issues,
            overall_score=overall_score,
            recommendations=recommendations,
        )

    def _extract_title(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract page title."""
        title_tag = soup.find("title")
        return title_tag.string if title_tag else None

    def _extract_meta_description(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract meta description."""
        meta_tag = soup.find("meta", attrs={"name": "description"})
        return meta_tag.get("content") if meta_tag else None

    def _extract_h1_tags(self, soup: BeautifulSoup) -> List[str]:
        """Extract all H1 tags."""
        h1_tags = soup.find_all("h1")
        return [tag.get_text(strip=True) for tag in h1_tags]

    def _calculate_keyword_density(self, soup: BeautifulSoup, keywords: List[str]) -> Dict[str, float]:
        """Calculate keyword density for target keywords."""
        text = soup.get_text().lower()
        word_count = len(text.split())

        if word_count == 0:
            return {}

        density = {}
        for keyword in keywords:
            keyword_lower = keyword.lower()
            count = text.count(keyword_lower)
            density[keyword] = (count / word_count) * 100

        return density

    def _count_internal_links(self, soup: BeautifulSoup, base_url: str) -> int:
        """Count internal links."""
        domain = self._extract_domain(base_url)
        internal_count = 0

        for link in soup.find_all("a", href=True):
            href = link["href"].lower()
            if domain in href or href.startswith("/"):
                internal_count += 1

        return internal_count

    def _count_external_links(self, soup: BeautifulSoup) -> int:
        """Count external links."""
        external_count = 0

        for link in soup.find_all("a", href=True):
            href = link["href"].lower()
            if href.startswith("http") and not href.startswith("javascript"):
                external_count += 1

        return external_count

    def _analyze_images(self, soup: BeautifulSoup) -> Dict[str, int]:
        """Analyze images and alt text."""
        images = soup.find_all("img")
        total = len(images)
        with_alt = sum(1 for img in images if img.get("alt"))

        return {"total": total, "with_alt": with_alt}

    def _calculate_readability_score(self, soup: BeautifulSoup) -> float:
        """Calculate readability score (simplified)."""
        text = soup.get_text()
        sentences = len(re.split(r"[.!?]+", text))
        words = len(text.split())

        if sentences == 0 or words == 0:
            return 0.0

        avg_words_per_sentence = words / sentences
        avg_word_length = sum(len(word) for word in text.split()) / words

        # Flesch Reading Ease approximation
        score = 206.835 - 1.015 * avg_words_per_sentence - 84.6 * (avg_word_length / 5)
        return max(0.0, min(100.0, score))

    def _check_schema_markup(self, soup: BeautifulSoup) -> bool:
        """Check if schema markup is present."""
        schema_tags = soup.find_all("script", attrs={"type": "application/ld+json"})
        return len(schema_tags) > 0

    def _extract_domain(self, url: str) -> str:
        """Extract domain from URL."""
        return url.split("//")[-1].split("/")[0]

    def _generate_recommendations(
        self,
        title: Optional[str],
        meta_description: Optional[str],
        h1_tags: List[str],
        keyword_density: Dict[str, float],
        internal_links: int,
        external_links: int,
        images_info: Dict[str, int],
        readability_score: float,
        page_speed_score: float,
        schema_markup: bool,
    ) -> tuple[List[OnPageSEORecommendation], List[str]]:
        """Generate recommendations based on analysis."""
        issues = []
        recommendations = []

        # Title tag checks
        if not title:
            issues.append(OnPageSEORecommendation(
                issue=OnPageSEOIssue.MISSING_TITLE,
                severity="critical",
                recommended_value="Add a descriptive title tag (50-60 characters)",
                implementation_guidance="Include primary keyword and brand name",
                estimated_impact="High - Title is crucial for rankings"
            ))
            recommendations.append("Add a descriptive title tag with target keyword")
        elif len(title) < 30 or len(title) > 60:
            recommendations.append(f"Optimize title length (current: {len(title)} chars, recommended: 50-60)")

        # Meta description checks
        if not meta_description:
            issues.append(OnPageSEORecommendation(
                issue=OnPageSEOIssue.MISSING_META_DESCRIPTION,
                severity="high",
                recommended_value="Add a meta description (150-160 characters)",
                implementation_guidance="Include target keyword and call-to-action",
                estimated_impact="Medium - Affects CTR from search results"
            ))
            recommendations.append("Add a meta description with target keyword")
        elif len(meta_description) < 120 or len(meta_description) > 160:
            recommendations.append(f"Optimize meta description length (current: {len(meta_description)} chars)")

        # H1 tag checks
        if not h1_tags:
            issues.append(OnPageSEORecommendation(
                issue=OnPageSEOIssue.MISSING_H1,
                severity="high",
                recommended_value="Add an H1 tag with target keyword",
                implementation_guidance="Use only one H1 tag per page",
                estimated_impact="High - H1 is important for SEO"
            ))
            recommendations.append("Add an H1 tag with target keyword")
        elif len(h1_tags) > 1:
            issues.append(OnPageSEORecommendation(
                issue=OnPageSEOIssue.MULTIPLE_H1,
                severity="medium",
                current_value=f"{len(h1_tags)} H1 tags found",
                recommended_value="Use only one H1 tag",
                implementation_guidance="Convert extra H1 tags to H2 or H3",
                estimated_impact="Medium - Multiple H1s can confuse search engines"
            ))
            recommendations.append("Use only one H1 tag per page")

        # Image alt text checks
        if images_info["total"] > 0 and images_info["with_alt"] < images_info["total"]:
            missing_alt = images_info["total"] - images_info["with_alt"]
            issues.append(OnPageSEORecommendation(
                issue=OnPageSEOIssue.MISSING_ALT_TEXT,
                severity="medium",
                current_value=f"{missing_alt} images missing alt text",
                recommended_value="Add descriptive alt text to all images",
                implementation_guidance="Include target keywords naturally in alt text",
                estimated_impact="Medium - Improves accessibility and image search"
            ))
            recommendations.append(f"Add alt text to {missing_alt} images")

        # Keyword density checks
        if keyword_density:
            low_density_keywords = [k for k, d in keyword_density.items() if d < 0.5]
            if low_density_keywords:
                issues.append(OnPageSEORecommendation(
                    issue=OnPageSEOIssue.POOR_KEYWORD_DENSITY,
                    severity="medium",
                    current_value=f"Keywords: {', '.join(low_density_keywords)}",
                    recommended_value="Increase keyword density to 0.5-2%",
                    implementation_guidance="Naturally incorporate keywords in content",
                    estimated_impact="Medium - Helps search engines understand page topic"
                ))
                recommendations.append("Increase keyword density for target keywords")

        # Internal links check
        if internal_links < 3:
            issues.append(OnPageSEORecommendation(
                issue=OnPageSEOIssue.MISSING_INTERNAL_LINKS,
                severity="medium",
                current_value=f"{internal_links} internal links",
                recommended_value="Add 3-5 internal links",
                implementation_guidance="Link to relevant pages with descriptive anchor text",
                estimated_impact="Medium - Improves site structure and link equity"
            ))
            recommendations.append("Add more internal links to relevant pages")

        # Readability check
        if readability_score < 60:
            issues.append(OnPageSEORecommendation(
                issue=OnPageSEOIssue.POOR_READABILITY,
                severity="medium",
                current_value=f"Readability score: {readability_score:.1f}",
                recommended_value="Improve readability to 60+",
                implementation_guidance="Use shorter sentences, simpler words, and better formatting",
                estimated_impact="Medium - Improves user engagement"
            ))
            recommendations.append("Improve content readability")

        # Schema markup check
        if not schema_markup:
            issues.append(OnPageSEORecommendation(
                issue=OnPageSEOIssue.MISSING_SCHEMA_MARKUP,
                severity="low",
                recommended_value="Add schema markup (JSON-LD)",
                implementation_guidance="Use schema.org markup for your content type",
                estimated_impact="Low - Helps search engines understand content"
            ))
            recommendations.append("Add schema markup to enhance search appearance")

        # Page speed check
        if page_speed_score < 50:
            issues.append(OnPageSEORecommendation(
                issue=OnPageSEOIssue.SLOW_PAGE_SPEED,
                severity="high",
                current_value=f"Page speed score: {page_speed_score:.1f}",
                recommended_value="Improve page speed to 50+",
                implementation_guidance="Optimize images, enable caching, minimize CSS/JS",
                estimated_impact="High - Page speed is a ranking factor"
            ))
            recommendations.append("Improve page speed and Core Web Vitals")

        return issues, recommendations

    def _calculate_overall_score(
        self,
        title: Optional[str],
        meta_description: Optional[str],
        h1_tags: List[str],
        keyword_density: Dict[str, float],
        internal_links: int,
        external_links: int,
        images_info: Dict[str, int],
        readability_score: float,
        page_speed_score: float,
        schema_markup: bool,
    ) -> float:
        """Calculate overall on-page SEO score."""
        scores = {}

        # Title (20 points)
        if title and 30 <= len(title) <= 60:
            scores["title"] = 20
        elif title:
            scores["title"] = 10
        else:
            scores["title"] = 0

        # Meta description (15 points)
        if meta_description and 120 <= len(meta_description) <= 160:
            scores["meta"] = 15
        elif meta_description:
            scores["meta"] = 8
        else:
            scores["meta"] = 0

        # H1 tags (15 points)
        if len(h1_tags) == 1:
            scores["h1"] = 15
        elif len(h1_tags) > 1:
            scores["h1"] = 5
        else:
            scores["h1"] = 0

        # Keyword density (10 points)
        good_density = sum(1 for d in keyword_density.values() if 0.5 <= d <= 2.5)
        scores["keywords"] = min(10, good_density * 3)

        # Internal links (10 points)
        scores["internal_links"] = min(10, internal_links * 2)

        # Images (10 points)
        if images_info["total"] > 0:
            alt_ratio = images_info["with_alt"] / images_info["total"]
            scores["images"] = alt_ratio * 10
        else:
            scores["images"] = 5

        # Readability (10 points)
        scores["readability"] = (readability_score / 100) * 10

        # Page speed (10 points)
        scores["speed"] = (page_speed_score / 100) * 10

        # Schema markup (5 points)
        scores["schema"] = 5 if schema_markup else 0

        return sum(scores.values())

    def _create_empty_result(self, url: str) -> OnPageSEOAnalysisResult:
        """Create an empty result when analysis fails."""
        return OnPageSEOAnalysisResult(
            url=url,
            readability_score=0.0,
            page_speed_score=0.0,
            overall_score=0.0,
        )
