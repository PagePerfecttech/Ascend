"""Unit tests for link building automation services."""

import pytest
from datetime import datetime, timedelta
from typing import Dict, Any, List

from app.services.link_building import (
    BacklinkOpportunityDiscovery,
    LinkQualityAssessment,
    OutreachMessageGenerator,
    CompetitorBacklinkAnalyzer,
    LinkLossDetection,
    LinkTrackingMonitor,
    LinkPortfolioManager,
    LinkStrategyRecommender,
)


class TestBacklinkOpportunityDiscovery:
    """Tests for backlink opportunity discovery service."""

    @pytest.fixture
    def discovery_service(self):
        """Create discovery service instance."""
        return BacklinkOpportunityDiscovery()

    @pytest.mark.asyncio
    async def test_discover_opportunities_returns_list(self, discovery_service):
        """Test that discover_opportunities returns a list of opportunities."""
        opportunities = await discovery_service.discover_opportunities(
            domain="example.com",
            target_keywords=["seo", "marketing"],
            competitor_domains=["competitor1.com", "competitor2.com"],
        )

        assert isinstance(opportunities, list)
        assert len(opportunities) > 0

    @pytest.mark.asyncio
    async def test_discover_opportunities_includes_all_types(self, discovery_service):
        """Test that all opportunity types are discovered."""
        opportunities = await discovery_service.discover_opportunities(
            domain="example.com",
            target_keywords=["seo"],
            competitor_domains=["competitor.com"],
        )

        opportunity_types = {opp.get("type") for opp in opportunities}
        expected_types = {
            "competitor_backlink",
            "broken_link",
            "resource_page",
            "guest_post",
            "directory_submission",
            "industry_partnership",
            "press_release",
        }

        # At least most of the opportunity types should be present
        assert len(opportunity_types.intersection(expected_types)) >= 5

    @pytest.mark.asyncio
    async def test_discover_opportunities_with_unlinked_mentions(self, discovery_service):
        """Test discovering opportunities from unlinked mentions."""
        unlinked_mentions = [
            {
                "source_url": "https://blog.example.com/article",
                "mention_text": "Our brand is mentioned here",
            }
        ]

        opportunities = await discovery_service.discover_opportunities(
            domain="example.com",
            target_keywords=["seo"],
            competitor_domains=["competitor.com"],
            unlinked_mentions=unlinked_mentions,
        )

        mention_opportunities = [o for o in opportunities if o.get("type") == "unlinked_mention"]
        assert len(mention_opportunities) > 0

    @pytest.mark.asyncio
    async def test_opportunities_sorted_by_priority(self, discovery_service):
        """Test that opportunities are sorted by priority and value."""
        opportunities = await discovery_service.discover_opportunities(
            domain="example.com",
            target_keywords=["seo"],
            competitor_domains=["competitor.com"],
        )

        # Check that opportunities are sorted
        for i in range(len(opportunities) - 1):
            current_priority = opportunities[i].get("priority", "low")
            next_priority = opportunities[i + 1].get("priority", "low")

            priority_map = {"high": 3, "medium": 2, "low": 1}
            assert priority_map.get(current_priority, 0) >= priority_map.get(next_priority, 0)


