"""Seed data script for testing the database models."""

import sys
from datetime import datetime, timedelta
from uuid import uuid4

# Add the backend directory to the path
sys.path.insert(0, '.')

from app.core.database import SessionLocal, engine
from app.models.base import Base
from app.models import (
    User,
    SEOGoal,
    AIAgent,
    ExecutionLog,
    RankingRecord,
    Backlink,
    Content,
    Competitor,
    BrandMention,
    AnalyticsMetric,
)


def create_tables():
    """Create all tables in the database."""
    Base.metadata.create_all(bind=engine)
    print("✓ Database tables created successfully")


def seed_data():
    """Seed the database with sample data."""
    db = SessionLocal()
    
    try:
        # Create sample users
        user1 = User(
            email="john@example.com",
            password_hash="hashed_password_1",
            first_name="John",
            last_name="Doe",
            company_name="Tech Corp",
            role="admin",
            subscription_tier="professional",
            is_active=True,
            preferences={"theme": "dark", "notifications": True},
        )
        
        user2 = User(
            email="jane@example.com",
            password_hash="hashed_password_2",
            first_name="Jane",
            last_name="Smith",
            company_name="Digital Agency",
            role="manager",
            subscription_tier="enterprise",
            is_active=True,
            preferences={"theme": "light", "notifications": True},
        )
        
        db.add_all([user1, user2])
        db.flush()
        print("✓ Created 2 sample users")
        
        # Create sample AI agents
        agent_types = ["GSO", "ASO", "NLP", "LLM", "AEO", "GEO", "SXO", "LEO", "AIO", "Quantum"]
        agents = []
        for agent_type in agent_types:
            agent = AIAgent(
                agent_type=agent_type,
                status="idle",
                assigned_goals=[],
                current_task={},
                performance_metrics={"tasks_completed": 0, "success_rate": 0.0},
                configuration={"model": "default", "version": "1.0"},
            )
            agents.append(agent)
        
        db.add_all(agents)
        db.flush()
        print(f"✓ Created {len(agents)} AI agents")
        
        # Create sample SEO goals
        goal1 = SEOGoal(
            user_id=user1.id,
            name="Rank for Python Tutorials",
            description="Increase rankings for Python-related keywords",
            target_keywords=["python tutorial", "learn python", "python for beginners"],
            target_locations=["United States", "United Kingdom"],
            desired_ranking_positions=["1", "2", "3"],
            optimization_dimensions=["GSO", "NLP", "LLM"],
            status="active",
            target_website_url="https://example.com",
            baseline_metrics={"organic_traffic": 1000, "avg_ranking": 15},
            current_metrics={"organic_traffic": 1200, "avg_ranking": 12},
            assigned_agents=[agents[0].id, agents[2].id, agents[3].id],
        )
        
        goal2 = SEOGoal(
            user_id=user2.id,
            name="Local SEO for Coffee Shops",
            description="Improve local search visibility",
            target_keywords=["best coffee near me", "coffee shop", "espresso"],
            target_locations=["New York", "Los Angeles", "Chicago"],
            desired_ranking_positions=["1", "2"],
            optimization_dimensions=["GEO", "SXO"],
            status="active",
            target_website_url="https://coffeeshop.example.com",
            baseline_metrics={"local_visibility": 500},
            current_metrics={"local_visibility": 750},
            assigned_agents=[agents[5].id, agents[7].id],
        )
        
        db.add_all([goal1, goal2])
        db.flush()
        print("✓ Created 2 sample SEO goals")
        
        # Create sample execution logs
        log1 = ExecutionLog(
            agent_id=agents[0].id,
            goal_id=goal1.id,
            task_type="keyword_research",
            status="completed",
            start_time=datetime.utcnow() - timedelta(hours=2),
            end_time=datetime.utcnow() - timedelta(hours=1),
            actions_taken=["analyzed_keywords", "identified_gaps", "generated_recommendations"],
            results={"keywords_found": 45, "difficulty_avg": 32.5},
            errors=[],
            metrics_impact={"potential_traffic": 500},
        )
        
        log2 = ExecutionLog(
            agent_id=agents[2].id,
            goal_id=goal1.id,
            task_type="content_optimization",
            status="in_progress",
            start_time=datetime.utcnow() - timedelta(minutes=30),
            end_time=None,
            actions_taken=["analyzing_content", "generating_suggestions"],
            results={},
            errors=[],
            metrics_impact={},
        )
        
        db.add_all([log1, log2])
        db.flush()
        print("✓ Created 2 sample execution logs")
        
        # Create sample ranking records
        ranking1 = RankingRecord(
            goal_id=goal1.id,
            keyword="python tutorial",
            location="United States",
            search_engine="google",
            ranking_position=5,
            search_volume=12000,
            keyword_difficulty=45.5,
            recorded_at=datetime.utcnow(),
            url_ranking="https://example.com/python-tutorial",
            traffic_estimate=450,
        )
        
        ranking2 = RankingRecord(
            goal_id=goal1.id,
            keyword="learn python",
            location="United Kingdom",
            search_engine="google",
            ranking_position=8,
            search_volume=8500,
            keyword_difficulty=42.0,
            recorded_at=datetime.utcnow(),
            url_ranking="https://example.com/learn-python",
            traffic_estimate=280,
        )
        
        db.add_all([ranking1, ranking2])
        db.flush()
        print("✓ Created 2 sample ranking records")
        
        # Create sample backlinks
        backlink1 = Backlink(
            goal_id=goal1.id,
            source_url="https://techblog.com/python-resources",
            target_url="https://example.com",
            anchor_text="Python Tutorial",
            domain_authority=65.0,
            page_authority=58.0,
            link_type="dofollow",
            status="active",
            discovered_at=datetime.utcnow() - timedelta(days=30),
            lost_at=None,
            quality_score=85.0,
        )
        
        backlink2 = Backlink(
            goal_id=goal1.id,
            source_url="https://educationsite.com/resources",
            target_url="https://example.com/python-tutorial",
            anchor_text="Learn Python",
            domain_authority=72.0,
            page_authority=64.0,
            link_type="dofollow",
            status="active",
            discovered_at=datetime.utcnow() - timedelta(days=15),
            lost_at=None,
            quality_score=92.0,
        )
        
        db.add_all([backlink1, backlink2])
        db.flush()
        print("✓ Created 2 sample backlinks")
        
        # Create sample content
        content1 = Content(
            goal_id=goal1.id,
            title="Complete Python Tutorial for Beginners",
            content="<h1>Python Tutorial</h1><p>Learn Python from scratch...</p>",
            content_type="blog_post",
            target_keywords=["python tutorial", "learn python"],
            status="published",
            seo_score=88.5,
            performance_metrics={"views": 5000, "avg_time_on_page": 245},
            published_at=datetime.utcnow() - timedelta(days=10),
            variations=[
                {"title": "Python for Beginners", "seo_score": 85.0},
                {"title": "Getting Started with Python", "seo_score": 87.0},
            ],
        )
        
        content2 = Content(
            goal_id=goal1.id,
            title="Advanced Python Concepts",
            content="<h1>Advanced Python</h1><p>Deep dive into Python...</p>",
            content_type="blog_post",
            target_keywords=["advanced python", "python concepts"],
            status="draft",
            seo_score=None,
            performance_metrics={},
            published_at=None,
            variations=[],
        )
        
        db.add_all([content1, content2])
        db.flush()
        print("✓ Created 2 sample content pieces")
        
        # Create sample competitors
        competitor1 = Competitor(
            goal_id=goal1.id,
            domain="pythonforeveryone.com",
            keywords_ranking=[
                {"keyword": "python tutorial", "position": 2},
                {"keyword": "learn python", "position": 3},
            ],
            backlink_count=245,
            estimated_traffic=8500,
            content_strategy={"blog_posts": 120, "guides": 15},
            last_analyzed_at=datetime.utcnow() - timedelta(days=1),
            analysis_frequency="daily",
        )
        
        competitor2 = Competitor(
            goal_id=goal1.id,
            domain="pythonacademy.org",
            keywords_ranking=[
                {"keyword": "python tutorial", "position": 1},
                {"keyword": "learn python", "position": 2},
            ],
            backlink_count=512,
            estimated_traffic=15000,
            content_strategy={"blog_posts": 200, "guides": 50, "courses": 30},
            last_analyzed_at=datetime.utcnow() - timedelta(days=1),
            analysis_frequency="daily",
        )
        
        db.add_all([competitor1, competitor2])
        db.flush()
        print("✓ Created 2 sample competitors")
        
        # Create sample brand mentions
        mention1 = BrandMention(
            user_id=user1.id,
            mention_text="Tech Corp is leading the way in Python education",
            source_url="https://techblog.com/best-python-resources",
            source_type="blog",
            sentiment="positive",
            has_link=True,
            discovered_at=datetime.utcnow() - timedelta(days=5),
            status="converted",
        )
        
        mention2 = BrandMention(
            user_id=user1.id,
            mention_text="Tech Corp mentioned in Python community",
            source_url="https://reddit.com/r/learnpython",
            source_type="social_media",
            sentiment="neutral",
            has_link=False,
            discovered_at=datetime.utcnow() - timedelta(days=2),
            status="new",
        )
        
        db.add_all([mention1, mention2])
        db.flush()
        print("✓ Created 2 sample brand mentions")
        
        # Create sample analytics metrics
        metric1 = AnalyticsMetric(
            goal_id=goal1.id,
            metric_type="organic_traffic",
            metric_value=1200.0,
            recorded_at=datetime.utcnow(),
            dimension="all",
            comparison_value=1000.0,
        )
        
        metric2 = AnalyticsMetric(
            goal_id=goal1.id,
            metric_type="avg_ranking_position",
            metric_value=12.0,
            recorded_at=datetime.utcnow(),
            dimension="all",
            comparison_value=15.0,
        )
        
        metric3 = AnalyticsMetric(
            goal_id=goal1.id,
            metric_type="visibility_score",
            metric_value=78.5,
            recorded_at=datetime.utcnow(),
            dimension="GSO",
            comparison_value=72.0,
        )
        
        db.add_all([metric1, metric2, metric3])
        db.flush()
        print("✓ Created 3 sample analytics metrics")
        
        # Commit all changes
        db.commit()
        print("\n✓ All seed data committed successfully!")
        
    except Exception as e:
        db.rollback()
        print(f"✗ Error seeding data: {e}")
        raise
    finally:
        db.close()


def main():
    """Main function to create tables and seed data."""
    print("Starting database setup...\n")
    
    try:
        create_tables()
        seed_data()
        print("\n✓ Database setup completed successfully!")
    except Exception as e:
        print(f"\n✗ Database setup failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
