"""Agent type enumerations and constants."""

from enum import Enum


class AgentType(str, Enum):
    """Enumeration of all specialized AI agent types."""

    GSO = "gso"  # Google Search Optimization
    ASO = "aso"  # App Store Optimization
    NLP = "nlp"  # Natural Language Processing
    LLM = "llm"  # Large Language Model
    AEO = "aeo"  # Answer Engine Optimization
    GEO = "geo"  # Geographic Optimization
    SXO = "sxo"  # Search Experience Optimization
    LEO = "leo"  # Linguistic Entity Optimization
    AIO = "aio"  # All-in-One Orchestration
    QUANTUM = "quantum"  # Advanced Algorithmic Optimization


class OptimizationDimension(str, Enum):
    """SEO optimization dimensions."""

    GSO = "gso"
    ASO = "aso"
    NLP = "nlp"
    LLM = "llm"
    AEO = "aeo"
    GEO = "geo"
    SXO = "sxo"
    LEO = "leo"
    AIO = "aio"
    QUANTUM = "quantum"


# Mapping of optimization dimensions to agent types
DIMENSION_TO_AGENT = {
    OptimizationDimension.GSO: AgentType.GSO,
    OptimizationDimension.ASO: AgentType.ASO,
    OptimizationDimension.NLP: AgentType.NLP,
    OptimizationDimension.LLM: AgentType.LLM,
    OptimizationDimension.AEO: AgentType.AEO,
    OptimizationDimension.GEO: AgentType.GEO,
    OptimizationDimension.SXO: AgentType.SXO,
    OptimizationDimension.LEO: AgentType.LEO,
    OptimizationDimension.AIO: AgentType.AIO,
    OptimizationDimension.QUANTUM: AgentType.QUANTUM,
}

# All optimization dimensions
ALL_DIMENSIONS = list(OptimizationDimension)

# All agent types
ALL_AGENT_TYPES = list(AgentType)