class TestLinkQualityAssessment:
    """Tests for link quality assessment service."""

    @pytest.fixture
    def quality_service(self):
        """Create quality assessment service instance."""
        return LinkQualityAssessment()

    @pytest.mark.asyncio
    async def test_assess_link_quality_returns_score(self, quality_service):
        """Test that assess_link_quality returns a quality score."""
        backlink_data = {
            "domain_authority": 50,
            "page_authority": 40,
            "relevance_score": 75,
            "link_type": "dofollow",
            "anchor_text": "seo services",
            "estimated_traffic": 100,
        }

        assessment = await quality_service.assess_link_quality(backlink_data)

        assert "quality_score" in assessment
        assert 0 <= assessment["quality_score"] <= 100

    @pytest.mark.asyncio
    async def test_assess_link_quality_determines_tier(self, quality_service):
        """Test that quality tier is determined correctly."""
        high_quality_backlink = {
            "domain_authority": 80,
            "page_authority": 70,
            "relevance_score": 90,
            "link_type": "dofollow",
            "anchor_text": "seo",
            "estimated_traffic": 500,
        }

        assessment = await quality_service.assess_link_quality(high_quality_backlink)

        assert assessment["quality_tier"] in ["excellent", "good", "fair", "poor", "very_poor"]
        assert assessment["quality_score"] >= 70

    @pytest.mark.asyncio
    async def test_assess_link_quality_identifies_risks(self, quality_service):
        """Test that risk factors are identified."""
        risky_backlink = {
            "domain_authority": 10,
            "page_authority": 5,
            "relevance_score": 20,
            "link_type": "nofollow",
            "anchor_text": "click here",
            "source_quality": "low",
        }

        assessment = await quality_service.assess_link_quality(risky_backlink)

        assert "risk_factors" in assessment
        assert len(assessment["risk_factors"]) > 0

    @pytest.mark.asyncio
    async def test_assess_opportunity_quality(self, quality_service):
        """Test opportunity quality assessment."""
        opportunity = {
            "estimated_value": 75,
            "difficulty": "medium",
            "priority": "high",
        }
        domain_context = {"target_keywords": ["seo"]}

        assessment = await quality_service.assess_opportunity_quality(
            opportunity, domain_context
        )

        assert "opportunity_score" in assessment
        assert "feasibility" in assessment
        assert "roi_estimate" in assessment

    @pytest.mark.asyncio
    async def test_batch_assess_links(self, quality_service):
        """Test batch assessment of multiple links."""
        backlinks = [
            {
                "domain_authority": 50,
                "page_authority": 40,
                "relevance_score": 75,
                "link_type": "dofollow",
            },
            {
                "domain_authority": 30,
                "page_authority": 25,
                "relevance_score": 50,
                "link_type": "nofollow",
            },
        ]

        assessments = await quality_service.batch_assess_links(backlinks)

        assert len(assessments) == 2
        assert all("assessment" in a for a in assessments)


class TestOutreachMessageGenerator:
    """Tests for outreach message generation service."""

    @pytest.fixture
    def generator_service(self):
        """Create outreach message generator instance."""
        return OutreachMessageGenerator()

    @pytest.mark.asyncio
    async def test_generate_outreach_message_returns_subject_and_body(self, generator_service):
        """Test that outreach message includes subject and body."""
        message = await generator_service.generate_outreach_message(
            opportunity_type="competitor_backlink",
            opportunity_data={
                "domain": "example.com",
                "source_topic": "SEO tips",
                "competitor_domain": "competitor.com",
                "topic_area": "link building",
                "our_topic": "link building guide",
            },
            sender_info={
                "name": "John Doe",
                "company": "SEO Company",
                "email": "john@seo.com",
            },
            recipient_info={"name": "Jane Smith"},
        )

        assert "subject" in message
        assert "body" in message
        assert len(message["subject"]) > 0
        assert len(message["body"]) > 0

    @pytest.mark.asyncio
    async def test_generate_outreach_message_personalizes(self, generator_service):
        """Test that outreach messages are personalized."""
        message = await generator_service.generate_outreach_message(
            opportunity_type="unlinked_mention",
            opportunity_data={
                "brand_name": "My Brand",
                "article_topic": "SEO Guide",
                "mention_context": "brand mention",
                "our_url": "https://example.com",
            },
            sender_info={
                "name": "John Doe",
                "company": "My Company",
                "email": "john@example.com",
            },
            recipient_info={"name": "Jane Smith"},
        )

        assert "Jane Smith" in message["body"]
        assert "My Brand" in message["body"]

    @pytest.mark.asyncio
    async def test_generate_batch_outreach_messages(self, generator_service):
        """Test batch generation of outreach messages."""
        opportunities = [
            {
                "type": "competitor_backlink",
                "domain": "example.com",
                "source_topic": "SEO",
                "competitor_domain": "competitor.com",
                "topic_area": "link building",
                "our_topic": "link building",
                "recipient_info": {"name": "John"},
            },
            {
                "type": "broken_link",
                "domain": "example.com",
                "source_topic": "SEO",
                "section_name": "Resources",
                "our_url": "https://example.com",
                "recipient_info": {"name": "Jane"},
            },
        ]

        messages = await generator_service.generate_batch_outreach_messages(
            opportunities,
            sender_info={
                "name": "Sender",
                "company": "Company",
                "email": "sender@example.com",
            },
        )

        assert len(messages) == 2
        assert all("subject" in m and "body" in m for m in messages)

    @pytest.mark.asyncio
    async def test_personalize_message(self, generator_service):
        """Test message personalization."""
        base_message = {
            "subject": "Link Opportunity",
            "body": "Hi there, I have a link opportunity for you.",
            "recipient_name": "John",
            "sender_name": "Jane",
            "topic": "SEO",
        }

        personalized = await generator_service.personalize_message(
            base_message,
            personalization_data={
                "recipient_recent_content": "SEO Best Practices",
                "shared_interests": ["SEO", "content marketing"],
                "mutual_connections": ["John Smith"],
            },
        )

        assert "personalization_level" in personalized
        assert personalized["personalization_level"] == "high"


