"""Integration tests for keyword research endpoints."""
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


class TestKeywordResearchEndpoints:
    """Tests for keyword research API endpoints."""

    def test_health_check(self):
        """Test health check endpoint."""
        response = client.get("/api/v1/keyword-research/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

    def test_keyword_difficulty_endpoint(self):
        """Test keyword difficulty calculation endpoint."""
        request_data = {
            "keywords": ["seo", "seo tools", "best seo tools for beginners"]
        }
        response = client.post("/api/v1/keyword-research/difficulty", json=request_data)
        assert response.status_code == 200
        data = response.json()
        assert "keywords" in data
        assert "average_difficulty" in data
        assert len(data["keywords"]) == 3

    def test_keyword_clustering_endpoint(self):
        """Test keyword clustering endpoint."""
        request_data = {
            "keywords": ["seo", "seo tools", "seo software", "marketing", "digital marketing"],
            "clustering_method": "semantic"
        }
        response = client.post("/api/v1/keyword-research/clustering", json=request_data)
        assert response.status_code == 200
        data = response.json()
        assert "clusters" in data
        assert "cluster_count" in data
        assert data["cluster_count"] > 0

    def test_keyword_gap_analysis_endpoint(self):
        """Test keyword gap analysis endpoint."""
        request_data = {
            "target_keywords": ["seo", "seo tools"],
            "competitor_keywords": ["seo", "seo tools", "seo software", "seo services"]
        }
        response = client.post("/api/v1/keyword-research/gap-analysis", json=request_data)
        assert response.status_code == 200
        data = response.json()
        assert "target_keywords_count" in data
        assert "competitor_keywords_count" in data
        assert "gap_keywords_count" in data
        assert "opportunity_score" in data

    def test_keyword_metrics_endpoint(self):
        """Test keyword metrics endpoint."""
        request_data = {"keyword": "seo"}
        response = client.post("/api/v1/keyword-research/metrics", json=request_data)
        assert response.status_code == 200
        data = response.json()
        assert data["keyword"] == "seo"
        assert "search_volume" in data
        assert "keyword_difficulty" in data
        assert "is_long_tail" in data
        assert "is_question_keyword" in data

    def test_long_tail_keywords_endpoint(self):
        """Test long-tail keywords endpoint."""
        response = client.get("/api/v1/keyword-research/long-tail/seo?limit=10")
        assert response.status_code == 200
        data = response.json()
        assert "seed_keyword" in data
        assert "long_tail_keywords" in data
        assert "count" in data

    def test_question_keywords_endpoint(self):
        """Test question keywords endpoint."""
        response = client.get("/api/v1/keyword-research/questions/seo?limit=10")
        assert response.status_code == 200
        data = response.json()
        assert "seed_keyword" in data
        assert "question_keywords" in data
        assert "count" in data

    def test_keyword_research_endpoint(self):
        """Test comprehensive keyword research endpoint."""
        request_data = {
            "seed_keywords": ["seo"],
            "target_domain": "example.com",
            "include_long_tail": True,
            "include_questions": True,
            "include_clustering": True,
            "include_trends": False,
            "include_gap_analysis": False,
            "max_keywords": 50
        }
        response = client.post("/api/v1/keyword-research/research", json=request_data)
        assert response.status_code == 200
        data = response.json()
        assert "seed_keywords" in data
        assert "discovered_keywords" in data
        assert "long_tail_keywords" in data
        assert "question_keywords" in data
        assert "keyword_clusters" in data
        assert "total_keywords_discovered" in data
        assert "opportunity_score" in data
        assert "recommendations" in data

    def test_keyword_difficulty_invalid_request(self):
        """Test keyword difficulty with invalid request."""
        request_data = {"keywords": []}
        response = client.post("/api/v1/keyword-research/difficulty", json=request_data)
        # Should handle empty list gracefully
        assert response.status_code in [200, 400]

    def test_keyword_clustering_invalid_method(self):
        """Test keyword clustering with invalid method."""
        request_data = {
            "keywords": ["seo", "marketing"],
            "clustering_method": "invalid_method"
        }
        response = client.post("/api/v1/keyword-research/clustering", json=request_data)
        # Should fall back to semantic clustering
        assert response.status_code == 200

    def test_gap_analysis_empty_keywords(self):
        """Test gap analysis with empty keywords."""
        request_data = {
            "target_keywords": [],
            "competitor_keywords": []
        }
        response = client.post("/api/v1/keyword-research/gap-analysis", json=request_data)
        assert response.status_code == 200
        data = response.json()
        assert data["gap_keywords_count"] == 0

    def test_long_tail_keywords_limit_validation(self):
        """Test long-tail keywords with limit validation."""
        response = client.get("/api/v1/keyword-research/long-tail/seo?limit=150")
        # Should cap at 100
        assert response.status_code in [200, 422]

    def test_question_keywords_limit_validation(self):
        """Test question keywords with limit validation."""
        response = client.get("/api/v1/keyword-research/questions/seo?limit=150")
        # Should cap at 100
        assert response.status_code in [200, 422]
