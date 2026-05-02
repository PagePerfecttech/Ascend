"""Knowledge vault manager for persistence and version control."""

import os
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional, List, Any

logger = logging.getLogger(__name__)


class KnowledgeVault:
    """Markdown-based knowledge vault for persistence."""
    
    def __init__(self, vault_path: str = ".vault"):
        """
        Initialize knowledge vault.
        
        Args:
            vault_path: Path to vault directory
        """
        self.vault_path = Path(vault_path)
        self.vault_path.mkdir(exist_ok=True)
        
        # Create subdirectories
        (self.vault_path / "audits").mkdir(exist_ok=True)
        (self.vault_path / "clients").mkdir(exist_ok=True)
        (self.vault_path / "research").mkdir(exist_ok=True)
        (self.vault_path / "templates").mkdir(exist_ok=True)
        (self.vault_path / "reports").mkdir(exist_ok=True)
        
        logger.info(f"Knowledge vault initialized at {vault_path}")
    
    def save_audit(self, audit_id: str, analysis: Dict[str, Any]) -> str:
        """
        Save audit report to vault.
        
        Args:
            audit_id: Unique audit identifier
            analysis: Analysis data
            
        Returns:
            Path to saved file
        """
        try:
            path = self.vault_path / "audits" / f"{audit_id}.md"
            content = self._generate_audit_markdown(analysis)
            
            path.write_text(content, encoding="utf-8")
            logger.info(f"Audit saved: {path}")
            
            return str(path)
        
        except Exception as e:
            logger.error(f"Error saving audit: {e}")
            raise
    
    def save_client_profile(self, client_id: str, profile: Dict[str, Any]) -> str:
        """
        Save client profile to vault.
        
        Args:
            client_id: Client identifier
            profile: Client profile data
            
        Returns:
            Path to saved file
        """
        try:
            path = self.vault_path / "clients" / f"{client_id}.md"
            content = self._generate_client_markdown(profile)
            
            path.write_text(content, encoding="utf-8")
            logger.info(f"Client profile saved: {path}")
            
            return str(path)
        
        except Exception as e:
            logger.error(f"Error saving client profile: {e}")
            raise
    
    def save_research(self, research_id: str, research: Dict[str, Any]) -> str:
        """
        Save research findings to vault.
        
        Args:
            research_id: Research identifier
            research: Research data
            
        Returns:
            Path to saved file
        """
        try:
            path = self.vault_path / "research" / f"{research_id}.md"
            content = self._generate_research_markdown(research)
            
            path.write_text(content, encoding="utf-8")
            logger.info(f"Research saved: {path}")
            
            return str(path)
        
        except Exception as e:
            logger.error(f"Error saving research: {e}")
            raise
    
    def save_report(self, report_id: str, report: Dict[str, Any]) -> str:
        """
        Save report to vault.
        
        Args:
            report_id: Report identifier
            report: Report data
            
        Returns:
            Path to saved file
        """
        try:
            path = self.vault_path / "reports" / f"{report_id}.md"
            content = self._generate_report_markdown(report)
            
            path.write_text(content, encoding="utf-8")
            logger.info(f"Report saved: {path}")
            
            return str(path)
        
        except Exception as e:
            logger.error(f"Error saving report: {e}")
            raise
    
    def get_audit(self, audit_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve audit from vault.
        
        Args:
            audit_id: Audit identifier
            
        Returns:
            Audit data or None if not found
        """
        try:
            path = self.vault_path / "audits" / f"{audit_id}.md"
            if path.exists():
                content = path.read_text(encoding="utf-8")
                return {"id": audit_id, "content": content, "path": str(path)}
            return None
        
        except Exception as e:
            logger.error(f"Error retrieving audit: {e}")
            return None
    
    def list_audits(self) -> List[str]:
        """
        List all audits in vault.
        
        Returns:
            List of audit IDs
        """
        try:
            audits_dir = self.vault_path / "audits"
            return [f.stem for f in audits_dir.glob("*.md")]
        
        except Exception as e:
            logger.error(f"Error listing audits: {e}")
            return []
    
    def list_clients(self) -> List[str]:
        """
        List all clients in vault.
        
        Returns:
            List of client IDs
        """
        try:
            clients_dir = self.vault_path / "clients"
            return [f.stem for f in clients_dir.glob("*.md")]
        
        except Exception as e:
            logger.error(f"Error listing clients: {e}")
            return []
    
    def list_research(self) -> List[str]:
        """
        List all research in vault.
        
        Returns:
            List of research IDs
        """
        try:
            research_dir = self.vault_path / "research"
            return [f.stem for f in research_dir.glob("*.md")]
        
        except Exception as e:
            logger.error(f"Error listing research: {e}")
            return []
    
    def get_vault_stats(self) -> Dict[str, Any]:
        """
        Get vault statistics.
        
        Returns:
            Dictionary with vault stats
        """
        try:
            audits_dir = self.vault_path / "audits"
            clients_dir = self.vault_path / "clients"
            research_dir = self.vault_path / "research"
            reports_dir = self.vault_path / "reports"
            
            return {
                "total_audits": len(list(audits_dir.glob("*.md"))),
                "total_clients": len(list(clients_dir.glob("*.md"))),
                "total_research": len(list(research_dir.glob("*.md"))),
                "total_reports": len(list(reports_dir.glob("*.md"))),
                "vault_path": str(self.vault_path),
                "last_updated": datetime.now().isoformat(),
            }
        
        except Exception as e:
            logger.error(f"Error getting vault stats: {e}")
            return {}
    
    def _generate_audit_markdown(self, analysis: Dict[str, Any]) -> str:
        """Generate markdown for audit."""
        md = f"""# SEO Audit Report

**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Score:** {analysis.get('composite_score', 0)}/100
**Grade:** {analysis.get('grade', 'N/A')}

## Executive Summary

{analysis.get('executive_summary', 'No summary available')}

## Key Findings

"""
        
        for finding in analysis.get('findings', [])[:5]:
            md += f"- **{finding.get('title')}**: {finding.get('description')}\n"
        
        md += "\n## Recommendations\n\n"
        
        for rec in analysis.get('recommendations', [])[:5]:
            md += f"- **{rec.get('title')}**: {rec.get('description')}\n"
        
        md += f"\n## Component Scores\n\n"
        for component, score in analysis.get('component_scores', {}).items():
            md += f"- {component}: {score}/100\n"
        
        return md
    
    def _generate_client_markdown(self, profile: Dict[str, Any]) -> str:
        """Generate markdown for client profile."""
        md = f"""# Client Profile

**Name:** {profile.get('name')}
**Website:** {profile.get('website')}
**Industry:** {profile.get('industry')}
**Created:** {datetime.now().strftime('%Y-%m-%d')}

## Business Information

{profile.get('description', 'No description available')}

## SEO Goals

"""
        
        for goal in profile.get('goals', []):
            md += f"- {goal}\n"
        
        md += "\n## Contact Information\n\n"
        md += f"- Email: {profile.get('email', 'N/A')}\n"
        md += f"- Phone: {profile.get('phone', 'N/A')}\n"
        
        return md
    
    def _generate_research_markdown(self, research: Dict[str, Any]) -> str:
        """Generate markdown for research."""
        md = f"""# Research: {research.get('title')}

**Date:** {datetime.now().strftime('%Y-%m-%d')}
**Type:** {research.get('type', 'General')}

## Findings

{research.get('findings', 'No findings available')}

## Key Insights

"""
        
        for insight in research.get('insights', []):
            md += f"- {insight}\n"
        
        md += "\n## Sources\n\n"
        
        for source in research.get('sources', []):
            md += f"- {source}\n"
        
        return md
    
    def _generate_report_markdown(self, report: Dict[str, Any]) -> str:
        """Generate markdown for report."""
        md = f"""# Report: {report.get('title')}

**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Type:** {report.get('type', 'General')}
**Status:** {report.get('status', 'Draft')}

## Summary

{report.get('summary', 'No summary available')}

## Details

{report.get('details', 'No details available')}

## Recommendations

"""
        
        for rec in report.get('recommendations', []):
            md += f"- {rec}\n"
        
        return md
