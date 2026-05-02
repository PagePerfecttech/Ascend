"""Ranking Record model for tracking keyword rankings."""

from datetime import datetime

from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from .base import Base, BaseModel


class RankingRecord(BaseModel):
    """Ranking Record model for tracking keyword rankings.
    
    Stores keyword ranking data for each keyword-location combination,
    including ranking position, search volume, difficulty, and traffic estimates.
    
    Attributes:
        id: Unique identifier (UUID)
        goal_id: Foreign key to SEOGoal
        keyword: The keyword being tracked
        location: The location for this ranking
        search_engine: Search engine (google, bing, baidu, yandex)
        ranking_position: Current ranking position
        search_volume: Monthly search volume
        keyword_difficulty: Keyword difficulty score (0-100)
        recorded_at: When this ranking was recorded
        url_ranking: URL that is ranking
        traffic_estimate: Estimated monthly traffic
        created_at: Timestamp when record was created
        updated_at: Timestamp when record was last updated
    """

    __tablename__ = "ranking_records"

    goal_id = Column(
        UUID(as_uuid=True),
        ForeignKey("seo_goals.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    keyword = Column(String(500), nullable=False, index=True)
    location = Column(String(255), nullable=False, index=True)
    search_engine = Column(
        String(50),
        default="google",
        nullable=False,
        index=True,
    )
    ranking_position = Column(Integer, nullable=True)
    search_volume = Column(Integer, nullable=True)
    keyword_difficulty = Column(Float, nullable=True)
    recorded_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    url_ranking = Column(String(500), nullable=True)
    traffic_estimate = Column(Integer, nullable=True)

    # Relationships
    seo_goal = relationship("SEOGoal", back_populates="ranking_records")

    # Indexes
    __table_args__ = (
        Index("idx_ranking_record_goal_id_keyword_location", "goal_id", "keyword", "location"),
        Index("idx_ranking_record_goal_id_recorded_at", "goal_id", "recorded_at"),
        Index("idx_ranking_record_keyword_location", "keyword", "location"),
        Index("idx_ranking_record_recorded_at", "recorded_at"),
    )

    def __repr__(self) -> str:
        """String representation of RankingRecord."""
        return f"<RankingRecord(id={self.id}, keyword={self.keyword}, position={self.ranking_position})>"
