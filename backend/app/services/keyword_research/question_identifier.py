"""Question-based keyword identification engine."""
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


class QuestionKeywordIdentifier:
    """Identifier for question-based keywords."""

    # Common question words
    QUESTION_WORDS = ["how", "what", "why", "when", "where", "who", "which", "whose"]

    # Question patterns
    QUESTION_PATTERNS = [
        "how to",
        "how can",
        "how do",
        "how does",
        "what is",
        "what are",
        "what if",
        "why is",
        "why do",
        "when to",
        "when can",
        "where to",
        "where can",
        "who is",
        "who are",
        "which is",
        "which are",
        "whose is",
    ]

    def __init__(self):
        """Initialize the question identifier."""
        pass

    def identify_question_keywords(
        self, keywords: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Identify question-based keywords from a list.

        Args:
            keywords: List of keyword dictionaries

        Returns:
            List of identified question keywords
        """
        question_keywords = []

        for keyword in keywords:
            if self._is_question_keyword(keyword):
                question_keywords.append(keyword)

        return question_keywords

    def _is_question_keyword(self, keyword: Dict[str, Any]) -> bool:
        """Check if a keyword is a question-based keyword.

        Args:
            keyword: Keyword dictionary

        Returns:
            True if keyword is question-based, False otherwise
        """
        keyword_str = keyword.get("keyword", "").lower()

        # Check if starts with question word
        for question_word in self.QUESTION_WORDS:
            if keyword_str.startswith(question_word):
                return True

        # Check for question patterns
        for pattern in self.QUESTION_PATTERNS:
            if pattern in keyword_str:
                return True

        return False

    def calculate_featured_snippet_potential(
        self, keyword: Dict[str, Any]
    ) -> float:
        """Calculate featured snippet potential for a question keyword.

        Args:
            keyword: Keyword dictionary

        Returns:
            Featured snippet potential score (0-100)
        """
        keyword_str = keyword.get("keyword", "").lower()
        search_volume = keyword.get("search_volume", 0)
        difficulty = keyword.get("keyword_difficulty", 0)

        score = 0.0

        # Question keywords have higher snippet potential (base 40 points)
        score += 40

        # Lower difficulty increases potential (up to 30 points)
        difficulty_score = max(0, 30 - (difficulty * 0.3))
        score += difficulty_score

        # Moderate search volume increases potential (up to 20 points)
        if 100 <= search_volume <= 5000:
            volume_score = 20
        elif search_volume < 100:
            volume_score = 10
        elif search_volume <= 10000:
            volume_score = 15
        else:
            volume_score = 5
        score += volume_score

        # Specific question patterns increase potential (up to 10 points)
        snippet_patterns = [
            "how to",
            "what is",
            "why is",
            "when to",
            "where to",
        ]
        for pattern in snippet_patterns:
            if pattern in keyword_str:
                score += 10
                break

        return min(100.0, score)

    def rank_question_keywords(
        self, keywords: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Rank question keywords by featured snippet potential.

        Args:
            keywords: List of keyword dictionaries

        Returns:
            Ranked list of question keywords
        """
        question_keywords = self.identify_question_keywords(keywords)

        # Calculate potential for each
        for keyword in question_keywords:
            keyword["featured_snippet_potential"] = (
                self.calculate_featured_snippet_potential(keyword)
            )

        # Sort by potential
        ranked = sorted(
            question_keywords,
            key=lambda x: x.get("featured_snippet_potential", 0),
            reverse=True,
        )

        return ranked

    def get_featured_snippet_opportunities(
        self, keywords: List[Dict[str, Any]], limit: int = 20
    ) -> List[Dict[str, Any]]:
        """Get top featured snippet opportunities.

        Args:
            keywords: List of keyword dictionaries
            limit: Maximum number of opportunities to return

        Returns:
            Top featured snippet opportunities
        """
        ranked = self.rank_question_keywords(keywords)
        return ranked[:limit]

    def generate_answer_content_suggestions(
        self, keyword: Dict[str, Any]
    ) -> List[str]:
        """Generate content suggestions for answering a question keyword.

        Args:
            keyword: Question keyword dictionary

        Returns:
            List of content suggestions
        """
        keyword_str = keyword.get("keyword", "").lower()
        suggestions = []

        # Analyze question type
        if keyword_str.startswith("how"):
            suggestions.extend([
                "Create a step-by-step guide",
                "Include numbered instructions",
                "Add visual diagrams or screenshots",
                "Provide multiple methods or approaches",
            ])
        elif keyword_str.startswith("what"):
            suggestions.extend([
                "Provide a clear definition",
                "Include examples",
                "Explain key concepts",
                "Compare with related terms",
            ])
        elif keyword_str.startswith("why"):
            suggestions.extend([
                "Explain the reasons",
                "Provide evidence or data",
                "Include expert opinions",
                "Discuss benefits or consequences",
            ])
        elif keyword_str.startswith("when"):
            suggestions.extend([
                "Provide timing information",
                "Include timeline or schedule",
                "Explain conditions or triggers",
                "Give specific dates or periods",
            ])
        elif keyword_str.startswith("where"):
            suggestions.extend([
                "Provide location information",
                "Include maps or directions",
                "List specific places",
                "Explain geographic context",
            ])
        elif keyword_str.startswith("who"):
            suggestions.extend([
                "Identify key people or organizations",
                "Provide background information",
                "Include credentials or expertise",
                "Explain roles and responsibilities",
            ])

        return suggestions

    def analyze_question_keyword_distribution(
        self, keywords: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Analyze the distribution of question keywords.

        Args:
            keywords: List of keyword dictionaries

        Returns:
            Distribution analysis
        """
        question_keywords = self.identify_question_keywords(keywords)

        if not question_keywords:
            return {
                "total_keywords": len(keywords),
                "question_keyword_count": 0,
                "question_keyword_percentage": 0.0,
            }

        # Analyze by question type
        question_type_distribution = {}
        for keyword in question_keywords:
            keyword_str = keyword.get("keyword", "").lower()
            question_type = None

            for question_word in self.QUESTION_WORDS:
                if keyword_str.startswith(question_word):
                    question_type = question_word
                    break

            if question_type:
                if question_type not in question_type_distribution:
                    question_type_distribution[question_type] = 0
                question_type_distribution[question_type] += 1

        # Analyze featured snippet potential
        high_potential = sum(
            1 for k in question_keywords
            if self.calculate_featured_snippet_potential(k) >= 70
        )
        medium_potential = sum(
            1 for k in question_keywords
            if 50 <= self.calculate_featured_snippet_potential(k) < 70
        )
        low_potential = sum(
            1 for k in question_keywords
            if self.calculate_featured_snippet_potential(k) < 50
        )

        return {
            "total_keywords": len(keywords),
            "question_keyword_count": len(question_keywords),
            "question_keyword_percentage": (len(question_keywords) / len(keywords)) * 100 if keywords else 0,
            "question_type_distribution": question_type_distribution,
            "featured_snippet_potential": {
                "high": high_potential,
                "medium": medium_potential,
                "low": low_potential,
            },
            "average_potential": sum(
                self.calculate_featured_snippet_potential(k)
                for k in question_keywords
            ) / len(question_keywords) if question_keywords else 0,
        }
