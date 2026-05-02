"""Unit tests for LLM Integration Layer."""
import pytest
from unittest.mock import Mock, AsyncMock, patch
from app.services.llm.base_client import (
    BaseLLMClient,
    LLMProvider,
    LLMModel,
    LLMRequest,
    LLMResponse,
)
from app.services.llm.openai_client import OpenAIClient
from app.services.llm.claude_client import ClaudeClient
from app.services.llm.token_counter import TokenCounter, CostTracker, TokenUsage
from app.services.llm.cache_manager import LLMCacheManager
from app.services.llm.prompt_engine import PromptEngine, PromptTemplate
from app.services.llm.unified_client import UnifiedLLMClient


class TestTokenCounter:
    """Test token counting utilities."""

    def test_estimate_tokens_gpt3(self):
        """Test token estimation for GPT-3.5."""
        text = "This is a test prompt for token counting."
        tokens = TokenCounter.estimate_tokens(text, "gpt-3.5-turbo")
        assert tokens > 0
        assert isinstance(tokens, int)

    def test_estimate_tokens_gpt4(self):
        """Test token estimation for GPT-4."""
        text = "This is a test prompt for token counting."
        tokens = TokenCounter.estimate_tokens(text, "gpt-4")
        assert tokens > 0
        assert isinstance(tokens, int)

    def test_estimate_cost_openai(self):
        """Test cost estimation for OpenAI."""
        cost = TokenCounter.estimate_cost(1000, "gpt-3.5-turbo", "openai")
        assert cost > 0
        assert isinstance(cost, float)

    def test_estimate_cost_anthropic(self):
        """Test cost estimation for Anthropic."""
        cost = TokenCounter.estimate_cost(1000, "claude-3-haiku-20240307", "anthropic")
        assert cost > 0
        assert isinstance(cost, float)

    def test_estimate_cost_unknown_model(self):
        """Test cost estimation with unknown model."""
        cost = TokenCounter.estimate_cost(1000, "unknown-model", "openai")
        assert cost >= 0


class TestCostTracker:
    """Test cost tracking."""

    def test_add_usage(self):
        """Test adding usage record."""
        tracker = CostTracker()
        usage = TokenUsage(
            model="gpt-4",
            input_tokens=100,
            output_tokens=200,
            total_tokens=300,
            cost=0.05,
        )
        tracker.add_usage(usage)

        assert tracker.total_tokens == 300
        assert tracker.total_cost == 0.05
        assert "gpt-4" in tracker.usage_by_model

    def test_get_usage_summary(self):
        """Test getting usage summary."""
        tracker = CostTracker()
        usage = TokenUsage(
            model="gpt-4",
            input_tokens=100,
            output_tokens=200,
            total_tokens=300,
            cost=0.05,
        )
        tracker.add_usage(usage)

        summary = tracker.get_usage_summary()
        assert summary["total_tokens"] == 300
        assert summary["total_cost"] == 0.05
        assert summary["usage_count"] == 1

    def test_reset(self):
        """Test resetting tracker."""
        tracker = CostTracker()
        usage = TokenUsage(
            model="gpt-4",
            input_tokens=100,
            output_tokens=200,
            total_tokens=300,
            cost=0.05,
        )
        tracker.add_usage(usage)
        tracker.reset()

        assert tracker.total_tokens == 0
        assert tracker.total_cost == 0.0
        assert len(tracker.usage_by_model) == 0


