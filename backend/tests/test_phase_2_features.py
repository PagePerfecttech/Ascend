"""Tests for Phase 2 features: Parallel execution, crawling, AEO, vault."""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime

from app.agents.orchestration.parallel_orchestrator import ParallelOrchestrator, ExecutionMetrics
from app.services.crawling.firecrawl_client import FirecrawlClient
from app.services.seo_analysis.aeo_analyzer import AEOAnalyzer
from app.services.knowledge.vault_manager import KnowledgeVault


class TestParallelOrchestrator:
    """Test parallel agent orchestration."""
    
    @pytest.fixture
    def orchestrator(self):
        """Create orchestrator instance."""
        return ParallelOrchestrator(max_workers=6)
    
    @pytest.mark.asyncio
    async def test_parallel_execution(self, orchestrator):
        """Test parallel execution of agents."""
        goal_id = "test-goal-123"
        url = "https://example.com"
        
        # Execute all agents in parallel
        results = await orchestrator.execute_all_agents(goal_id, url)
        
        assert results is not None
        assert "technical" in results
        assert "on_page" in results
        assert "keyword" in results
        assert "content" in results
        assert "backlink" in results
        assert "competitor" in results
        assert "execution_time" in results
    
    @pytest.mark.asyncio
    async def test_execution_metrics(self, orchestrator):
        """Test execution metrics tracking."""
        metrics = ExecutionMetrics()
        
        # Record some metrics
        metrics.record_agent_execution("technical", 1.5, "success")
        metrics.record_agent_execution("on_page", 1.2, "success")
        metrics.record_agent_execution("keyword", 2.0, "success")
        
        # Get metrics
        all_metrics = metrics.get_metrics()
        
        assert all_metrics["total_execution_time"] == pytest.approx(4.7, 0.1)
        assert all_metrics["max_agent_time"] == 2.0
        assert all_metrics["min_agent_time"] == 1.2
        assert len(all_metrics["agent_metrics"]) == 3
    
    def test_orchestrator_close(self, orchestrator):
        """Test orchestrator cleanup."""
        orchestrator.close()
        # Should not raise any errors


class TestFirecrawlClient:
    """Test Firecrawl integration."""
    
    @pytest.fixture
    def client(self):
        """Create Firecrawl client."""
        return FirecrawlClient()
    
    @pytest.mark.asyncio
    async def test_crawl_website(self, client):
        """Test website crawling."""
        url = "https://example.com"
        
        result = await client.crawl_website(url)
        
        assert result is not None
        assert "status" in result
        assert "pages" in result
        assert "total_pages" in result
        assert len(result["pages"]) > 0
    
    @pytest.mark.asyncio
    async def test_extract_page_data(self, client):
        """Test page data extraction."""
        url = "https://example.com"
        
        page_data = await client.extract_page_data(url)
        
        assert page_data is not None
        assert page_data["url"] == url
        assert "title" in page_data
        assert "content" in page_data
        assert "links" in page_data
        assert "images" in page_data
    
    @pytest.mark.asyncio
    async def test_check_broken_links(self, client):
        """Test broken link detection."""
        url = "https://example.com"
        
        broken_links = await client.check_broken_links(url)
        
        assert isinstance(broken_links, list)
        # Mock returns some broken links
        if broken_links:
            assert "url" in broken_links[0]
            assert "status_code" in broken_links[0]
    
    @pytest.mark.asyncio
    async def test_extract_schema(self, client):
        """Test schema extraction."""
        url = "https://example.com"
        
        schemas = await client.extract_schema(url)
        
        assert isinstance(schemas, list)
        # Mock returns some schemas
        if schemas:
            assert "@type" in schemas[0]


class TestAEOAnalyzer:
    """Test AEO analysis."""
    
    @pytest.fixture
    def analyzer(self):
        """Create AEO analyzer."""
        return AEOAnalyzer()
    
    @pytest.mark.asyncio
    async def test_aeo_analysis(self, analyzer):
        """Test AEO analysis."""
        content = """
        What is SEO? SEO stands for Search Engine Optimization.
        It is the practice of optimizing your website to rank higher in search results.
        According to research, SEO can increase organic traffic by up to 300%.
        Studies show that 93% of online experiences begin with a search engine.
        """
        url = "https://example.com"
        
        result = await analyzer.analyze(content, url)
        
        assert result is not None
        assert "aeo_score" in result
        assert "featured_snippet_ready" in result
        assert "knowledge_panel_ready" in result
        assert "chatgpt_optimized" in result
        assert "perplexity_optimized" in result
        assert "gemini_optimized" in result
        assert "recommendations" in result
    
    @pytest.mark.asyncio
    async def test_featured_snippet_check(self, analyzer):
        """Test featured snippet readiness."""
        content = "SEO is the practice of optimizing websites for search engines."
        
        result = await analyzer.analyze(content, "https://example.com")
        
        assert "featured_snippet_ready" in result
        assert "score" in result["featured_snippet_ready"]
    
    @pytest.mark.asyncio
    async def test_aeo_score_calculation(self, analyzer):
        """Test AEO score calculation."""
        content = """
        What is digital marketing?
        Digital marketing is the use of digital channels to promote products or services.
        According to recent studies, digital marketing ROI is 5.5x higher than traditional marketing.
        """
        
        result = await analyzer.analyze(content, "https://example.com")
        
        assert 0 <= result["aeo_score"] <= 100
    
    @pytest.mark.asyncio
    async def test_aeo_recommendations(self, analyzer):
        """Test AEO recommendations."""
        content = "Short content"
        
        result = await analyzer.analyze(content, "https://example.com")
        
        assert isinstance(result["recommendations"], list)
        assert len(result["recommendations"]) > 0


