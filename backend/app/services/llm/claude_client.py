"""Anthropic Claude LLM Client."""
import logging
from typing import Optional, Dict, Any
from anthropic import Anthropic, AsyncAnthropic

from .base_client import BaseLLMClient, LLMProvider, LLMModel, LLMRequest, LLMResponse

logger = logging.getLogger(__name__)


class ClaudeClient(BaseLLMClient):
    """Anthropic Claude API client for LLM operations."""

    # Pricing per 1M tokens (as of 2024)
    PRICING = {
        LLMModel.CLAUDE_3_OPUS: {"input": 15.0, "output": 75.0},
        LLMModel.CLAUDE_3_SONNET: {"input": 3.0, "output": 15.0},
        LLMModel.CLAUDE_3_HAIKU: {"input": 0.25, "output": 1.25},
    }

    # Context window sizes
    CONTEXT_WINDOWS = {
        LLMModel.CLAUDE_3_OPUS: 200000,
        LLMModel.CLAUDE_3_SONNET: 200000,
        LLMModel.CLAUDE_3_HAIKU: 200000,
    }

    def __init__(self, api_key: str, model: str = LLMModel.CLAUDE_3_OPUS):
        """Initialize Claude client.
        
        Args:
            api_key: Anthropic API key
            model: Default model to use
        """
        super().__init__(api_key, model)
        self.client = Anthropic(api_key=api_key)
        self.async_client = AsyncAnthropic(api_key=api_key)

    async def generate(self, request: LLMRequest) -> LLMResponse:
        """Generate text using Claude API.
        
        Args:
            request: LLM request with prompt and parameters
            
        Returns:
            LLMResponse with generated content and metadata
        """
        try:
            system_prompt = request.system_prompt or ""
            
            response = await self.async_client.messages.create(
                model=request.model or self.model,
                max_tokens=request.max_tokens,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": request.prompt}
                ],
                temperature=request.temperature,
            )

            content = response.content[0].text
            tokens_used = response.usage.input_tokens + response.usage.output_tokens
            cost = self.calculate_cost(
                response.usage.input_tokens,
                response.usage.output_tokens,
                request.model or self.model
            )

            # Update tracking
            self.total_tokens_used += tokens_used
            self.total_cost += cost

            logger.info(
                f"Claude generation completed: {tokens_used} tokens, ${cost:.4f}",
                extra={"model": request.model or self.model}
            )

            return LLMResponse(
                content=content,
                model=request.model or self.model,
                provider=LLMProvider.ANTHROPIC,
                tokens_used=tokens_used,
                cost=cost,
                stop_reason=response.stop_reason,
                metadata={
                    "input_tokens": response.usage.input_tokens,
                    "output_tokens": response.usage.output_tokens,
                }
            )

        except Exception as e:
            logger.error(f"Claude generation failed: {str(e)}")
            raise

    async def stream_generate(self, request: LLMRequest):
        """Stream text generation from Claude API.
        
        Args:
            request: LLM request with prompt and parameters
            
        Yields:
            Chunks of generated text
        """
        try:
            system_prompt = request.system_prompt or ""
            
            with self.client.messages.stream(
                model=request.model or self.model,
                max_tokens=request.max_tokens,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": request.prompt}
                ],
                temperature=request.temperature,
            ) as stream:
                for text in stream.text_stream:
                    yield text

        except Exception as e:
            logger.error(f"Claude streaming failed: {str(e)}")
            raise

    def count_tokens(self, text: str, model: Optional[str] = None) -> int:
        """Count tokens in text using Claude's token counting.
        
        Args:
            text: Text to count tokens for
            model: Model to use for counting
            
        Returns:
            Number of tokens
        """
        try:
            model = model or self.model
            # Claude's token counting is approximate
            # Rough estimate: 1 token ≈ 3.5 characters for English
            return len(text) // 3
        except Exception as e:
            logger.error(f"Token counting failed: {str(e)}")
            # Fallback: rough estimate
            return len(text) // 3

    def calculate_cost(
        self,
        input_tokens: int,
        output_tokens: int,
        model: Optional[str] = None
    ) -> float:
        """Calculate cost for tokens used.
        
        Args:
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens
            model: Model used
            
        Returns:
            Cost in USD
        """
        model = model or self.model
        
        if model not in self.PRICING:
            logger.warning(f"Unknown model {model}, using Claude 3 Haiku pricing")
            model = LLMModel.CLAUDE_3_HAIKU

        pricing = self.PRICING[model]
        cost = (input_tokens * pricing["input"] + output_tokens * pricing["output"]) / 1_000_000

        return cost
        """Get the provider for this client.
        
        Returns:
            LLMProvider.ANTHROPIC
        """
        return LLMProvider.ANTHROPIC

    def get_context_window(self, model: Optional[str] = None) -> int:
        """Get context window size for the model.
        
        Args:
            model: Model to get context window for
            
        Returns:
            Context window size in tokens
        """
        model = model or self.model
        return self.CONTEXT_WINDOWS.get(model, 200000)
