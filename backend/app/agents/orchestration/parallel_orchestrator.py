"""Parallel agent orchestrator for concurrent analysis execution."""

import asyncio
import logging
from typing import Dict, List, Any, Optional
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

logger = logging.getLogger(__name__)


class ParallelOrchestrator:
    """Execute agents in parallel for faster analysis."""
    
    def __init__(self, max_workers: int = 6):
        """
        Initialize parallel orchestrator.
        
        Args:
            max_workers: Maximum number of concurrent workers
        """
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.max_workers = max_workers
    
    async def execute_all_agents(
        self,
        goal_id: str,
        url: str,
        agents: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Execute all agents in parallel.
        
        Args:
            goal_id: SEO Goal ID
            url: Website URL to analyze
            agents: Dictionary of agent instances
            
        Returns:
            Dictionary with results from all agents
        """
        try:
            start_time = datetime.now()
            
            # Create tasks for each agent
            tasks = []
            agent_names = []
            
            if agents is None:
                agents = {}
            
            # Technical agent
            if "technical" in agents or not agents:
                tasks.append(self._run_agent("technical", goal_id, url, agents.get("technical")))
                agent_names.append("technical")
            
            # On-page agent
            if "on_page" in agents or not agents:
                tasks.append(self._run_agent("on_page", goal_id, url, agents.get("on_page")))
                agent_names.append("on_page")
            
            # Keyword agent
            if "keyword" in agents or not agents:
                tasks.append(self._run_agent("keyword", goal_id, url, agents.get("keyword")))
                agent_names.append("keyword")
            
            # Content agent
            if "content" in agents or not agents:
                tasks.append(self._run_agent("content", goal_id, url, agents.get("content")))
                agent_names.append("content")
            
            # Backlink agent
            if "backlink" in agents or not agents:
                tasks.append(self._run_agent("backlink", goal_id, url, agents.get("backlink")))
                agent_names.append("backlink")
            
            # Competitor agent
            if "competitor" in agents or not agents:
                tasks.append(self._run_agent("competitor", goal_id, url, agents.get("competitor")))
                agent_names.append("competitor")
            
            # Execute all tasks in parallel
            logger.info(f"Starting parallel execution of {len(tasks)} agents for goal {goal_id}")
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Handle any exceptions
            processed_results = {}
            for i, (agent_name, result) in enumerate(zip(agent_names, results)):
                if isinstance(result, Exception):
                    logger.error(f"Agent {agent_name} failed: {result}")
                    processed_results[agent_name] = self._get_default_result(agent_name)
                else:
                    processed_results[agent_name] = result
            
            # Calculate execution time
            execution_time = (datetime.now() - start_time).total_seconds()
            
            # Synthesize results
            synthesized = self._synthesize_results(processed_results)
            synthesized["execution_time"] = execution_time
            synthesized["agents_executed"] = agent_names
            
            logger.info(f"Parallel execution completed in {execution_time:.2f} seconds")
            
            return synthesized
        
        except Exception as e:
            logger.error(f"Error in parallel execution: {e}")
            raise
    
    async def _run_agent(
        self,
        agent_name: str,
        goal_id: str,
        url: str,
        agent_instance: Optional[Any] = None,
    ) -> Dict[str, Any]:
        """
        Run a single agent in executor.
        
        Args:
            agent_name: Name of the agent
            goal_id: SEO Goal ID
            url: Website URL
            agent_instance: Agent instance to use
            
        Returns:
            Agent analysis results
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            self.executor,
            self._execute_agent,
            agent_name,
            goal_id,
            url,
            agent_instance,
        )
    
    def _execute_agent(
        self,
        agent_name: str,
        goal_id: str,
        url: str,
        agent_instance: Optional[Any] = None,
    ) -> Dict[str, Any]:
        """
        Execute agent (blocking operation).
        
        Args:
            agent_name: Name of the agent
            goal_id: SEO Goal ID
            url: Website URL
            agent_instance: Agent instance to use
            
        Returns:
            Agent analysis results
        """
        try:
            logger.info(f"Executing {agent_name} agent for goal {goal_id}")
            
            # If agent instance provided, use it
            if agent_instance:
                if hasattr(agent_instance, "analyze"):
                    result = agent_instance.analyze(goal_id, url)
                    return result
            
            # Otherwise, return mock result
            return self._get_default_result(agent_name)
        
        except Exception as e:
            logger.error(f"Error executing {agent_name} agent: {e}")
            raise
    
    def _synthesize_results(self, results: Dict[str, Dict]) -> Dict[str, Any]:
        """
        Combine results from all agents.
        
        Args:
            results: Dictionary of agent results
            
        Returns:
            Synthesized results
        """
        return {
            "technical": results.get("technical", {}),
            "on_page": results.get("on_page", {}),
            "keyword": results.get("keyword", {}),
            "content": results.get("content", {}),
            "backlink": results.get("backlink", {}),
            "competitor": results.get("competitor", {}),
            "synthesis_timestamp": datetime.now().isoformat(),
        }
    
    def _get_default_result(self, agent_name: str) -> Dict[str, Any]:
        """
        Get default result for failed agent.
        
        Args:
            agent_name: Name of the agent
            
        Returns:
            Default result dictionary
        """
        return {
            "agent": agent_name,
            "score": 0,
            "error": f"Agent {agent_name} execution failed",
            "findings": [],
            "recommendations": [],
            "status": "failed",
        }
    
    def close(self):
        """Close executor and cleanup resources."""
        self.executor.shutdown(wait=True)
        logger.info("Parallel orchestrator closed")


class ExecutionMetrics:
    """Track execution metrics for parallel operations."""
    
    def __init__(self):
        """Initialize metrics tracker."""
        self.metrics = {}
    
    def record_agent_execution(
        self,
        agent_name: str,
        execution_time: float,
        status: str = "success",
    ):
        """
        Record agent execution metrics.
        
        Args:
            agent_name: Name of the agent
            execution_time: Execution time in seconds
            status: Execution status (success, failed, timeout)
        """
        self.metrics[agent_name] = {
            "execution_time": execution_time,
            "status": status,
            "timestamp": datetime.now().isoformat(),
        }
    
    def get_metrics(self) -> Dict[str, Any]:
        """
        Get all metrics.
        
        Returns:
            Dictionary with all metrics
        """
        if not self.metrics:
            return {}
        
        total_time = sum(m["execution_time"] for m in self.metrics.values())
        max_time = max(m["execution_time"] for m in self.metrics.values())
        min_time = min(m["execution_time"] for m in self.metrics.values())
        
        return {
            "total_execution_time": total_time,
            "max_agent_time": max_time,
            "min_agent_time": min_time,
            "average_agent_time": total_time / len(self.metrics),
            "agent_metrics": self.metrics,
            "parallelization_efficiency": max_time / total_time if total_time > 0 else 0,
        }
    
    def clear(self):
        """Clear all metrics."""
        self.metrics = {}
