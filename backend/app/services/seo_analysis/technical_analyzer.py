"""Technical SEO auditor."""
import logging
import ssl
from typing import Any, Dict, List, Optional
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import httpx

from app.schemas.seo_analysis import (
    TechnicalSEOAuditResult,
    TechnicalSEORecommendation,
    TechnicalSEOIssue,
)
from .base_analyzer import BaseAnalyzer

logger = logging.getLogger(__name__)


class TechnicalAnalyzer(BaseAnalyzer):
    """Analyzer for technical SEO factors."""

    async def analyze(self, domain: str, **kwargs) -> TechnicalSEOAuditResult:
        """Perform technical SEO audit.

        Args:
            domain: Domain to audit
            **kwargs: Additional arguments

        Returns:
            Technical SEO audit result
        """
        # Ensure domain has protocol
        if not domain.startswith("http"):
            domain = f"https://{domain}"

        base_url = domain.rstrip("/")

        # Check various technical factors
        has_sitemap = await self._check_sitemap(base_url)
        has_robots_txt = await self._check_robots_txt(base_url)
        is_mobile_friendly = await self._check_mobile_friendly(base_url)
        core_web_vitals_score = kwargs.get("core_web_vitals_score", 75.0)
        ssl_configured = await self._check_ssl(base_url)
        crawl_errors_count = kwargs.get("crawl_errors_count", 0)
        indexation_coverage = kwargs.get("indexation_coverage", 85.0)

        # Fetch main page to check for issues
        html_content = await self.fetch_url(base_url)
        broken_links_count = 0
        duplicate_content_pages = 0
        missing_canonical_count = 0

        if html_content:
            soup = BeautifulSoup(html_content, "html.parser")
            broken_links_count = await self._check_broken_links(soup, base_url)
            duplicate_content_pages = self._check_duplicate_content(soup)
            missing_canonical_count = self._check_missing_canonical(soup)

        # Generate recommendations
        issues, recommendations = self._generate_recommendations(
            has_sitemap, has_robots_txt, is_mobile_friendly,
            core_web_vitals_score, ssl_configured, crawl_errors_count,
            indexation_coverage, broken_links_count, duplicate_content_pages,
            missing_canonical_count
        )

        # Calculate overall score
        overall_score = self._calculate_overall_score(
            has_sitemap, has_robots_txt, is_mobile_friendly,
            core_web_vitals_score, ssl_configured, crawl_errors_count,
            indexation_coverage, broken_links_count, duplicate_content_pages,
            missing_canonical_count
        )

        return TechnicalSEOAuditResult(
            domain=domain,
            has_sitemap=has_sitemap,
            has_robots_txt=has_robots_txt,
            is_mobile_friendly=is_mobile_friendly,
            core_web_vitals_score=core_web_vitals_score,
            broken_links_count=broken_links_count,
            duplicate_content_pages=duplicate_content_pages,
            missing_canonical_count=missing_canonical_count,
            ssl_configured=ssl_configured,
            crawl_errors_count=crawl_errors_count,
            indexation_coverage=indexation_coverage,
            issues=issues,
            overall_score=overall_score,
            recommendations=recommendations,
        )

    async def _check_sitemap(self, base_url: str) -> bool:
        """Check if sitemap.xml exists."""
        try:
            sitemap_url = f"{base_url}/sitemap.xml"
            response = await self.client.head(sitemap_url, follow_redirects=True)
            return response.status_code == 200
        except Exception as e:
            logger.debug(f"Sitemap check failed: {str(e)}")
            return False

    async def _check_robots_txt(self, base_url: str) -> bool:
        """Check if robots.txt exists."""
        try:
            robots_url = f"{base_url}/robots.txt"
            response = await self.client.head(robots_url, follow_redirects=True)
            return response.status_code == 200
        except Exception as e:
            logger.debug(f"Robots.txt check failed: {str(e)}")
            return False

    async def _check_mobile_friendly(self, base_url: str) -> bool:
        """Check if site is mobile friendly (simplified check)."""
        try:
            html_content = await self.fetch_url(base_url)
            if not html_content:
                return False

            soup = BeautifulSoup(html_content, "html.parser")
            viewport = soup.find("meta", attrs={"name": "viewport"})
            return viewport is not None
        except Exception as e:
            logger.debug(f"Mobile friendly check failed: {str(e)}")
            return False

    async def _check_ssl(self, base_url: str) -> bool:
        """Check if SSL is configured."""
        try:
            parsed_url = urlparse(base_url)
            if parsed_url.scheme != "https":
                return False

            # Try to connect with SSL
            response = await self.client.get(base_url, follow_redirects=True)
            return response.status_code < 400
        except Exception as e:
            logger.debug(f"SSL check failed: {str(e)}")
            return False

    async def _check_broken_links(self, soup: BeautifulSoup, base_url: str) -> int:
        """Check for broken links (sample check)."""
        broken_count = 0
        links = soup.find_all("a", href=True)

        # Check first 10 links to avoid timeout
        for link in links[:10]:
            href = link["href"]
            if href.startswith("http"):
                try:
                    response = await self.client.head(href, follow_redirects=True, timeout=5)
                    if response.status_code >= 400:
                        broken_count += 1
                except Exception:
                    broken_count += 1

        # Estimate total broken links
        if len(links) > 10:
            broken_count = int((broken_count / 10) * len(links))

        return broken_count

    def _check_duplicate_content(self, soup: BeautifulSoup) -> int:
        """Check for duplicate content indicators."""
        # Check for multiple canonical tags
        canonical_tags = soup.find_all("link", attrs={"rel": "canonical"})
        if len(canonical_tags) > 1:
            return 1

        # Check for meta robots noindex
        noindex = soup.find("meta", attrs={"name": "robots", "content": "noindex"})
        if noindex:
            return 1

        return 0

    def _check_missing_canonical(self, soup: BeautifulSoup) -> int:
        """Check for missing canonical tags."""
        canonical = soup.find("link", attrs={"rel": "canonical"})
        return 0 if canonical else 1

    def _generate_recommendations(
        self,
        has_sitemap: bool,
        has_robots_txt: bool,
        is_mobile_friendly: bool,
        core_web_vitals_score: float,
        ssl_configured: bool,
        crawl_errors_count: int,
        indexation_coverage: float,
        broken_links_count: int,
        duplicate_content_pages: int,
        missing_canonical_count: int,
    ) -> tuple[List[TechnicalSEORecommendation], List[str]]:
        """Generate technical SEO recommendations."""
        issues = []
        recommendations = []

        # Sitemap check
        if not has_sitemap:
            issues.append(TechnicalSEORecommendation(
                issue=TechnicalSEOIssue.MISSING_SITEMAP,
                severity="high",
                description="Sitemap.xml not found",
                fix_guidance="Create and submit sitemap.xml to search engines",
                estimated_impact="High - Helps search engines discover all pages"
            ))
            recommendations.append("Create and submit sitemap.xml")

        # Robots.txt check
        if not has_robots_txt:
            issues.append(TechnicalSEORecommendation(
                issue=TechnicalSEOIssue.MISSING_ROBOTS_TXT,
                severity="medium",
                description="Robots.txt not found",
                fix_guidance="Create robots.txt to control crawler access",
                estimated_impact="Medium - Helps manage crawler resources"
            ))
            recommendations.append("Create robots.txt file")

        # Mobile friendly check
        if not is_mobile_friendly:
            issues.append(TechnicalSEORecommendation(
                issue=TechnicalSEOIssue.NOT_MOBILE_FRIENDLY,
                severity="critical",
                description="Site is not mobile friendly",
                fix_guidance="Add viewport meta tag and ensure responsive design",
                estimated_impact="Critical - Mobile-first indexing is standard"
            ))
            recommendations.append("Ensure site is mobile friendly")

        # Core Web Vitals check
        if core_web_vitals_score < 50:
            issues.append(TechnicalSEORecommendation(
                issue=TechnicalSEOIssue.SLOW_CORE_WEB_VITALS,
                severity="high",
                description=f"Core Web Vitals score: {core_web_vitals_score:.1f}",
                fix_guidance="Optimize LCP, FID, and CLS metrics",
                estimated_impact="High - Core Web Vitals are ranking factors"
            ))
            recommendations.append("Improve Core Web Vitals")

        # SSL check
        if not ssl_configured:
            issues.append(TechnicalSEORecommendation(
                issue=TechnicalSEOIssue.SSL_NOT_CONFIGURED,
                severity="critical",
                description="SSL/HTTPS not configured",
                fix_guidance="Install SSL certificate and redirect HTTP to HTTPS",
                estimated_impact="Critical - HTTPS is required for modern web"
            ))
            recommendations.append("Configure SSL/HTTPS")

        # Broken links check
        if broken_links_count > 0:
            issues.append(TechnicalSEORecommendation(
                issue=TechnicalSEOIssue.BROKEN_LINKS,
                severity="medium",
                description=f"{broken_links_count} broken links found",
                fix_guidance="Fix or remove broken links",
                estimated_impact="Medium - Broken links hurt user experience"
            ))
            recommendations.append(f"Fix {broken_links_count} broken links")

        # Duplicate content check
        if duplicate_content_pages > 0:
            issues.append(TechnicalSEORecommendation(
                issue=TechnicalSEOIssue.DUPLICATE_CONTENT,
                severity="high",
                description=f"{duplicate_content_pages} duplicate content issues",
                fix_guidance="Use canonical tags or consolidate duplicate pages",
                estimated_impact="High - Duplicate content dilutes ranking power"
            ))
            recommendations.append("Resolve duplicate content issues")

        # Missing canonical check
        if missing_canonical_count > 0:
            issues.append(TechnicalSEORecommendation(
                issue=TechnicalSEOIssue.MISSING_CANONICAL,
                severity="medium",
                description="Missing canonical tags",
                fix_guidance="Add canonical tags to all pages",
                estimated_impact="Medium - Helps prevent duplicate content issues"
            ))
            recommendations.append("Add canonical tags to pages")

        # Crawl errors check
        if crawl_errors_count > 0:
            issues.append(TechnicalSEORecommendation(
                issue=TechnicalSEOIssue.CRAWL_ERRORS,
                severity="high",
                description=f"{crawl_errors_count} crawl errors detected",
                fix_guidance="Fix server errors and ensure pages are accessible",
                estimated_impact="High - Crawl errors prevent indexation"
            ))
            recommendations.append(f"Fix {crawl_errors_count} crawl errors")

        # Indexation check
        if indexation_coverage < 80:
            issues.append(TechnicalSEORecommendation(
                issue=TechnicalSEOIssue.INDEXATION_ISSUES,
                severity="high",
                description=f"Indexation coverage: {indexation_coverage:.1f}%",
                fix_guidance="Check Search Console for indexation issues",
                estimated_impact="High - Low indexation means fewer pages ranking"
            ))
            recommendations.append("Improve indexation coverage")

        return issues, recommendations

    def _calculate_overall_score(
        self,
        has_sitemap: bool,
        has_robots_txt: bool,
        is_mobile_friendly: bool,
        core_web_vitals_score: float,
        ssl_configured: bool,
        crawl_errors_count: int,
        indexation_coverage: float,
        broken_links_count: int,
        duplicate_content_pages: int,
        missing_canonical_count: int,
    ) -> float:
        """Calculate overall technical SEO score."""
        scores = {}

        # Sitemap (10 points)
        scores["sitemap"] = 10 if has_sitemap else 0

        # Robots.txt (10 points)
        scores["robots"] = 10 if has_robots_txt else 5

        # Mobile friendly (15 points)
        scores["mobile"] = 15 if is_mobile_friendly else 0

        # Core Web Vitals (15 points)
        scores["cwv"] = (core_web_vitals_score / 100) * 15

        # SSL (15 points)
        scores["ssl"] = 15 if ssl_configured else 0

        # Broken links (10 points)
        scores["broken_links"] = max(0, 10 - (broken_links_count * 2))

        # Duplicate content (10 points)
        scores["duplicate"] = 10 if duplicate_content_pages == 0 else 5

        # Canonical tags (10 points)
        scores["canonical"] = 10 if missing_canonical_count == 0 else 5

        # Crawl errors (5 points)
        scores["crawl"] = max(0, 5 - (crawl_errors_count * 1))

        # Indexation (5 points)
        scores["indexation"] = (indexation_coverage / 100) * 5

        total = sum(scores.values())
        return min(100.0, max(0.0, total))