class TestCompetitorBacklinkAnalyzer:
    """Tests for competitor backlink analysis service."""

    @pytest.fixture
    def analyzer_service(self):
        """Create competitor backlink analyzer instance."""
        return CompetitorBacklinkAnalyzer()

    @pytest.mark.asyncio
    async def test_analyze_competitor_backlinks(self, analyzer_service):
        """Test competitor backlink analysis."""
        analysis = await analyzer_service.analyze_competitor_backlinks(
            competitor_domain="competitor.com",
            our_domain="example.com",
            target_keywords=["seo", "marketing"],
        )

        assert "competitor_domain" in analysis
        assert "our_domain" in analysis
        assert "competitor_backlink_count" in analysis
        assert "our_backlink_count" in analysis
        assert "missing_backlinks_count" in analysis

    @pytest.mark.asyncio
    async def test_analyze_competitor_backlinks_identifies_opportunities(self, analyzer_service):
        """Test that competitor analysis identifies opportunities."""
        analysis = await analyzer_service.analyze_competitor_backlinks(
            competitor_domain="competitor.com",
            our_domain="example.com",
            target_keywords=["seo"],
        )

        assert "opportunities" in analysis
        assert isinstance(analysis["opportunities"], list)

    @pytest.mark.asyncio
    async def test_compare_multiple_competitors(self, analyzer_service):
        """Test comparison across multiple competitors."""
        comparison = await analyzer_service.compare_multiple_competitors(
            our_domain="example.com",
            competitor_domains=["competitor1.com", "competitor2.com"],
            target_keywords=["seo"],
        )

        assert "competitors_analyzed" in comparison
        assert comparison["competitors_analyzed"] == 2
        assert "individual_analyses" in comparison
        assert len(comparison["individual_analyses"]) == 2

    @pytest.mark.asyncio
    async def test_identify_link_gaps(self, analyzer_service):
        """Test link gap identification."""
        gaps = await analyzer_service.identify_link_gaps(
            our_domain="example.com",
            competitor_domains=["competitor.com"],
        )

        assert "gap_sources_count" in gaps
        assert "gap_percentage" in gaps
        assert "priority_gaps" in gaps


class TestLinkLossDetection:
    """Tests for link loss detection service."""

    @pytest.fixture
    def detection_service(self):
        """Create link loss detection service instance."""
        return LinkLossDetection()

    @pytest.mark.asyncio
    async def test_detect_lost_links(self, detection_service):
        """Test detection of lost links."""
        current_backlinks = [
            {
                "source_url": "https://example1.com",
                "anchor_text": "seo",
                "domain_authority": 50,
            }
        ]
        previous_backlinks = [
            {
                "source_url": "https://example1.com",
                "anchor_text": "seo",
                "domain_authority": 50,
            },
            {
                "source_url": "https://example2.com",
                "anchor_text": "link",
                "domain_authority": 40,
                "discovered_at": (datetime.utcnow() - timedelta(days=30)).isoformat(),
            },
        ]

        detection = await detection_service.detect_lost_links(
            current_backlinks, previous_backlinks
        )

        assert "total_lost_links" in detection
        assert detection["total_lost_links"] == 1
        assert "lost_links" in detection

    @pytest.mark.asyncio
    async def test_detect_lost_links_categorizes_by_severity(self, detection_service):
        """Test that lost links are categorized by severity."""
        current_backlinks = []
        previous_backlinks = [
            {
                "source_url": "https://high-authority.com",
                "domain_authority": 80,
                "discovered_at": (datetime.utcnow() - timedelta(days=30)).isoformat(),
            },
            {
                "source_url": "https://low-authority.com",
                "domain_authority": 10,
                "discovered_at": (datetime.utcnow() - timedelta(days=30)).isoformat(),
            },
        ]

        detection = await detection_service.detect_lost_links(
            current_backlinks, previous_backlinks
        )

        assert "high_value_losses" in detection
        assert "medium_value_losses" in detection
        assert "low_value_losses" in detection

    @pytest.mark.asyncio
    async def test_monitor_link_health(self, detection_service):
        """Test link health monitoring."""
        backlinks = [
            {
                "source_url": "https://example1.com",
                "status": "active",
                "domain_authority": 50,
                "link_type": "dofollow",
            },
            {
                "source_url": "https://example2.com",
                "status": "active",
                "domain_authority": 30,
                "link_type": "nofollow",
            },
        ]

        health = await detection_service.monitor_link_health(backlinks, "goal-123")

        assert "health_metrics" in health
        assert "health_score" in health
        assert "health_status" in health

    @pytest.mark.asyncio
    async def test_predict_link_loss_risk(self, detection_service):
        """Test link loss risk prediction."""
        backlink = {
            "source_url": "https://example.com",
            "domain_authority": 30,
            "link_type": "nofollow",
            "discovered_at": (datetime.utcnow() - timedelta(days=10)).isoformat(),
        }

        risk = await detection_service.predict_link_loss_risk(backlink)

        assert "risk_score" in risk
        assert "risk_level" in risk
        assert "risk_factors" in risk


