"""Unit tests for LLM Service."""
import pytest
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from app.services.llm_service import LLMService
from app.services.llm.base_client import LLMModel


class TestLLMService:
    """Test LLM Service."""

    def test_singleton_pattern(self):
        """Test that LLMService is a singleton."""
        service1 = LLMService()
        service2 = LLMService()
        assert service1 is service2

    def test_initialization(self):
        """Test LLM service initialization."""
        service = LLMService()
        assert service._client is not None
        assert service._initialized is True

    @pytest.mark.asyncio
    async def test_generate_content(self):
        """Test content generation."""
        service = LLMService()
        
        # Mock the client
        with patch.object(service._client, 'generate', new_callable=AsyncMock) as mock_generate:
            mock_generate.return_value = MagicMock(
                content="Generated content",
                model="gpt-4",
                tokens_used=100,
                cost=0.01
            )
            
            result = await service.generate_content(
                prompt="Test prompt",
                model="gpt-4",
                temperature=0.7,
                max_tokens=2000
            )
            
            assert result == "Generated content"
            mock_generate.assert_called_once()

    @pytest.mark.asyncio
    async def test_generate_blog_post(self):
        """Test blog post generation."""
        service = LLMService()
        
        with patch.object(service._client, 'generate', new_callable=AsyncMock) as mock_generate:
            mock_generate.return_value = MagicMock(
                content="# Blog Post Title\n\nContent here...",
                model="gpt-4",
                tokens_used=500,
                cost=0.05
            )
            
            result = await service.generate_blog_post(
                topic="SEO Best Practices",
                keyword="SEO tips",
                word_count=2000
            )
            
            assert "content" in result
            assert result["content"] == "# Blog Post Title\n\nContent here..."

    @pytest.mark.asyncio
    async def test_optimize_content(self):
        """Test content optimization."""
        service = LLMService()
        
        with patch.object(service._client, 'generate', new_callable=AsyncMock) as mock_generate:
            mock_generate.return_value = MagicMock(
                content="1. Improve keyword placement\n2. Add more internal links",
                model="gpt-4",
                tokens_used=200,
                cost=0.02
            )
            
            result = await service.optimize_content(
                content="Original content",
                keywords=["keyword1", "keyword2"],
                ranking_position=5
            )
            
            assert "recommendations" in result

    @pytest.mark.asyncio
    async def test_generate_outreach_message(self):
        """Test outreach message generation."""
        service = LLMService()
        
        with patch.object(service._client, 'generate', new_callable=AsyncMock) as mock_generate:
            mock_generate.return_value = MagicMock(
                content="Hi, I found your article on...",
                model="gpt-4",
                tokens_used=150,
                cost=0.015
            )
            
            result = await service.generate_outreach_message(
                target_website="https://example.com",
                target_topic="Digital Marketing",
                our_website="https://oursite.com",
                our_content="Our guide",
                anchor_text="SEO guide"
            )
            
            assert result == "Hi, I found your article on..."

    @pytest.mark.asyncio
    async def test_generate_meta_description(self):
        """Test meta description generation."""
        service = LLMService()
        
        with patch.object(service._client, 'generate', new_callable=AsyncMock) as mock_generate:
            mock_generate.return_value = MagicMock(
                content="Description 1\nDescription 2\nDescription 3",
                model="gpt-4",
                tokens_used=100,
                cost=0.01
            )
            
            result = await service.generate_meta_description(
                title="My Page",
                summary="Page summary",
                keywords=["keyword1", "keyword2"]
            )
            
            assert isinstance(result, list)
            assert len(result) > 0

    @pytest.mark.asyncio
    async def test_analyze_keywords(self):
        """Test keyword analysis."""
        service = LLMService()
        
        with patch.object(service._client, 'generate', new_callable=AsyncMock) as mock_generate:
            mock_generate.return_value = MagicMock(
                content="Keyword analysis results...",
                model="gpt-4",
                tokens_used=300,
                cost=0.03
            )
            
            result = await service.analyze_keywords(
                keywords=["keyword1", "keyword2"],
                rankings={"keyword1": 5, "keyword2": 12},
                industry="Digital Marketing"
            )
            
            assert "analysis" in result

    @pytest.mark.asyncio
    async def test_get_seo_recommendations(self):
        """Test SEO recommendations."""
        service = LLMService()
        
        with patch.object(service._client, 'generate', new_callable=AsyncMock) as mock_generate:
            mock_generate.return_value = MagicMock(
                content="1. Improve page speed\n2. Add more internal links\n3. Optimize meta tags",
                model="gpt-4",
                tokens_used=200,
                cost=0.02
            )
            
            result = await service.get_seo_recommendations(
                rankings={"keyword1": 5},
                traffic_data={"organic_traffic": 1000},
                technical_issues=["slow speed"],
                content_gaps=["missing H1"]
            )
            
            assert isinstance(result, list)

    def test_count_tokens(self):
        """Test token counting."""
        service = LLMService()
        
        with patch.object(service._client, 'count_tokens', return_value=10) as mock_count:
            tokens = service.count_tokens("Test text", "gpt-4")
            
            assert tokens == 10
            mock_count.assert_called_once()

    def test_calculate_cost(self):
        """Test cost calculation."""
        service = LLMService()
        
        with patch.object(service._client, 'calculate_cost', return_value=0.01) as mock_calc:
            cost = service.calculate_cost(1000, "gpt-4")
            
            assert cost == 0.01
            mock_calc.assert_called_once()

    def test_get_cost_summary(self):
        """Test getting cost summary."""
        service = LLMService()
        
        with patch.object(service._client, 'get_cost_summary') as mock_summary:
            mock_summary.return_value = {
                "total_tokens": 1000,
                "total_cost": 0.10,
                "usage_by_model": {},
                "usage_count": 5
            }
            
            summary = service.get_cost_summary()
            
            assert summary["total_tokens"] == 1000
            assert summary["total_cost"] == 0.10

    def test_reset_cost_tracking(self):
        """Test resetting cost tracking."""
        service = LLMService()
        
        with patch.object(service._client, 'reset_cost_tracking') as mock_reset:
            service.reset_cost_tracking()
            mock_reset.assert_called_once()

    def test_get_available_models(self):
        """Test getting available models."""
        service = LLMService()
        
        with patch.object(service._client, 'get_available_models') as mock_models:
            mock_models.return_value = ["gpt-4", "gpt-3.5-turbo", "claude-3-opus-20240229"]
            
            models = service.get_available_models()
            
            assert "gpt-4" in models
            assert len(models) > 0


