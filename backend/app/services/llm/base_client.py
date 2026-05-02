"""Base LLM Client - Abstract base class for LLM providers."""
from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any
from dataclasses import dataclass
from enum import Enum


class LLMProvider(str, Enum):
    """Supported LLM providers."""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"


class LLMModel(str, Enum):
    """Supported LLM models."""
    # OpenAI models
    GPT_4 = "gpt-4"
    GPT_4_TURBO = "gpt-4-turbo-preview"
    GPT_3_5_TURBO = "gpt-3.5-turbo"
    
    # Anthropic models
    CLAUDE_3_OPUS = "claude-3-opus-20240229"
    CLAUDE_3_SONNET = "claude-3-sonnet-20240229"
    CLAUDE_3_HAIKU = "claude-3-haiku-20240307"


@dataclass
class LLMResponse:
    """Standardized LLM response."""
    content: str
    model: str
    provider: LLMProvider
    tokens_used: int
    cost: float
    stop_reason: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


@dataclass
class LLMRequest:
    """Standardized LLM request."""
    prompt: str
    model: str = LLMModel.GPT_4
    temperature: float = 0.7
    max_tokens: int = 4096
    system_prompt: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class BaseLLMClient(ABC):
    """Abstract base class for LLM clients."""

    def __init__(self, api_key: str, model: str = LLMModel.GPT_4):
        """Initialize LLM client.
        
        Args:
            api_key: API key for the LLM provider
            model: Default model to use
        """
        self.api_key = api_key
        self.model = model
        self.total_tokens_used = 0
        self.total_cost = 0.0

    @abstractmethod
    async def generate(self, request: LLMRequest) -> LLMResponse:
        """Generate text using the LLM.
        
        Args:
            request: LLM request with prompt and parameters
            
        Returns:
            LLMResponse with generated content and metadata
        """
        pass

    @abstractmethod
    async def stream_generate(self, request: LLMRequest):
        """Stream text generation from the LLM.
        
        Args:
            request: LLM request with prompt and parameters
            
        Yields:
            Chunks of generated text
        """
        pass

    @abstractmethod
    def count_tokens(self, text: str, model: Optional[str] = None) -> int:
        """Count tokens in text for the given model.
        
        Args:
            text: Text to count tokens for
            model: Model to use for counting (uses default if not specified)
            
        Returns:
            Number of tokens
        """
        pass

    @abstractmethod
    def calculate_cost(self, tokens_used: int, model: Optional[str] = None) -> float:
        """Calculate cost for tokens used.
        
        Args:
            tokens_used: Number of tokens used
            model: Model used (uses default if not specified)
            
        Returns:
            Cost in USD
        """
        pass

    def calculate_cost_detailed(
        self,
        input_tokens: int,
        output_tokens: int,
        model: Optional[str] = None
    ) -> float:
        """Calculate cost with detailed token breakdown.
        
        Args:
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens
            model: Model used (uses default if not specified)
            
        Returns:
            Cost in USD
        """
        pass

    @abstractmethod
    def get_provider(self) -> LLMProvider:
        """Get the provider for this client.
        
        Returns:
            LLMProvider enum value
        """
        pass

    @abstractmethod
    def get_context_window(self, model: Optional[str] = None) -> int:
        """Get context window size for the model.
        
        Args:
            model: Model to get context window for (uses default if not specified)
            
        Returns:
            Context window size in tokens
        """
        pass