class TestLLMCacheManager:
    """Test LLM cache manager."""

    @pytest.mark.asyncio
    async def test_cache_key_generation(self):
        """Test cache key generation."""
        key1 = LLMCacheManager._generate_cache_key("prompt", "gpt-4")
        key2 = LLMCacheManager._generate_cache_key("prompt", "gpt-4")
        key3 = LLMCacheManager._generate_cache_key("different", "gpt-4")

        assert key1 == key2
        assert key1 != key3

    @pytest.mark.asyncio
    async def test_cache_set_and_get(self):
        """Test setting and getting cache."""
        cache = LLMCacheManager()
        response = {
            "content": "Test response",
            "model": "gpt-4",
            "tokens_used": 100,
            "cost": 0.01,
        }

        await cache.set("test prompt", "gpt-4", response)
        cached = await cache.get("test prompt", "gpt-4")

        assert cached is not None
        assert cached["content"] == "Test response"

    @pytest.mark.asyncio
    async def test_cache_miss(self):
        """Test cache miss."""
        cache = LLMCacheManager()
        cached = await cache.get("nonexistent", "gpt-4")
        assert cached is None

    @pytest.mark.asyncio
    async def test_cache_invalidation(self):
        """Test cache invalidation."""
        cache = LLMCacheManager()
        response = {
            "content": "Test response",
            "model": "gpt-4",
            "tokens_used": 100,
            "cost": 0.01,
        }

        await cache.set("test prompt", "gpt-4", response)
        await cache.invalidate("test prompt", "gpt-4")
        cached = await cache.get("test prompt", "gpt-4")

        assert cached is None


class TestPromptEngine:
    """Test prompt engineering framework."""

    def test_get_system_prompt_seo_expert(self):
        """Test getting SEO expert system prompt."""
        prompt = PromptEngine.get_system_prompt("seo_expert")
        assert "SEO" in prompt
        assert len(prompt) > 0

    def test_get_system_prompt_content_writer(self):
        """Test getting content writer system prompt."""
        prompt = PromptEngine.get_system_prompt("content_writer")
        assert "content" in prompt.lower()
        assert len(prompt) > 0

    def test_generate_prompt_blog_post(self):
        """Test generating blog post prompt."""
        prompt = PromptEngine.generate_prompt(
            PromptTemplate.BLOG_POST_GENERATION,
            topic="SEO Best Practices",
            keyword="SEO tips",
            word_count=2000,
        )
        assert "SEO Best Practices" in prompt
        assert "SEO tips" in prompt
        assert "2000" in prompt

    def test_generate_prompt_meta_description(self):
        """Test generating meta description prompt."""
        prompt = PromptEngine.generate_prompt(
            PromptTemplate.META_DESCRIPTION,
            title="My Page",
            summary="Page summary",
            keywords="keyword1, keyword2",
        )
        assert "My Page" in prompt
        assert "160 characters" in prompt

    def test_compose_prompts(self):
        """Test composing multiple prompts."""
        prompts = ["Prompt 1", "Prompt 2", "Prompt 3"]
        composed = PromptEngine.compose_prompts(prompts)
        assert "Prompt 1" in composed
        assert "Prompt 2" in composed
        assert "Prompt 3" in composed

    def test_add_context(self):
        """Test adding context to prompt."""
        prompt = "Original prompt"
        context = {"key1": "value1", "key2": "value2"}
        result = PromptEngine.add_context(prompt, context)
        assert "Original prompt" in result
        assert "key1" in result
        assert "value1" in result

    def test_add_constraints(self):
        """Test adding constraints to prompt."""
        prompt = "Original prompt"
        constraints = ["Constraint 1", "Constraint 2"]
        result = PromptEngine.add_constraints(prompt, constraints)
        assert "Original prompt" in result
        assert "Constraint 1" in result
        assert "Constraint 2" in result

    def test_add_examples(self):
        """Test adding examples to prompt."""
        prompt = "Original prompt"
        examples = [
            {"input": "Input 1", "output": "Output 1"},
            {"input": "Input 2", "output": "Output 2"},
        ]
        result = PromptEngine.add_examples(prompt, examples)
        assert "Original prompt" in result
        assert "Input 1" in result
        assert "Output 1" in result


class TestOpenAIClient:
    """Test OpenAI client."""

    def test_initialization(self):
        """Test OpenAI client initialization."""
        client = OpenAIClient("test-key")
        assert client.api_key == "test-key"
        assert client.model == LLMModel.GPT_4

    def test_get_provider(self):
        """Test getting provider."""
        client = OpenAIClient("test-key")
        assert client.get_provider() == LLMProvider.OPENAI

    def test_count_tokens(self):
        """Test token counting."""
        client = OpenAIClient("test-key")
        tokens = client.count_tokens("This is a test prompt")
        assert tokens > 0

    def test_calculate_cost(self):
        """Test cost calculation."""
        client = OpenAIClient("test-key")
        cost = client.calculate_cost(1000)
        assert cost > 0

    def test_get_context_window(self):
        """Test getting context window."""
        client = OpenAIClient("test-key")
        window = client.get_context_window(LLMModel.GPT_4)
        assert window == 8192


