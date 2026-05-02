"""Link building automation service."""

import logging
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from uuid import UUID

from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc

from app.models.backlink import Backlink
from app.models.link_opportunity import LinkOpportunity
from app.models.seo_goal import SEOGoal

logger = logging.getLogger(__name__)


class LinkBuildingService:
    """Service for link building automation and management."""

    def __init__(self, db: Session):
        """Initialize link building service.
        
        Args:
            db: Database session
        """
        self.db = db

    # ==================== Link Opportunity Management ====================

    def create_link_opportunity(
        self,
        goal_id: UUID,
        website_url: str,
        domain_authority: Optional[float] = None,
        page_authority: Optional[float] = None,
        spam_score: Optional[float] = None,
        relevance_score: Optional[float] = None,
        traffic_estimate: Optional[int] = None,
        contact_email: Optional[str] = None,
        contact_name: Optional[str] = None,
        notes: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> LinkOpportunity:
        """Create a new link opportunity.
        
        Args:
            goal_id: SEO goal ID
            website_url: URL of potential linking website
            domain_authority: Domain authority score
            page_authority: Page authority score
            spam_score: Spam score
            relevance_score: Relevance to niche
            traffic_estimate: Estimated monthly traffic
            contact_email: Contact email
            contact_name: Contact person name
            notes: Additional notes
            metadata: Additional metadata
            
        Returns:
            Created LinkOpportunity
        """
        opportunity = LinkOpportunity(
            goal_id=goal_id,
            website_url=website_url,
            domain_authority=domain_authority,
            page_authority=page_authority,
            spam_score=spam_score,
            relevance_score=relevance_score,
            traffic_estimate=traffic_estimate,
            contact_email=contact_email,
            contact_name=contact_name,
            notes=notes,
            metadata=metadata or {},
        )
        self.db.add(opportunity)
        self.db.commit()
        self.db.refresh(opportunity)
        logger.info(f"Created link opportunity: {opportunity.id}")
        return opportunity

    def get_link_opportunities(
        self,
        goal_id: UUID,
        status: Optional[str] = None,
        min_relevance: Optional[float] = None,
        min_domain_authority: Optional[float] = None,
        limit: int = 100,
    ) -> List[LinkOpportunity]:
        """Get link opportunities for a goal.
        
        Args:
            goal_id: SEO goal ID
            status: Filter by outreach status
            min_relevance: Minimum relevance score
            min_domain_authority: Minimum domain authority
            limit: Maximum number of results
            
        Returns:
            List of LinkOpportunity
        """
        query = self.db.query(LinkOpportunity).filter(
            LinkOpportunity.goal_id == goal_id
        )

        if status:
            query = query.filter(LinkOpportunity.outreach_status == status)

        if min_relevance is not None:
            query = query.filter(LinkOpportunity.relevance_score >= min_relevance)

        if min_domain_authority is not None:
            query = query.filter(LinkOpportunity.domain_authority >= min_domain_authority)

        return query.order_by(
            desc(LinkOpportunity.relevance_score)
        ).limit(limit).all()

    def update_link_opportunity(
        self,
        opportunity_id: UUID,
        **kwargs
    ) -> LinkOpportunity:
        """Update a link opportunity.
        
        Args:
            opportunity_id: Link opportunity ID
            **kwargs: Fields to update
            
        Returns:
            Updated LinkOpportunity
        """
        opportunity = self.db.query(LinkOpportunity).filter(
            LinkOpportunity.id == opportunity_id
        ).first()

        if not opportunity:
            raise ValueError(f"Link opportunity {opportunity_id} not found")

        for key, value in kwargs.items():
            if hasattr(opportunity, key):
                setattr(opportunity, key, value)

        self.db.commit()
        self.db.refresh(opportunity)
        logger.info(f"Updated link opportunity: {opportunity_id}")
        return opportunity

    # ==================== Backlink Discovery ====================

    def discover_backlinks(
        self,
        goal_id: UUID,
        backlinks_data: List[Dict[str, Any]],
    ) -> List[Backlink]:
        """Discover and store backlinks.
        
        Args:
            goal_id: SEO goal ID
            backlinks_data: List of backlink data
            
        Returns:
            List of created Backlink objects
        """
        created_backlinks = []

        for backlink_data in backlinks_data:
            # Check if backlink already exists
            existing = self.db.query(Backlink).filter(
                and_(
                    Backlink.goal_id == goal_id,
                    Backlink.source_url == backlink_data.get("source_url"),
                    Backlink.target_url == backlink_data.get("target_url"),
                )
            ).first()

            if existing:
                logger.debug(f"Backlink already exists: {existing.id}")
                continue

            backlink = Backlink(
                goal_id=goal_id,
                source_url=backlink_data.get("source_url"),
                target_url=backlink_data.get("target_url"),
                anchor_text=backlink_data.get("anchor_text"),
                domain_authority=backlink_data.get("domain_authority"),
                page_authority=backlink_data.get("page_authority"),
                link_type=backlink_data.get("link_type", "dofollow"),
                status="active",
                quality_score=self._calculate_quality_score(backlink_data),
            )
            self.db.add(backlink)
            created_backlinks.append(backlink)

        if created_backlinks:
            self.db.commit()
            logger.info(f"Discovered {len(created_backlinks)} new backlinks")

        return created_backlinks

    def get_backlinks(
        self,
        goal_id: UUID,
        status: Optional[str] = None,
        min_quality: Optional[float] = None,
        limit: int = 100,
    ) -> List[Backlink]:
        """Get backlinks for a goal.
        
        Args:
            goal_id: SEO goal ID
            status: Filter by status
            min_quality: Minimum quality score
            limit: Maximum number of results
            
        Returns:
            List of Backlink
        """
        query = self.db.query(Backlink).filter(Backlink.goal_id == goal_id)

        if status:
            query = query.filter(Backlink.status == status)

        if min_quality is not None:
            query = query.filter(Backlink.quality_score >= min_quality)

        return query.order_by(
            desc(Backlink.quality_score)
        ).limit(limit).all()

    # ==================== Link Quality Assessment ====================

    def assess_link_quality(self, backlink: Backlink) -> float:
        """Assess the quality of a backlink.
        
        Args:
            backlink: Backlink to assess
            
        Returns:
            Quality score (0-100)
        """
        score = self._calculate_quality_score({
            "domain_authority": backlink.domain_authority,
            "page_authority": backlink.page_authority,
            "link_type": backlink.link_type,
        })
        
        backlink.quality_score = score
        self.db.commit()
        return score

    def _calculate_quality_score(self, backlink_data: Dict[str, Any]) -> float:
        """Calculate quality score for a backlink.
        
        Args:
            backlink_data: Backlink data
            
        Returns:
            Quality score (0-100)
        """
        score = 0.0

        # Domain authority (40% weight)
        da = backlink_data.get("domain_authority", 0)
        if da:
            score += (da / 100) * 40

        # Page authority (30% weight)
        pa = backlink_data.get("page_authority", 0)
        if pa:
            score += (pa / 100) * 30

        # Link type (30% weight)
        link_type = backlink_data.get("link_type", "dofollow")
        if link_type == "dofollow":
            score += 30
        elif link_type == "nofollow":
            score += 10

        return min(score, 100)

    # ==================== Competitor Backlink Analysis ====================

    def analyze_competitor_backlinks(
        self,
        goal_id: UUID,
        competitor_backlinks: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Analyze competitor backlinks to find opportunities.
        
        Args:
            goal_id: SEO goal ID
            competitor_backlinks: List of competitor backlink data
            
        Returns:
            Analysis results
        """
        analysis = {
            "total_backlinks": len(competitor_backlinks),
            "average_domain_authority": 0,
            "average_page_authority": 0,
            "top_sources": [],
            "opportunities": [],
        }

        if not competitor_backlinks:
            return analysis

        # Calculate averages
        total_da = sum(b.get("domain_authority", 0) for b in competitor_backlinks)
        total_pa = sum(b.get("page_authority", 0) for b in competitor_backlinks)

        analysis["average_domain_authority"] = total_da / len(competitor_backlinks)
        analysis["average_page_authority"] = total_pa / len(competitor_backlinks)

        # Find top sources
        sorted_backlinks = sorted(
            competitor_backlinks,
            key=lambda x: x.get("domain_authority", 0),
            reverse=True
        )
        analysis["top_sources"] = sorted_backlinks[:10]

        # Find opportunities (high DA sources we don't have)
        our_sources = {b.source_url for b in self.get_backlinks(goal_id)}
        opportunities = [
            b for b in sorted_backlinks
            if b.get("source_url") not in our_sources
            and b.get("domain_authority", 0) >= analysis["average_domain_authority"]
        ]
        analysis["opportunities"] = opportunities[:20]

        logger.info(f"Analyzed {len(competitor_backlinks)} competitor backlinks")
        return analysis

    # ==================== Link Loss Detection ====================

    def detect_link_loss(self, goal_id: UUID) -> List[Backlink]:
        """Detect lost backlinks.
        
        Args:
            goal_id: SEO goal ID
            
        Returns:
            List of lost backlinks
        """
        # Get active backlinks older than 30 days
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        
        lost_backlinks = self.db.query(Backlink).filter(
            and_(
                Backlink.goal_id == goal_id,
                Backlink.status == "active",
                Backlink.discovered_at < thirty_days_ago,
            )
        ).all()

        # Mark as lost (in real implementation, would verify via API)
        for backlink in lost_backlinks:
            backlink.status = "lost"
            backlink.lost_at = datetime.utcnow()

        if lost_backlinks:
            self.db.commit()
            logger.info(f"Detected {len(lost_backlinks)} lost backlinks")

        return lost_backlinks

    # ==================== Link Tracking & Monitoring ====================

    def get_link_portfolio(self, goal_id: UUID) -> Dict[str, Any]:
        """Get link portfolio summary.
        
        Args:
            goal_id: SEO goal ID
            
        Returns:
            Portfolio summary
        """
        backlinks = self.get_backlinks(goal_id)
        
        portfolio = {
            "total_backlinks": len(backlinks),
            "active_backlinks": len([b for b in backlinks if b.status == "active"]),
            "lost_backlinks": len([b for b in backlinks if b.status == "lost"]),
            "average_quality": 0,
            "average_domain_authority": 0,
            "dofollow_count": 0,
            "nofollow_count": 0,
            "top_backlinks": [],
        }

        if backlinks:
            portfolio["average_quality"] = sum(
                b.quality_score or 0 for b in backlinks
            ) / len(backlinks)
            portfolio["average_domain_authority"] = sum(
                b.domain_authority or 0 for b in backlinks
            ) / len(backlinks)
            portfolio["dofollow_count"] = len(
                [b for b in backlinks if b.link_type == "dofollow"]
            )
            portfolio["nofollow_count"] = len(
                [b for b in backlinks if b.link_type == "nofollow"]
            )
            portfolio["top_backlinks"] = [
                {
                    "source_url": b.source_url,
                    "anchor_text": b.anchor_text,
                    "quality_score": b.quality_score,
                    "domain_authority": b.domain_authority,
                }
                for b in sorted(
                    backlinks,
                    key=lambda x: x.quality_score or 0,
                    reverse=True
                )[:10]
            ]

        return portfolio

    # ==================== Strategy Recommendations ====================

    def generate_strategy_recommendations(self, goal_id: UUID) -> Dict[str, Any]:
        """Generate link building strategy recommendations.
        
        Args:
            goal_id: SEO goal ID
            
        Returns:
            Strategy recommendations
        """
        portfolio = self.get_link_portfolio(goal_id)
        opportunities = self.get_link_opportunities(
            goal_id,
            status="not_contacted",
            min_relevance=70,
            limit=50
        )

        recommendations = {
            "priority_actions": [],
            "opportunities": [],
            "risks": [],
        }

        # Priority actions
        if portfolio["lost_backlinks"] > 0:
            recommendations["priority_actions"].append({
                "action": "Recover lost backlinks",
                "count": portfolio["lost_backlinks"],
                "impact": "high",
            })

        if portfolio["average_quality"] < 50:
            recommendations["priority_actions"].append({
                "action": "Improve link quality",
                "current_average": portfolio["average_quality"],
                "impact": "high",
            })

        if portfolio["nofollow_count"] > portfolio["dofollow_count"]:
            recommendations["priority_actions"].append({
                "action": "Focus on dofollow links",
                "dofollow_ratio": portfolio["dofollow_count"] / (
                    portfolio["dofollow_count"] + portfolio["nofollow_count"]
                ),
                "impact": "medium",
            })

        # Opportunities
        for opp in opportunities[:10]:
            recommendations["opportunities"].append({
                "website": opp.website_url,
                "relevance": opp.relevance_score,
                "domain_authority": opp.domain_authority,
                "contact": opp.contact_email,
            })

        # Risks
        if portfolio["average_domain_authority"] < 30:
            recommendations["risks"].append({
                "risk": "Low average domain authority",
                "current": portfolio["average_domain_authority"],
                "target": 50,
            })

        return recommendations