class TestLLMServiceIntegration:
    """Integration tests for LLM Service."""

    def test_service_initialization_with_env_vars(self):
        """Test service initialization with environment variables."""
        with patch.dict('os.environ', {
            'OPENAI_API_KEY': 'test-key',
            'ANTHROPIC_API_KEY': 'test-key',
            'LLM_DEFAULT_MODEL': 'gpt-4',
        }):
            service = LLMService()
            assert service._client is not None

    @pytest.mark.asyncio
    async def test_full_workflow(self):
        """Test a full workflow with multiple operations."""
        service = LLMService()
        
        with patch.object(service._client, 'generate', new_callable=AsyncMock) as mock_generate:
            mock_generate.return_value = MagicMock(
                content="Generated content",
                model="gpt-4",
                tokens_used=100,
                cost=0.01
            )
            
            # Generate content
            content = await service.generate_content(
                prompt="Test prompt",
                model="gpt-4"
            )
            assert content == "Generated content"
            
            # Count tokens
            with patch.object(service._client, 'count_tokens', return_value=100):
                tokens = service.count_tokens(content, "gpt-4")
                assert tokens == 100
            
            # Calculate cost
            with patch.object(service._client, 'calculate_cost', return_value=0.01):
                cost = service.calculate_cost(100, "gpt-4")
                assert cost == 0.01
