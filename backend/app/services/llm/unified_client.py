"""Unified LLM Client with Fallback Mechanisms."""
import logging
from typing import Optional, List, Dict, Any
from enum import Enum

from .base_client import BaseLLMClient, LLMProvider, LLMModel, LLMRequest, LLMResponse
from .openai_client import OpenAIClient
from .claude_client import ClaudeClient
from .cache_manager import LLMCacheManager
from .token_counter import CostTracker, TokenUsage

logger = logging.getLogger(__name__)


class FallbackStrategy(str, Enum):
    """Fallback strategies for LLM requests."""
    SEQUENTIAL = "sequential"  # Try each model in order
    COST_AWARE = "cost_aware"  # Choose based on cost threshold
    PERFORMANCE = "performance"  # Choose based on expected performance


class UnifiedLLMClient:
    """Unified LLM client with support for multiple providers and fallback mechanisms."""

    def __init__(
        self,
        openai_api_key: Optional[str] = None,
        anthropic_api_key: Optional[str] = None,
        default_model: str = LLMModel.GPT_4,
        fallback_models: Optional[List[str]] = None,
        cache_manager: Optional[LLMCacheManager] = None,
        cost_threshold: Optional[float] = None,
        fallback_strategy: FallbackStrategy = FallbackStrategy.SEQUENTIAL,
    ):
        """Initialize unified LLM client.
        
        Args:
            openai_api_key: OpenAI API key
            anthropic_api_key: Anthropic API key
            default_model: Default model to use
            fallback_models: List of fallback models in order
            cache_manager: Cache manager for responses
            cost_threshold: Maximum cost per request (optional)
            fallback_strategy: Strategy for fallback selection
        """
        self.default_model = default_model
        self.fallback_models = fallback_models or [
            LLMModel.GPT_4,
            LLMModel.CLAUDE_3_OPUS,
            LLMModel.GPT_3_5_TURBO,
        ]
        self.cache_manager = cache_manager or LLMCacheManager()
        self.cost_threshold = cost_threshold
        self.fallback_strategy = fallback_strategy
        self.cost_tracker = CostTracker()

        # Initialize clients
        self.clients: Dict[str, BaseLLMClient] = {}
        
        if openai_api_key:
            self.clients[LLMProvider.OPENAI] = OpenAIClient(openai_api_key)
            logger.info("OpenAI client initialized")
        
        if anthropic_api_key:
            self.clients[LLMProvider.ANTHROPIC] = ClaudeClient(anthropic_api_key)
            logger.info("Anthropic client initialized")

        if not self.clients:
            logger.warning("No LLM providers configured")

    def _get_provider_for_model(self, model: str) -> Optional[LLMProvider]:
        """Get provider for a model.
        
        Args:
            model: Model name
            
        Returns:
            LLMProvider or None
        """
        if model in [LLMModel.GPT_4, LLMModel.GPT_4_TURBO, LLMModel.GPT_3_5_TURBO]:
            return LLMProvider.OPENAI
        elif model in [LLMModel.CLAUDE_3_OPUS, LLMModel.CLAUDE_3_SONNET, LLMModel.CLAUDE_3_HAIKU]:
            return LLMProvider.ANTHROPIC
        return None

    def _get_client_for_model(self, model: str) -> Optional[BaseLLMClient]:
        """Get client for a model.
        
        Args:
            model: Model name
            
        Returns:
            LLMClient or None
        """
        provider = self._get_provider_for_model(model)
        if provider and provider in self.clients:
            return self.clients[provider]
        return None

    async def generate(
        self,
        request: LLMRequest,
        use_cache: bool = True,
        use_fallback: bool = True,
    ) -> LLMResponse:
        """Generate text using LLM with fallback support.
        
        Args:
            request: LLM request
            use_cache: Whether to use caching
            use_fallback: Whether to use fallback models
            
        Returns:
            LLMResponse
        """
        # Check cache first
        if use_cache:
            cached = await self.cache_manager.get(
                request.prompt,
                request.model or self.default_model,
                request.system_prompt
            )
            if cached:
                logger.info(f"Using cached response for model {request.model or self.default_model}")
                return LLMResponse(**cached)

        # Try primary model
        model = request.model or self.default_model
        client = self._get_client_for_model(model)

        if client:
            try:
                response = await client.generate(request)
                
                # Track cost
                usage = TokenUsage(
                    model=model,
                    input_tokens=response.metadata.get("prompt_tokens", 0) if response.metadata else 0,
                    output_tokens=response.metadata.get("completion_tokens", 0) if response.metadata else 0,
                    total_tokens=response.tokens_used,
                    cost=response.cost,
                )
                self.cost_tracker.add_usage(usage)

                # Check cost threshold
                if self.cost_threshold and response.cost > self.cost_threshold:
                    logger.warning(
                        f"Cost threshold exceeded: ${response.cost:.4f} > ${self.cost_threshold:.4f}"
                    )

                # Cache response
                if use_cache:
                    await self.cache_manager.set(
                        request.prompt,
                        model,
                        {
                            "content": response.content,
                            "model": response.model,
                            "provider": response.provider.value,
                            "tokens_used": response.tokens_used,
                            "cost": response.cost,
                            "stop_reason": response.stop_reason,
                            "metadata": response.metadata,
                        },
                        request.system_prompt
                    )

                logger.info(f"Generated response using {model}")
                return response

            except Exception as e:
                logger.error(f"Generation failed with {model}: {str(e)}")
                if not use_fallback:
                    raise

        # Try fallback models
        if use_fallback:
            logger.info(f"Attempting fallback models: {self.fallback_models}")
            
            for fallback_model in self.fallback_models:
                if fallback_model == model:
                    continue

                fallback_client = self._get_client_for_model(fallback_model)
                if not fallback_client:
                    continue

                try:
                    request.model = fallback_model
                    response = await fallback_client.generate(request)
                    
                    # Track cost
                    usage = TokenUsage(
                        model=fallback_model,
                        input_tokens=response.metadata.get("prompt_tokens", 0) if response.metadata else 0,
                        output_tokens=response.metadata.get("completion_tokens", 0) if response.metadata else 0,
                        total_tokens=response.tokens_used,
                        cost=response.cost,
                    )
                    self.cost_tracker.add_usage(usage)

                    logger.info(f"Generated response using fallback model {fallback_model}")
                    return response

                except Exception as e:
                    logger.error(f"Fallback generation failed with {fallback_model}: {str(e)}")
                    continue

        raise Exception("All LLM providers failed")

    async def stream_generate(
        self,
        request: LLMRequest,
        use_fallback: bool = True,
    ):
        """Stream text generation with fallback support.
        
        Args:
            request: LLM request
            use_fallback: Whether to use fallback models
            
        Yields:
            Chunks of generated text
        """
        model = request.model or self.default_model
        client = self._get_client_for_model(model)

        if client:
            try:
                async for chunk in client.stream_generate(request):
                    yield chunk
                return
            except Exception as e:
                logger.error(f"Streaming failed with {model}: {str(e)}")
                if not use_fallback:
                    raise

        # Try fallback models
        if use_fallback:
            logger.info(f"Attempting fallback models for streaming: {self.fallback_models}")
            
            for fallback_model in self.fallback_models:
                if fallback_model == model:
                    continue

                fallback_client = self._get_client_for_model(fallback_model)
                if not fallback_client:
                    continue

                try:
                    request.model = fallback_model
                    async for chunk in fallback_client.stream_generate(request):
                        yield chunk
                    return
                except Exception as e:
                    logger.error(f"Fallback streaming failed with {fallback_model}: {str(e)}")
                    continue

        raise Exception("All LLM providers failed for streaming")

    def count_tokens(self, text: str, model: Optional[str] = None) -> int:
        """Count tokens in text.
        
        Args:
            text: Text to count tokens for
            model: Model to use (uses default if not specified)
            
        Returns:
            Number of tokens
        """
        model = model or self.default_model
        client = self._get_client_for_model(model)
        
        if client:
            return client.count_tokens(text, model)
        
        # Fallback: rough estimate
        return len(text) // 4

    def calculate_cost(self, tokens: int, model: Optional[str] = None) -> float:
        """Calculate cost for tokens.
        
        Args:
            tokens: Number of tokens
            model: Model to use (uses default if not specified)
            
        Returns:
            Cost in USD
        """
        model = model or self.default_model
        client = self._get_client_for_model(model)
        
        if client:
            return client.calculate_cost(tokens, model)
        
        return 0.0

    def get_cost_summary(self) -> Dict[str, Any]:
        """Get cost tracking summary.
        
        Returns:
            Dictionary with cost summary
        """
        return self.cost_tracker.get_usage_summary()

    def reset_cost_tracking(self) -> None:
        """Reset cost tracking."""
        self.cost_tracker.reset()
        logger.info("Cost tracking reset")

    def get_available_models(self) -> List[str]:
        """Get list of available models.
        
        Returns:
            List of available model names
        """
        models = []
        
        if LLMProvider.OPENAI in self.clients:
            models.extend([
                LLMModel.GPT_4,
                LLMModel.GPT_4_TURBO,
                LLMModel.GPT_3_5_TURBO,
            ])
        
        if LLMProvider.ANTHROPIC in self.clients:
            models.extend([
                LLMModel.CLAUDE_3_OPUS,
                LLMModel.CLAUDE_3_SONNET,
                LLMModel.CLAUDE_3_HAIKU,
            ])
        
        return models

    def get_context_window(self, model: Optional[str] = None) -> int:
        """Get context window for model.
        
        Args:
            model: Model to get context window for
            
        Returns:
            Context window size in tokens
        """
        model = model or self.default_model
        client = self._get_client_for_model(model)
        
        if client:
            return client.get_context_window(model)
        
        return 4096