class TestClaudeClient:
    """Test Claude client."""

    def test_initialization(self):
        """Test Claude client initialization."""
        client = ClaudeClient("test-key")
        assert client.api_key == "test-key"
        assert client.model == LLMModel.CLAUDE_3_OPUS

    def test_get_provider(self):
        """Test getting provider."""
        client = ClaudeClient("test-key")
        assert client.get_provider() == LLMProvider.ANTHROPIC

    def test_count_tokens(self):
        """Test token counting."""
        client = ClaudeClient("test-key")
        tokens = client.count_tokens("This is a test prompt")
        assert tokens > 0

    def test_calculate_cost(self):
        """Test cost calculation."""
        client = ClaudeClient("test-key")
        cost = client.calculate_cost(100, 200)
        assert cost > 0

    def test_get_context_window(self):
        """Test getting context window."""
        client = ClaudeClient("test-key")
        window = client.get_context_window(LLMModel.CLAUDE_3_OPUS)
        assert window == 200000


class TestUnifiedLLMClient:
    """Test unified LLM client."""

    def test_initialization_with_openai(self):
        """Test initialization with OpenAI."""
        client = UnifiedLLMClient(openai_api_key="test-key")
        assert LLMProvider.OPENAI in client.clients

    def test_initialization_with_anthropic(self):
        """Test initialization with Anthropic."""
        client = UnifiedLLMClient(anthropic_api_key="test-key")
        assert LLMProvider.ANTHROPIC in client.clients

    def test_get_available_models_openai(self):
        """Test getting available models with OpenAI."""
        client = UnifiedLLMClient(openai_api_key="test-key")
        models = client.get_available_models()
        assert LLMModel.GPT_4 in models

    def test_get_available_models_anthropic(self):
        """Test getting available models with Anthropic."""
        client = UnifiedLLMClient(anthropic_api_key="test-key")
        models = client.get_available_models()
        assert LLMModel.CLAUDE_3_OPUS in models

    def test_count_tokens(self):
        """Test token counting."""
        client = UnifiedLLMClient(openai_api_key="test-key")
        tokens = client.count_tokens("Test prompt")
        assert tokens > 0

    def test_calculate_cost(self):
        """Test cost calculation."""
        client = UnifiedLLMClient(openai_api_key="test-key")
        cost = client.calculate_cost(1000)
        assert cost > 0

    def test_get_context_window(self):
        """Test getting context window."""
        client = UnifiedLLMClient(openai_api_key="test-key")
        window = client.get_context_window(LLMModel.GPT_4)
        assert window > 0

    def test_cost_summary(self):
        """Test cost summary."""
        client = UnifiedLLMClient(openai_api_key="test-key")
        summary = client.get_cost_summary()
        assert "total_tokens" in summary
        assert "total_cost" in summary

    def test_reset_cost_tracking(self):
        """Test resetting cost tracking."""
        client = UnifiedLLMClient(openai_api_key="test-key")
        client.reset_cost_tracking()
        summary = client.get_cost_summary()
        assert summary["total_tokens"] == 0
        assert summary["total_cost"] == 0.0


class TestLLMRequest:
    """Test LLM request."""

    def test_request_creation(self):
        """Test creating LLM request."""
        request = LLMRequest(
            prompt="Test prompt",
            model=LLMModel.GPT_4,
            temperature=0.7,
            max_tokens=2000,
        )
        assert request.prompt == "Test prompt"
        assert request.model == LLMModel.GPT_4
        assert request.temperature == 0.7
        assert request.max_tokens == 2000


class TestLLMResponse:
    """Test LLM response."""

    def test_response_creation(self):
        """Test creating LLM response."""
        response = LLMResponse(
            content="Generated content",
            model=LLMModel.GPT_4,
            provider=LLMProvider.OPENAI,
            tokens_used=100,
            cost=0.01,
        )
        assert response.content == "Generated content"
        assert response.model == LLMModel.GPT_4
        assert response.provider == LLMProvider.OPENAI
        assert response.tokens_used == 100
        assert response.cost == 0.01
