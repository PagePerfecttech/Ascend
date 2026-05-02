"""Scoring configuration and weights."""

# Scoring weights (must sum to 1.0)
SCORING_WEIGHTS = {
    "technical_seo": 0.25,      # 25% - Technical foundation
    "on_page_seo": 0.20,        # 20% - On-page optimization
    "keyword_strategy": 0.15,   # 15% - Keyword research and strategy
    "content_quality": 0.15,    # 15% - Content quality and relevance
    "backlink_profile": 0.15,   # 15% - Backlink quality and quantity
    "competitor_position": 0.10, # 10% - Competitive positioning
}

# Grade mapping (score -> grade)
GRADE_MAPPING = {
    90: "A",
    80: "B",
    70: "C",
    60: "D",
    0: "F",
}

# Grade descriptions
GRADE_DESCRIPTIONS = {
    "A": "Excellent - Strong SEO foundation with minimal issues",
    "B": "Good - Solid performance with room for improvement",
    "C": "Fair - Significant opportunities for optimization",
    "D": "Poor - Major issues need addressing",
    "F": "Critical - Urgent action required",
}

# Grade color codes (for UI)
GRADE_COLORS = {
    "A": "#22c55e",  # Green
    "B": "#3b82f6",  # Blue
    "C": "#f59e0b",  # Amber
    "D": "#ef4444",  # Red
    "F": "#7f1d1d",  # Dark Red
}

# Score ranges for insights
SCORE_RANGES = {
    "excellent": (90, 100),
    "good": (80, 89),
    "fair": (70, 79),
    "poor": (60, 69),
    "critical": (0, 59),
}