class TestLinkTrackingMonitor:
    """Tests for link tracking and monitoring service."""

    @pytest.fixture
    def tracking_service(self):
        """Create link tracking monitor instance."""
        return LinkTrackingMonitor()

    @pytest.mark.asyncio
    async def test_track_backlink_performance(self, tracking_service):
        """Test backlink performance tracking."""
        backlink_data = {
            "domain_authority": 50,
            "page_authority": 40,
            "estimated_traffic": 100,
            "link_type": "dofollow",
            "status": "active",
            "anchor_text": "seo",
            "source_url": "https://example.com",
        }

        tracking = await tracking_service.track_backlink_performance(
            "backlink-123", backlink_data
        )

        assert "backlink_id" in tracking
        assert "tracked_at" in tracking
        assert tracking["domain_authority"] == 50

    @pytest.mark.asyncio
    async def test_monitor_link_portfolio(self, tracking_service):
        """Test link portfolio monitoring."""
        backlinks = [
            {
                "domain_authority": 60,
                "page_authority": 50,
                "estimated_traffic": 200,
                "link_type": "dofollow",
                "status": "active",
            },
            {
                "domain_authority": 40,
                "page_authority": 30,
                "estimated_traffic": 100,
                "link_type": "nofollow",
                "status": "active",
            },
        ]

        monitoring = await tracking_service.monitor_link_portfolio("goal-123", backlinks)

        assert "total_backlinks" in monitoring
        assert monitoring["total_backlinks"] == 2
        assert "portfolio_metrics" in monitoring
        assert "portfolio_health" in monitoring

    @pytest.mark.asyncio
    async def test_track_link_acquisition_rate(self, tracking_service):
        """Test link acquisition rate tracking."""
        backlinks = [
            {
                "domain_authority": 50,
                "discovered_at": (datetime.utcnow() - timedelta(days=5)).isoformat(),
            },
            {
                "domain_authority": 40,
                "discovered_at": (datetime.utcnow() - timedelta(days=10)).isoformat(),
            },
        ]

        rate = await tracking_service.track_link_acquisition_rate(
            "goal-123", backlinks, time_period_days=30
        )

        assert "total_links_acquired" in rate
        assert "acquisition_rate_per_day" in rate
        assert "acquisition_rate_per_month" in rate

    @pytest.mark.asyncio
    async def test_track_link_source_diversity(self, tracking_service):
        """Test link source diversity tracking."""
        backlinks = [
            {"source_url": "https://blog1.com/article"},
            {"source_url": "https://blog2.com/article"},
            {"source_url": "https://news.com/article"},
            {"source_url": "https://directory.com/listing"},
        ]

        diversity = await tracking_service.track_link_source_diversity(backlinks)

        assert "total_unique_sources" in diversity
        assert "diversity_score" in diversity
        assert "diversity_level" in diversity


