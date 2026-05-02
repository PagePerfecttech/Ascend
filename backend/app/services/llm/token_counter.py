"""Token counting and cost tracking utilities."""
import logging
from typing import Optional, Dict, Any
from dataclasses import dataclass, field
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class TokenUsage:
    """Token usage tracking."""
    model: str
    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0
    cost: float = 0.0
    timestamp: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)

    @property
    def total_cost(self) -> float:
        """Get total cost."""
        return self.cost


@dataclass
class CostTracker:
    """Track LLM costs and usage."""
    total_tokens: int = 0
    total_cost: float = 0.0
    usage_by_model: Dict[str, TokenUsage] = field(default_factory=dict)
    usage_history: list = field(default_factory=list)

    def add_usage(self, usage: TokenUsage) -> None:
        """Add token usage record.
        
        Args:
            usage: TokenUsage record to add
        """
        self.total_tokens += usage.total_tokens
        self.total_cost += usage.cost
        
        if usage.model not in self.usage_by_model:
            self.usage_by_model[usage.model] = TokenUsage(model=usage.model)
        
        model_usage = self.usage_by_model[usage.model]
        model_usage.input_tokens += usage.input_tokens
        model_usage.output_tokens += usage.output_tokens
        model_usage.total_tokens += usage.total_tokens
        model_usage.cost += usage.cost
        
        self.usage_history.append(usage)
        
        logger.info(
            f"Token usage tracked: {usage.total_tokens} tokens, ${usage.cost:.4f}",
            extra={"model": usage.model}
        )

    def get_usage_summary(self) -> Dict[str, Any]:
        """Get usage summary.
        
        Returns:
            Dictionary with usage statistics
        """
        return {
            "total_tokens": self.total_tokens,
            "total_cost": self.total_cost,
            "usage_by_model": {
                model: {
                    "input_tokens": usage.input_tokens,
                    "output_tokens": usage.output_tokens,
                    "total_tokens": usage.total_tokens,
                    "cost": usage.cost,
                }
                for model, usage in self.usage_by_model.items()
            },
            "usage_count": len(self.usage_history),
        }

    def reset(self) -> None:
        """Reset all tracking data."""
        self.total_tokens = 0
        self.total_cost = 0.0
        self.usage_by_model.clear()
        self.usage_history.clear()
        logger.info("Cost tracker reset")


class TokenCounter:
    """Utility for token counting across providers."""

    @staticmethod
    def estimate_tokens(text: str, model: str = "gpt-3.5-turbo") -> int:
        """Estimate token count for text.
        
        Args:
            text: Text to count tokens for
            model: Model to use for estimation
            
        Returns:
            Estimated token count
        """
        try:
            import tiktoken
            encoding = tiktoken.encoding_for_model(model)
            return len(encoding.encode(text))
        except Exception as e:
            logger.warning(f"Token counting failed: {str(e)}, using fallback")
            # Fallback: rough estimate (1 token ≈ 4 characters)
            return len(text) // 4

    @staticmethod
    def estimate_cost(
        tokens: int,
        model: str,
        provider: str = "openai"
    ) -> float:
        """Estimate cost for tokens.
        
        Args:
            tokens: Number of tokens
            model: Model used
            provider: Provider (openai or anthropic)
            
        Returns:
            Estimated cost in USD
        """
        # OpenAI pricing
        openai_pricing = {
            "gpt-4": {"input": 0.03, "output": 0.06},
            "gpt-4-turbo-preview": {"input": 0.01, "output": 0.03},
            "gpt-3.5-turbo": {"input": 0.0005, "output": 0.0015},
        }

        # Anthropic pricing (per 1M tokens)
        anthropic_pricing = {
            "claude-3-opus-20240229": {"input": 15.0, "output": 75.0},
            "claude-3-sonnet-20240229": {"input": 3.0, "output": 15.0},
            "claude-3-haiku-20240307": {"input": 0.25, "output": 1.25},
        }

        if provider == "openai":
            pricing = openai_pricing.get(model, openai_pricing["gpt-3.5-turbo"])
            # Rough estimate: 30% input, 70% output
            input_tokens = int(tokens * 0.3)
            output_tokens = int(tokens * 0.7)
            cost = (input_tokens * pricing["input"] + output_tokens * pricing["output"]) / 1000
        elif provider == "anthropic":
            pricing = anthropic_pricing.get(model, anthropic_pricing["claude-3-haiku-20240307"])
            # Rough estimate: 30% input, 70% output
            input_tokens = int(tokens * 0.3)
            output_tokens = int(tokens * 0.7)
            cost = (input_tokens * pricing["input"] + output_tokens * pricing["output"]) / 1_000_000
        else:
            cost = 0.0

        return cost