class TestKnowledgeVault:
    """Test knowledge vault."""
    
    @pytest.fixture
    def vault(self, tmp_path):
        """Create vault instance with temp directory."""
        return KnowledgeVault(str(tmp_path / "vault"))
    
    def test_save_audit(self, vault):
        """Test saving audit to vault."""
        audit_id = "audit-123"
        analysis = {
            "composite_score": 78,
            "grade": "C",
            "executive_summary": "Test summary",
            "findings": [{"title": "Finding 1", "description": "Description 1"}],
            "recommendations": [{"title": "Rec 1", "description": "Description 1"}],
            "component_scores": {"technical": 85, "on_page": 75},
        }
        
        path = vault.save_audit(audit_id, analysis)
        
        assert path is not None
        assert "audit-123" in path
        assert path.endswith(".md")
    
    def test_save_client_profile(self, vault):
        """Test saving client profile to vault."""
        client_id = "client-123"
        profile = {
            "name": "Test Client",
            "website": "https://example.com",
            "industry": "Technology",
            "goals": ["Increase rankings", "Improve traffic"],
        }
        
        path = vault.save_client_profile(client_id, profile)
        
        assert path is not None
        assert "client-123" in path
    
    def test_save_research(self, vault):
        """Test saving research to vault."""
        research_id = "research-123"
        research = {
            "title": "Keyword Research",
            "findings": "Found 150 relevant keywords",
            "insights": ["Insight 1", "Insight 2"],
            "sources": ["Source 1", "Source 2"],
        }
        
        path = vault.save_research(research_id, research)
        
        assert path is not None
        assert "research-123" in path
    
    def test_list_audits(self, vault):
        """Test listing audits."""
        # Save some audits
        vault.save_audit("audit-1", {"composite_score": 75})
        vault.save_audit("audit-2", {"composite_score": 80})
        
        audits = vault.list_audits()
        
        assert len(audits) == 2
        assert "audit-1" in audits
        assert "audit-2" in audits
    
    def test_list_clients(self, vault):
        """Test listing clients."""
        # Save some clients
        vault.save_client_profile("client-1", {"name": "Client 1"})
        vault.save_client_profile("client-2", {"name": "Client 2"})
        
        clients = vault.list_clients()
        
        assert len(clients) == 2
        assert "client-1" in clients
        assert "client-2" in clients
    
    def test_get_vault_stats(self, vault):
        """Test getting vault statistics."""
        # Save some data
        vault.save_audit("audit-1", {"composite_score": 75})
        vault.save_client_profile("client-1", {"name": "Client 1"})
        vault.save_research("research-1", {"title": "Research 1"})
        
        stats = vault.get_vault_stats()
        
        assert stats["total_audits"] == 1
        assert stats["total_clients"] == 1
        assert stats["total_research"] == 1
        assert "vault_path" in stats


class TestPhase2Integration:
    """Integration tests for Phase 2 features."""
    
    @pytest.mark.asyncio
    async def test_full_phase2_workflow(self):
        """Test complete Phase 2 workflow."""
        # Initialize services
        orchestrator = ParallelOrchestrator()
        firecrawl = FirecrawlClient()
        aeo = AEOAnalyzer()
        vault = KnowledgeVault()
        
        try:
            # 1. Run parallel analysis
            goal_id = "test-goal"
            url = "https://example.com"
            
            analysis_results = await orchestrator.execute_all_agents(goal_id, url)
            assert analysis_results is not None
            
            # 2. Crawl website
            crawl_results = await firecrawl.crawl_website(url)
            assert crawl_results is not None
            
            # 3. Analyze AEO
            content = "Sample content for AEO analysis"
            aeo_results = await aeo.analyze(content, url)
            assert aeo_results is not None
            
            # 4. Save to vault
            analysis_data = {
                "composite_score": 75,
                "grade": "C",
                "findings": [],
                "recommendations": [],
                "component_scores": {},
            }
            vault_path = vault.save_audit(goal_id, analysis_data)
            assert vault_path is not None
            
        finally:
            orchestrator.close()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