class TestLinkPortfolioManager:
    """Tests for link portfolio management service."""

    @pytest.fixture
    def portfolio_service(self):
        """Create link portfolio manager instance."""
        return LinkPortfolioManager()

    @pytest.mark.asyncio
    async def test_organize_link_portfolio(self, portfolio_service):
        """Test portfolio organization."""
        backlinks = [
            {
                "domain_authority": 70,
                "page_authority": 60,
                "relevance_score": 80,
                "link_type": "dofollow",
            },
            {
                "domain_authority": 40,
                "page_authority": 30,
                "relevance_score": 50,
                "link_type": "nofollow",
            },
        ]

        portfolio = await portfolio_service.organize_link_portfolio("goal-123", backlinks)

        assert "categories" in portfolio
        assert "high_authority" in portfolio["categories"]
        assert "medium_authority" in portfolio["categories"]
        assert "low_authority" in portfolio["categories"]

    @pytest.mark.asyncio
    async def test_create_link_building_strategy(self, portfolio_service):
        """Test link building strategy creation."""
        current_portfolio = {
            "total_backlinks": 20,
            "categories": {
                "high_authority": {"count": 5, "total_authority": 300},
                "medium_authority": {"count": 10, "total_authority": 300},
                "low_authority": {"count": 5, "total_authority": 50},
            },
        }
        target_metrics = {"target_domain_authority": 500}

        strategy = await portfolio_service.create_link_building_strategy(
            "goal-123", current_portfolio, target_metrics
        )

        assert "action_plan" in strategy
        assert len(strategy["action_plan"]) > 0

    @pytest.mark.asyncio
    async def test_prioritize_link_opportunities(self, portfolio_service):
        """Test opportunity prioritization."""
        opportunities = [
            {"estimated_value": 50, "priority": "low"},
            {"estimated_value": 80, "priority": "high"},
            {"estimated_value": 60, "priority": "medium"},
        ]
        portfolio_state = {"total_backlinks": 20}

        prioritized = await portfolio_service.prioritize_link_opportunities(
            opportunities, portfolio_state
        )

        assert len(prioritized) == 3
        assert prioritized[0]["estimated_value"] >= prioritized[1]["estimated_value"]

    @pytest.mark.asyncio
    async def test_track_portfolio_growth(self, portfolio_service):
        """Test portfolio growth tracking."""
        current_portfolio = {
            "total_backlinks": 30,
            "categories": {
                "high_authority": {"total_authority": 400},
                "medium_authority": {"total_authority": 300},
            },
        }
        historical_portfolios = [
            {
                "total_backlinks": 20,
                "categories": {
                    "high_authority": {"total_authority": 300},
                    "medium_authority": {"total_authority": 200},
                },
            }
        ]

        growth = await portfolio_service.track_portfolio_growth(
            "goal-123", current_portfolio, historical_portfolios
        )

        assert "growth_metrics" in growth
        assert growth["growth_metrics"]["backlink_growth"] == 10


