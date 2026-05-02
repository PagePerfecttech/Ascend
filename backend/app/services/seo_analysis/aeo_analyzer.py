"""Answer Engine Optimization (AEO) analyzer."""

import logging
from typing import Dict, List, Any

logger = logging.getLogger(__name__)


class AEOAnalyzer:
    """Analyze content for Answer Engine Optimization."""
    
    def __init__(self):
        """Initialize AEO analyzer."""
        logger.info("AEO Analyzer initialized")
    
    async def analyze(self, content: str, url: str) -> Dict[str, Any]:
        """
        Analyze content for AEO readiness.
        
        Args:
            content: Page content to analyze
            url: Page URL
            
        Returns:
            Dictionary with AEO analysis results
        """
        try:
            logger.info(f"Analyzing AEO for: {url}")
            
            analysis = {
                "featured_snippet_ready": self._check_featured_snippet(content),
                "knowledge_panel_ready": self._check_knowledge_panel(content),
                "chatgpt_optimized": self._check_chatgpt_optimization(content),
                "perplexity_optimized": self._check_perplexity_optimization(content),
                "gemini_optimized": self._check_gemini_optimization(content),
                "answer_format": self._check_answer_format(content),
                "extractability_score": self._calculate_extractability(content),
                "aeo_score": self._calculate_aeo_score(content),
                "recommendations": self._generate_recommendations(content),
            }
            
            return analysis
        
        except Exception as e:
            logger.error(f"Error analyzing AEO: {e}")
            return {
                "error": str(e),
                "aeo_score": 0,
                "recommendations": [],
            }
    
    def _check_featured_snippet(self, content: str) -> Dict[str, Any]:
        """Check featured snippet readiness."""
        # Check for clear answer format
        has_definition = 40 < len(content) < 60
        has_list = "•" in content or "-" in content
        has_table = "|" in content
        
        return {
            "ready": has_definition or has_list or has_table,
            "format": "definition" if has_definition else "list" if has_list else "table" if has_table else "none",
            "score": 0.8 if (has_definition or has_list or has_table) else 0.3,
            "recommendations": [
                "Use clear, concise answers (40-60 words for definitions)",
                "Format lists with bullet points or dashes",
                "Use tables for structured data",
            ] if not (has_definition or has_list or has_table) else [],
        }
    
    def _check_knowledge_panel(self, content: str) -> Dict[str, Any]:
        """Check knowledge panel readiness."""
        # Check for entity information
        entity_keywords = [
            "founded", "headquarters", "ceo", "employees", "industry",
            "established", "location", "founder", "mission", "vision"
        ]
        has_entity_info = any(keyword in content.lower() for keyword in entity_keywords)
        
        return {
            "ready": has_entity_info,
            "score": 0.7 if has_entity_info else 0.2,
            "recommendations": [
                "Include company founding date",
                "Add headquarters location",
                "Mention key executives",
                "Describe industry and mission",
            ] if not has_entity_info else [],
        }
    
    def _check_chatgpt_optimization(self, content: str) -> Dict[str, Any]:
        """Check ChatGPT optimization."""
        # ChatGPT prefers clear, structured content
        has_structure = "\n" in content
        has_keywords = len(content.split()) > 100
        has_clarity = "." in content and len(content.split(".")) > 3
        
        return {
            "optimized": has_structure and has_keywords and has_clarity,
            "score": 0.8 if (has_structure and has_keywords and has_clarity) else 0.4,
            "recommendations": [
                "Use clear paragraph breaks",
                "Write at least 100 words",
                "Use complete sentences",
            ] if not (has_structure and has_keywords and has_clarity) else [],
        }
    
    def _check_perplexity_optimization(self, content: str) -> Dict[str, Any]:
        """Check Perplexity optimization."""
        # Perplexity prefers comprehensive, well-sourced content
        has_citations = "[" in content and "]" in content
        has_depth = len(content.split()) > 200
        has_sources = "source" in content.lower() or "reference" in content.lower()
        
        return {
            "optimized": has_citations or has_depth or has_sources,
            "score": 0.8 if (has_citations or has_depth or has_sources) else 0.4,
            "recommendations": [
                "Include citations and sources",
                "Write comprehensive content (200+ words)",
                "Reference authoritative sources",
            ] if not (has_citations or has_depth or has_sources) else [],
        }
    
    def _check_gemini_optimization(self, content: str) -> Dict[str, Any]:
        """Check Gemini optimization."""
        # Gemini prefers clear, factual content
        fact_keywords = [
            "according to", "research shows", "studies indicate", "data shows",
            "evidence suggests", "findings show", "statistics show", "analysis reveals"
        ]
        has_facts = any(keyword in content.lower() for keyword in fact_keywords)
        has_numbers = any(char.isdigit() for char in content)
        
        return {
            "optimized": has_facts or has_numbers,
            "score": 0.8 if (has_facts or has_numbers) else 0.4,
            "recommendations": [
                "Include factual statements",
                "Use data and statistics",
                "Reference research and studies",
            ] if not (has_facts or has_numbers) else [],
        }
    
    def _check_answer_format(self, content: str) -> Dict[str, Any]:
        """Check if content is in answer format."""
        # Check for question-answer format
        has_qa = "?" in content and ":" in content
        has_direct_answer = content.split()[0] if content.split() else ""
        
        return {
            "is_qa_format": has_qa,
            "score": 0.9 if has_qa else 0.3,
            "recommendations": [
                "Use question-answer format",
                "Start with direct answer",
                "Use clear question markers",
            ] if not has_qa else [],
        }
    
    def _calculate_extractability(self, content: str) -> float:
        """Calculate how easily content can be extracted."""
        # Factors: length, structure, clarity
        length_score = min(len(content) / 500, 1.0)  # Optimal: 500+ chars
        structure_score = 0.8 if "\n" in content else 0.4
        clarity_score = 0.8 if len(content.split()) > 50 else 0.4
        
        return (length_score + structure_score + clarity_score) / 3
    
    def _calculate_aeo_score(self, content: str) -> int:
        """Calculate overall AEO score."""
        scores = [
            self._check_featured_snippet(content)["score"],
            self._check_knowledge_panel(content)["score"],
            self._check_chatgpt_optimization(content)["score"],
            self._check_perplexity_optimization(content)["score"],
            self._check_gemini_optimization(content)["score"],
            self._check_answer_format(content)["score"],
            self._calculate_extractability(content),
        ]
        
        return int(sum(scores) / len(scores) * 100)
    
    def _generate_recommendations(self, content: str) -> List[str]:
        """Generate AEO recommendations."""
        recommendations = []
        
        # Featured snippet
        if not self._check_featured_snippet(content)["ready"]:
            recommendations.append("Optimize for featured snippets with clear answer format")
        
        # Knowledge panel
        if not self._check_knowledge_panel(content)["ready"]:
            recommendations.append("Add entity information for knowledge panel")
        
        # ChatGPT
        if not self._check_chatgpt_optimization(content)["optimized"]:
            recommendations.append("Improve structure and clarity for ChatGPT")
        
        # Perplexity
        if not self._check_perplexity_optimization(content)["optimized"]:
            recommendations.append("Add citations and sources for Perplexity")
        
        # Gemini
        if not self._check_gemini_optimization(content)["optimized"]:
            recommendations.append("Include facts and data for Gemini")
        
        # Answer format
        if not self._check_answer_format(content)["is_qa_format"]:
            recommendations.append("Use question-answer format")
        
        return recommendations if recommendations else ["Content is well-optimized for AEO"]
