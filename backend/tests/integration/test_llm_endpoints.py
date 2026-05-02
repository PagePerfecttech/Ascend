"""Integration tests for LLM API endpoints."""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock, MagicMock
from main import app

client = TestClient(app)


class TestLLMEndpoints:
    """Test LLM API endpoints."""

    def test_health_check(self):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

    @patch('app.services.llm_service.llm_service.generate_content', new_callable=AsyncMock)
    def test_generate_text_endpoint(self, mock_generate):
        """Test text generation endpoint."""
        mock_generate.return_value = "Generated text"
        
        response = client.post(
            "/api/v1/llm/generate",
            json={
                "prompt": "Test prompt",
                "model": "gpt-4",
                "temperature": 0.7,
                "max_tokens": 2000,
                "use_cache": True
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "content" in data
        assert data["model"] == "gpt-4"

    @patch('app.services.llm_service.llm_service.generate_blog_post', new_callable=AsyncMock)
    def test_blog_post_endpoint(self, mock_generate):
        """Test blog post generation endpoint."""
        mock_generate.return_value = {
            "content": "# Blog Post\n\nContent here..."
        }
        
        response = client.post(
            "/api/v1/llm/blog-post",
            json={
                "topic": "SEO Best Practices",
                "keyword": "SEO tips",
                "word_count": 2000
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "content" in data
        assert "title" in data
        assert "meta_description" in data

    @patch('app.services.llm_service.llm_service.optimize_content', new_callable=AsyncMock)
    def test_optimize_content_endpoint(self, mock_optimize):
        """Test content optimization endpoint."""
        mock_optimize.return_value = {
            "recommendations": "1. Improve keyword placement\n2. Add internal links"
        }
        
        response = client.post(
            "/api/v1/llm/optimize-content",
            json={
                "content": "Original content",
                "keywords": ["keyword1", "keyword2"],
                "ranking_position": 5
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "recommendations" in data

    @patch('app.services.llm_service.llm_service.generate_outreach_message', new_callable=AsyncMock)
    def test_outreach_message_endpoint(self, mock_generate):
        """Test outreach message generation endpoint."""
        mock_generate.return_value = "Hi, I found your article..."
        
        response = client.post(
            "/api/v1/llm/outreach-message",
            json={
                "target_website": "https://example.com",
                "target_topic": "Digital Marketing",
                "our_website": "https://oursite.com",
                "our_content": "Our guide",
                "anchor_text": "SEO guide"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data

    @patch('app.services.llm_service.llm_service.generate_meta_description', new_callable=AsyncMock)
    def test_meta_descriptions_endpoint(self, mock_generate):
        """Test meta description generation endpoint."""
        mock_generate.return_value = [
            "Description 1",
            "Description 2",
            "Description 3"
        ]
        
        response = client.post(
            "/api/v1/llm/meta-descriptions",
            json={
                "title": "My Page",
                "summary": "Page summary",
                "keywords": ["keyword1", "keyword2"]
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "descriptions" in data
        assert len(data["descriptions"]) > 0

    @patch('app.services.llm_service.llm_service.analyze_keywords', new_callable=AsyncMock)
    def test_analyze_keywords_endpoint(self, mock_analyze):
        """Test keyword analysis endpoint."""
        mock_analyze.return_value = {
            "analysis": "Keyword analysis results..."
        }
        
        response = client.post(
            "/api/v1/llm/analyze-keywords",
            json={
                "keywords": ["keyword1", "keyword2"],
                "rankings": {"keyword1": 5, "keyword2": 12},
                "industry": "Digital Marketing"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "analysis" in data

    @patch('app.services.llm_service.llm_service.get_seo_recommendations', new_callable=AsyncMock)
    def test_seo_recommendations_endpoint(self, mock_recommend):
        """Test SEO recommendations endpoint."""
        mock_recommend.return_value = [
            "1. Improve page speed",
            "2. Add internal links",
            "3. Optimize meta tags"
        ]
        
        response = client.post(
            "/api/v1/llm/seo-recommendations",
            json={
                "rankings": {"keyword1": 5},
                "traffic_data": {"organic_traffic": 1000},
                "technical_issues": ["slow speed"],
                "content_gaps": ["missing H1"]
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "recommendations" in data

    @patch('app.services.llm_service.llm_service.count_tokens')
    def test_count_tokens_endpoint(self, mock_count):
        """Test token counting endpoint."""
        mock_count.return_value = 10
        
        response = client.post(
            "/api/v1/llm/count-tokens",
            json={
                "text": "Test text",
                "model": "gpt-4"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "tokens" in data
        assert data["tokens"] == 10

    @patch('app.services.llm_service.llm_service.calculate_cost')
    def test_calculate_cost_endpoint(self, mock_calc):
        """Test cost calculation endpoint."""
        mock_calc.return_value = 0.01
        
        response = client.post(
            "/api/v1/llm/calculate-cost",
            json={
                "tokens": 1000,
                "model": "gpt-4"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "cost" in data
        assert data["cost"] == 0.01

    @patch('app.services.llm_service.llm_service.get_cost_summary')
    def test_cost_summary_endpoint(self, mock_summary):
        """Test cost summary endpoint."""
        mock_summary.return_value = {
            "total_tokens": 1000,
            "total_cost": 0.10,
            "usage_by_model": {},
            "usage_count": 5
        }
        
        response = client.get("/api/v1/llm/cost-summary")
        
        assert response.status_code == 200
        data = response.json()
        assert "total_tokens" in data
        assert "total_cost" in data

    @patch('app.services.llm_service.llm_service.reset_cost_tracking')
    def test_reset_cost_tracking_endpoint(self, mock_reset):
        """Test cost tracking reset endpoint."""
        response = client.post("/api/v1/llm/reset-cost-tracking")
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data

    @patch('app.services.llm_service.llm_service.get_available_models')
    def test_available_models_endpoint(self, mock_models):
        """Test available models endpoint."""
        mock_models.return_value = [
            "gpt-4",
            "gpt-3.5-turbo",
            "claude-3-opus-20240229"
        ]
        
        response = client.get("/api/v1/llm/available-models")
        
        assert response.status_code == 200
        data = response.json()
        assert "models" in data
        assert len(data["models"]) > 0


class TestLLMEndpointValidation:
    """Test LLM endpoint input validation."""

    def test_generate_text_missing_prompt(self):
        """Test text generation with missing prompt."""
        response = client.post(
            "/api/v1/llm/generate",
            json={
                "model": "gpt-4",
                "temperature": 0.7
            }
        )
        
        assert response.status_code == 422  # Validation error

    def test_blog_post_missing_topic(self):
        """Test blog post generation with missing topic."""
        response = client.post(
            "/api/v1/llm/blog-post",
            json={
                "keyword": "SEO tips",
                "word_count": 2000
            }
        )
        
        assert response.status_code == 422

    def test_optimize_content_missing_keywords(self):
        """Test content optimization with missing keywords."""
        response = client.post(
            "/api/v1/llm/optimize-content",
            json={
                "content": "Original content",
                "ranking_position": 5
            }
        )
        
        assert response.status_code == 422

    def test_count_tokens_missing_text(self):
        """Test token counting with missing text."""
        response = client.post(
            "/api/v1/llm/count-tokens",
            json={
                "model": "gpt-4"
            }
        )
        
        assert response.status_code == 422

    def test_calculate_cost_missing_tokens(self):
        """Test cost calculation with missing tokens."""
        response = client.post(
            "/api/v1/llm/calculate-cost",
            json={
                "model": "gpt-4"
            }
        )
        
        assert response.status_code == 422

    def test_invalid_temperature(self):
        """Test text generation with invalid temperature."""
        response = client.post(
            "/api/v1/llm/generate",
            json={
                "prompt": "Test",
                "temperature": 3.0  # Out of range
            }
        )
        
        assert response.status_code == 422

    def test_invalid_max_tokens(self):
        """Test text generation with invalid max_tokens."""
        response = client.post(
            "/api/v1/llm/generate",
            json={
                "prompt": "Test",
                "max_tokens": 0  # Invalid
            }
        )
        
        assert response.status_code == 422


class TestLLMEndpointErrorHandling:
    """Test LLM endpoint error handling."""

    @patch('app.services.llm_service.llm_service.generate_content', new_callable=AsyncMock)
    def test_generate_text_error(self, mock_generate):
        """Test text generation error handling."""
        mock_generate.side_effect = Exception("API Error")
        
        response = client.post(
            "/api/v1/llm/generate",
            json={
                "prompt": "Test prompt",
                "model": "gpt-4"
            }
        )
        
        assert response.status_code == 500
        data = response.json()
        assert "detail" in data

    @patch('app.services.llm_service.llm_service.generate_blog_post', new_callable=AsyncMock)
    def test_blog_post_error(self, mock_generate):
        """Test blog post generation error handling."""
        mock_generate.side_effect = Exception("Generation failed")
        
        response = client.post(
            "/api/v1/llm/blog-post",
            json={
                "topic": "SEO",
                "keyword": "SEO tips",
                "word_count": 2000
            }
        )
        
        assert response.status_code == 500

    @patch('app.services.llm_service.llm_service.count_tokens')
    def test_count_tokens_error(self, mock_count):
        """Test token counting error handling."""
        mock_count.side_effect = Exception("Counting failed")
        
        response = client.post(
            "/api/v1/llm/count-tokens",
            json={
                "text": "Test",
                "model": "gpt-4"
            }
        )
        
        assert response.status_code == 500
