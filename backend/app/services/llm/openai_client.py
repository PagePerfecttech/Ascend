"""OpenAI LLM Client."""
import logging
from typing import Optional, Dict, Any
import tiktoken
from openai import AsyncOpenAI, OpenAI

from .base_client import BaseLLMClient, LLMProvider, LLMModel, LLMRequest, LLMResponse

logger = logging.getLogger(__name__)


class OpenAIClient(BaseLLMClient):
    """OpenAI API client for LLM operations."""

    # Pricing per 1K tokens (as of 2024)
    PRICING = {
        LLMModel.GPT_4: {"input": 0.03, "output": 0.06},
        LLMModel.GPT_4_TURBO: {"input": 0.01, "output": 0.03},
        LLMModel.GPT_3_5_TURBO: {"input": 0.0005, "output": 0.0015},
    }

    # Context window sizes
    CONTEXT_WINDOWS = {
        LLMModel.GPT_4: 8192,
        LLMModel.GPT_4_TURBO: 128000,
        LLMModel.GPT_3_5_TURBO: 4096,
    }

    def __init__(self, api_key: str, model: str = LLMModel.GPT_4):
        """Initialize OpenAI client.
        
        Args:
            api_key: OpenAI API key
            model: Default model to use
        """
        super().__init__(api_key, model)
        self.client = OpenAI(api_key=api_key)
        self.async_client = AsyncOpenAI(api_key=api_key)
        self.encoding = tiktoken.encoding_for_model(model)

    async def generate(self, request: LLMRequest) -> LLMResponse:
        """Generate text using OpenAI API.
        
        Args:
            request: LLM request with prompt and parameters
            
        Returns:
            LLMResponse with generated content and metadata
        """
        try:
            messages = []
            
            if request.system_prompt:
                messages.append({"role": "system", "content": request.system_prompt})
            
            messages.append({"role": "user", "content": request.prompt})

            response = await self.async_client.chat.completions.create(
                model=request.model or self.model,
                messages=messages,
                temperature=request.temperature,
                max_tokens=request.max_tokens,
            )

            content = response.choices[0].message.content
            tokens_used = response.usage.total_tokens
            cost = self.calculate_cost(tokens_used, request.model or self.model)

            # Update tracking
            self.total_tokens_used += tokens_used
            self.total_cost += cost

            logger.info(
                f"OpenAI generation completed: {tokens_used} tokens, ${cost:.4f}",
                extra={"model": request.model or self.model}
            )

            return LLMResponse(
                content=content,
                model=request.model or self.model,
                provider=LLMProvider.OPENAI,
                tokens_used=tokens_used,
                cost=cost,
                stop_reason=response.choices[0].finish_reason,
                metadata={
                    "completion_tokens": response.usage.completion_tokens,
                    "prompt_tokens": response.usage.prompt_tokens,
                }
            )

        except Exception as e:
            logger.error(f"OpenAI generation failed: {str(e)}")
            raise

    async def stream_generate(self, request: LLMRequest):
        """Stream text generation from OpenAI API.
        
        Args:
            request: LLM request with prompt and parameters
            
        Yields:
            Chunks of generated text
        """
        try:
            messages = []
            
            if request.system_prompt:
                messages.append({"role": "system", "content": request.system_prompt})
            
            messages.append({"role": "user", "content": request.prompt})

            with self.client.chat.completions.create(
                model=request.model or self.model,
                messages=messages,
                temperature=request.temperature,
                max_tokens=request.max_tokens,
                stream=True,
            ) as stream:
                for chunk in stream:
                    if chunk.choices[0].delta.content:
                        yield chunk.choices[0].delta.content

        except Exception as e:
            logger.error(f"OpenAI streaming failed: {str(e)}")
            raise

    def count_tokens(self, text: str, model: Optional[str] = None) -> int:
        """Count tokens in text using tiktoken.
        
        Args:
            text: Text to count tokens for
            model: Model to use for counting
            
        Returns:
            Number of tokens
        """
        try:
            model = model or self.model
            encoding = tiktoken.encoding_for_model(model)
            return len(encoding.encode(text))
        except Exception as e:
            logger.error(f"Token counting failed: {str(e)}")
            # Fallback: rough estimate (1 token ≈ 4 characters)
            return len(text) // 4

    def calculate_cost(self, tokens_used: int, model: Optional[str] = None) -> float:
        """Calculate cost for tokens used.
        
        Args:
            tokens_used: Number of tokens used
            model: Model used
            
        Returns:
            Cost in USD
        """
        model = model or self.model
        
        if model not in self.PRICING:
            logger.warning(f"Unknown model {model}, using GPT-3.5 pricing")
            model = LLMModel.GPT_3_5_TURBO

        # Rough estimate: assume 30% input, 70% output
        input_tokens = int(tokens_used * 0.3)
        output_tokens = int(tokens_used * 0.7)

        pricing = self.PRICING[model]
        cost = (input_tokens * pricing["input"] + output_tokens * pricing["output"]) / 1000

        return cost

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
            model: Model used
            
        Returns:
            Cost in USD
        """
        model = model or self.model
        
        if model not in self.PRICING:
            logger.warning(f"Unknown model {model}, using GPT-3.5 pricing")
            model = LLMModel.GPT_3_5_TURBO

        pricing = self.PRICING[model]
        cost = (input_tokens * pricing["input"] + output_tokens * pricing["output"]) / 1000

        return cost

    def get_provider(self) -> LLMProvider:
        """Get the provider for this client.
        
        Returns:
            LLMProvider.OPENAI
        """
        return LLMProvider.OPENAI

    def get_context_window(self, model: Optional[str] = None) -> int:
        """Get context window size for the model.
        
        Args:
            model: Model to get context window for
            
        Returns:
            Context window size in tokens
        """
        model = model or self.model
        return self.CONTEXT_WINDOWS.get(model, 4096)
