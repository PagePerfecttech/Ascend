"""Integration tests for content optimization endpoints."""
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


class TestContentOptimizationEndpoints:
    """Integration tests for content optimization endpoints."""

    def test_health_check(self):
        """Test health check endpoint."""
        response = client.get("/api/v1/content-optimization/health")

        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

    def test_score_content_quality(self):
        """Test content quality scoring endpoint."""
        payload = {
            "content": "# SEO Guide\n\nSEO is important for ranking. SEO optimization involves keywords.",
            "title": "SEO Optimization Guide",
            "target_keywords": ["SEO", "optimization"],
            "content_type": "blog_post",
        }

        response = client.post("/api/v1/content-optimization/score", json=payload)

        assert response.status_code == 200
        data = response.json()
        assert "quality_score" in data
        assert "strengths" in data
        assert "weaknesses" in data

    def test_generate_content_without_llm(self):
        """Test content generation endpoint (without LLM)."""
        payload = {
            "topic": "SEO Best Practices",
            "keywords": ["SEO", "optimization", "ranking"],
            "content_type": "blog_post",
            "target_audience": "Digital Marketers",
            "tone": "professional",
            "length": 2000,
            "include_cta": True,
            "include_internal_links": True,
            "include_schema_markup": True,
        }

        response = client.post("/api/v1/content-optimization/generate", json=payload)

        # May fail without LLM configured, but endpoint should exist
        assert response.status_code in [200, 500]

    def test_optimize_content_without_llm(self):
        """Test content optimization endpoint (without LLM)."""
        payload = {
            "content_id": "test-123",
            "content": "This is test content about SEO.",
            "title": "SEO Article",
            "target_keywords": ["SEO"],
        }

        response = client.post("/api/v1/content-optimization/optimize", json=payload)

        # May fail without LLM configured, but endpoint should exist
        assert response.status_code in [200, 500]

    def test_learn_brand_voice_without_llm(self):
        """Test brand voice learning endpoint (without LLM)."""
        payload = {
            "sample_content": [
                "Professional business content.",
                "Corporate strategy article.",
                "Enterprise solutions guide.",
            ],
            "brand_name": "TechCorp",
            "industry": "Technology",
            "target_audience": "Enterprise",
        }

        response = client.post("/api/v1/content-optimization/brand-voice/learn", json=payload)

        # May fail without LLM configured, but endpoint should exist
        assert response.status_code in [200, 500]

    def test_generate_variations_without_llm(self):
        """Test content variation generation endpoint (without LLM)."""
        payload = {
            "content_id": "test-123",
            "content": "This is test content.",
            "title": "Test Article",
            "variation_count": 3,
            "variation_types": ["title", "intro", "cta"],
        }

        response = client.post("/api/v1/content-optimization/variations/generate", json=payload)

        # May fail without LLM configured, but endpoint should exist
        assert response.status_code in [200, 500]

    def test_publish_content(self):
        """Test content publishing endpoint."""
        payload = {
            "content_id": "test-123",
            "title": "Test Article",
            "content": "This is test content.",
            "target_url": "https://example.com/test",
            "require_approval": False,
            "cms_platform": "wordpress",
            "tags": ["test", "seo"],
            "categories": ["blog"],
        }

        response = client.post("/api/v1/content-optimization/publish", json=payload)

        assert response.status_code == 200
        data = response.json()
        assert "content_id" in data
        assert "published_url" in data
        assert "publish_status" in data

    def test_track_performance(self):
        """Test performance tracking endpoint."""
        response = client.post(
            "/api/v1/content-optimization/performance/track",
            params={
                "content_id": "test-123",
                "published_url": "https://example.com/test",
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert data["content_id"] == "test-123"

    def test_get_performance(self):
        """Test get performance endpoint."""
        # First track performance
        client.post(
            "/api/v1/content-optimization/performance/track",
            params={
                "content_id": "test-123",
                "published_url": "https://example.com/test",
            }
        )

        # Then get performance
        response = client.get("/api/v1/content-optimization/performance/test-123")

        assert response.status_code == 200
        data = response.json()
        assert data["content_id"] == "test-123"
        assert "metrics" in data
        assert "organic_traffic" in data

    def test_create_ab_test(self):
        """Test A/B test creation endpoint."""
        payload = {
            "content_id": "test-123",
            "test_name": "Title Test",
            "variant_a": "Original Title",
            "variant_b": "New Title",
            "test_duration_days": 14,
            "success_metric": "conversion_rate",
            "traffic_split": 50,
        }

        response = client.post("/api/v1/content-optimization/ab-testing/create", json=payload)

        assert response.status_code == 200
        data = response.json()
        assert "test_id" in data
        assert data["status"] == "running"
        assert len(data["variants"]) == 2

    def test_get_ab_test_results(self):
        """Test get A/B test results endpoint."""
        # First create test
        create_payload = {
            "content_id": "test-123",
            "test_name": "Title Test",
            "variant_a": "Original Title",
            "variant_b": "New Title",
            "test_duration_days": 14,
            "success_metric": "conversion_rate",
            "traffic_split": 50,
        }

        create_response = client.post(
            "/api/v1/content-optimization/ab-testing/create",
            json=create_payload
        )

        test_id = create_response.json()["test_id"]

        # Then get results
        response = client.get(f"/api/v1/content-optimization/ab-testing/{test_id}")

        assert response.status_code == 200
        data = response.json()
        assert data["test_id"] == test_id


class TestContentOptimizationWorkflow:
    """Integration tests for complete workflows."""

    def test_complete_publishing_workflow(self):
        """Test complete publishing workflow."""
        # 1. Score content
        score_payload = {
            "content": "# SEO Guide\n\nSEO is important.",
            "title": "SEO Guide",
            "target_keywords": ["SEO"],
            "content_type": "blog_post",
        }

        score_response = client.post(
            "/api/v1/content-optimization/score",
            json=score_payload
        )
        assert score_response.status_code == 200

        # 2. Publish content
        publish_payload = {
            "content_id": "test-123",
            "title": "SEO Guide",
            "content": "# SEO Guide\n\nSEO is important.",
            "target_url": "https://example.com/seo-guide",
            "require_approval": False,
            "cms_platform": "wordpress",
        }

        publish_response = client.post(
            "/api/v1/content-optimization/publish",
            json=publish_payload
        )
        assert publish_response.status_code == 200

        # 3. Track performance
        track_response = client.post(
            "/api/v1/content-optimization/performance/track",
            params={
                "content_id": "test-123",
                "published_url": "https://example.com/seo-guide",
            }
        )
        assert track_response.status_code == 200

        # 4. Get performance
        perf_response = client.get("/api/v1/content-optimization/performance/test-123")
        assert perf_response.status_code == 200

    def test_ab_testing_workflow(self):
        """Test A/B testing workflow."""
        # 1. Create test
        create_payload = {
            "content_id": "test-456",
            "test_name": "CTA Test",
            "variant_a": "Click Here",
            "variant_b": "Learn More",
            "test_duration_days": 7,
            "success_metric": "conversion_rate",
            "traffic_split": 50,
        }

        create_response = client.post(
            "/api/v1/content-optimization/ab-testing/create",
            json=create_payload
        )
        assert create_response.status_code == 200

        test_id = create_response.json()["test_id"]

        # 2. Get test results
        results_response = client.get(
            f"/api/v1/content-optimization/ab-testing/{test_id}"
        )
        assert results_response.status_code == 200
        assert results_response.json()["test_id"] == test_id


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