class TestLinkStrategyRecommender:
    """Tests for link building strategy recommendation service."""

    @pytest.fixture
    def recommender_service(self):
        """Create link strategy recommender instance."""
        return LinkStrategyRecommender()

    @pytest.mark.asyncio
    async def test_recommend_link_building_strategy(self, recommender_service):
        """Test link building strategy recommendation."""
        current_portfolio = {
            "total_backlinks": 15,
            "categories": {
                "high_authority": {"count": 3},
                "medium_authority": {"count": 7},
                "low_authority": {"count": 5},
            },
        }
        competitor_analysis = {"average_competitor_backlinks": 50}

        recommendation = await recommender_service.recommend_link_building_strategy(
            goal_id="goal-123",
            current_portfolio=current_portfolio,
            target_keywords=["seo", "marketing"],
            competitor_analysis=competitor_analysis,
        )

        assert "strategy_type" in recommendation
        assert "recommendations" in recommendation
        assert "action_plan" in recommendation
        assert len(recommendation["recommendations"]) > 0

    @pytest.mark.asyncio
    async def test_recommend_opportunity_strategy(self, recommender_service):
        """Test opportunity pursuit strategy recommendation."""
        opportunities = [
            {"estimated_value": 80, "priority": "high"},
            {"estimated_value": 60, "priority": "medium"},
        ]
        portfolio_state = {"total_backlinks": 20}

        strategy = await recommender_service.recommend_opportunity_strategy(
            opportunities, portfolio_state
        )

        assert "prioritized_opportunities" in strategy
        assert "resource_allocation" in strategy
        assert "pursuit_timeline" in strategy

    @pytest.mark.asyncio
    async def test_recommend_content_strategy(self, recommender_service):
        """Test content strategy recommendation."""
        strategy = await recommender_service.recommend_content_strategy(
            target_keywords=["seo", "marketing"],
            competitor_content=[],
            current_content=[],
        )

        assert "content_gaps" in strategy
        assert "recommended_content" in strategy
        assert "content_calendar" in strategy

    @pytest.mark.asyncio
    async def test_recommend_outreach_strategy(self, recommender_service):
        """Test outreach strategy recommendation."""
        target_sources = [
            {"domain_authority": 60},
            {"domain_authority": 50},
        ]
        brand_profile = {"name": "My Brand"}

        strategy = await recommender_service.recommend_outreach_strategy(
            target_sources, brand_profile
        )

        assert "outreach_approach" in strategy
        assert "messaging_strategy" in strategy
        assert "outreach_timeline" in strategy

    @pytest.mark.asyncio
    async def test_recommend_link_velocity(self, recommender_service):
        """Test link velocity recommendation."""
        current_portfolio = {"total_backlinks": 20}
        target_metrics = {"target_backlinks": 50}

        velocity = await recommender_service.recommend_link_velocity(
            current_portfolio, target_metrics, time_horizon_months=12
        )

        assert "recommended_monthly_velocity" in velocity
        assert "velocity_profile" in velocity
        assert "risk_assessment" in velocity

    @pytest.mark.asyncio
    async def test_recommend_recovery_strategy(self, recommender_service):
        """Test recovery strategy recommendation."""
        lost_links = [
            {
                "source_url": "https://example.com",
                "domain_authority": 60,
            }
        ]
        current_portfolio = {"total_backlinks": 30}

        strategy = await recommender_service.recommend_recovery_strategy(
            lost_links, current_portfolio
        )

        assert "impact_analysis" in strategy
        assert "recovery_plan" in strategy
        assert "preventive_measures" in strategy


# Integration tests
class TestLinkBuildingIntegration:
    """Integration tests for link building services."""

    @pytest.mark.asyncio
    async def test_full_link_building_workflow(self):
        """Test complete link building workflow."""
        # Initialize services
        discovery = BacklinkOpportunityDiscovery()
        quality = LinkQualityAssessment()
        generator = OutreachMessageGenerator()
        tracking = LinkTrackingMonitor()

        # Discover opportunities
        opportunities = await discovery.discover_opportunities(
            domain="example.com",
            target_keywords=["seo"],
            competitor_domains=["competitor.com"],
        )

        assert len(opportunities) > 0

        # Assess quality of first opportunity
        if opportunities:
            opportunity = opportunities[0]
            assessment = await quality.assess_opportunity_quality(
                opportunity, {"target_keywords": ["seo"]}
            )
            assert "opportunity_score" in assessment

        # Generate outreach message
        if opportunities:
            message = await generator.generate_outreach_message(
                opportunity_type=opportunities[0].get("type", "competitor_backlink"),
                opportunity_data=opportunities[0],
                sender_info={
                    "name": "John",
                    "company": "Company",
                    "email": "john@example.com",
                },
            )
            assert "subject" in message

    @pytest.mark.asyncio
    async def test_competitor_analysis_to_strategy(self):
        """Test workflow from competitor analysis to strategy."""
        analyzer = CompetitorBacklinkAnalyzer()
        recommender = LinkStrategyRecommender()

        # Analyze competitor
        analysis = await analyzer.analyze_competitor_backlinks(
            competitor_domain="competitor.com",
            our_domain="example.com",
            target_keywords=["seo"],
        )

        # Create strategy based on analysis
        strategy = await recommender.recommend_link_building_strategy(
            goal_id="goal-123",
            current_portfolio={
                "total_backlinks": 20,
                "categories": {
                    "high_authority": {"count": 5},
                    "medium_authority": {"count": 10},
                    "low_authority": {"count": 5},
                },
            },
            target_keywords=["seo"],
            competitor_analysis={"average_competitor_backlinks": 50},
        )

        assert "strategy_type" in strategy
        assert "recommendations" in strategy
