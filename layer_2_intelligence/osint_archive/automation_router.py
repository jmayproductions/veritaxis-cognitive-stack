"""
OSINT Automation Router Integration
====================================

Integrates OSINTAutomation module with Veritaxis routing system.
Provides endpoints for automated investigation workflows.

Usage:
    from core.intelligence.osint.automation_router import OSINTAutomationRouter
    
    router = OSINTAutomationRouter()
    result = await router.route_investigation({
        "target": "example.com",
        "workflow": "domain_investigation"
    })
"""

from typing import Dict, List, Optional, Any
import json
from datetime import datetime

try:
    from .python_automation import (
        OSINTAutomation,
        InvestigationTechnique,
        DataFormat,
    )
    from .web_scraping import WebScraper
    from .google_dorking import GoogleDorkingEngine
except ImportError:
    # Fallback if modules aren't available
    OSINTAutomation = None
    WebScraper = None
    GoogleDorkingEngine = None


class OSINTAutomationRouter:
    """
    Router for OSINT automation workflows.
    
    Integrates multiple OSINT modules:
    - Python automation (python_automation.py)
    - Web scraping (web_scraping.py)
    - Google dorking (google_dorking.py)
    - Social network analysis (social_network_analysis.py)
    - Metadata extraction (metadata_extractor.py)
    """

    def __init__(
        self,
        llm_client: Optional[Any] = None,
        config: Optional[Dict[str, Any]] = None,
    ):
        self.config = config or {}
        self.llm_client = llm_client
        
        # Initialize modules
        self.automation = OSINTAutomation(llm_client=llm_client, config=config) if OSINTAutomation else None
        self.web_scraper = WebScraper(llm_client=llm_client, config=config) if WebScraper else None
        
        # Investigation cache
        self.cache: Dict[str, Any] = {}

    async def route_investigation(
        self,
        request: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Route investigation request to appropriate workflow.
        
        Args:
            request: Investigation request
                {
                    "target": "example.com",
                    "type": "domain" | "person" | "organization" | "custom",
                    "workflow": "domain_investigation" | custom workflow,
                    "techniques": ["whois", "dns_enum"],  # optional
                    "parallel": True,
                    "output_format": "json"
                }
        
        Returns:
            Investigation results
        """
        if not self.automation:
            return {"error": "OSINTAutomation module not available"}

        target = request.get("target")
        investigation_type = request.get("type", "domain")
        workflow = request.get("workflow")
        
        # Auto-select workflow based on type if not specified
        if not workflow:
            workflow_mapping = {
                "domain": "domain_investigation",
                "person": "person_investigation",
                "organization": "organization_investigation",
            }
            workflow = workflow_mapping.get(investigation_type, "domain_investigation")

        # Execute investigation
        results = await self.automation.automate_investigation({
            "target": target,
            "workflow": workflow,
            "techniques": request.get("techniques"),
            "parallel": request.get("parallel", True),
            "output_format": request.get("output_format", "json"),
        })

        # Generate report
        report_format = DataFormat(request.get("output_format", "json"))
        report = await self.automation.generate_report(results, report_format)

        # Cache results
        cache_key = f"{target}_{workflow}_{datetime.utcnow().isoformat()}"
        self.cache[cache_key] = {
            "request": request,
            "results": results,
            "report": report,
            "timestamp": datetime.utcnow().isoformat(),
        }

        return {
            "target": target,
            "workflow": workflow,
            "status": "success",
            "results_count": len(results),
            "successful": sum(1 for r in results if r.status == "success"),
            "failed": sum(1 for r in results if r.status == "failed"),
            "report": report,
            "cache_key": cache_key,
        }

    async def route_integrated_investigation(
        self,
        request: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Run integrated investigation using multiple modules.
        
        Combines:
        - Automated investigation (python_automation)
        - Web scraping (web_scraping)
        - Google dorking (google_dorking)
        
        Args:
            request: Investigation request
        
        Returns:
            Combined results from all modules
        """
        if not self.automation:
            return {"error": "Modules not available"}

        target = request.get("target")
        
        # Run automated investigation
        auto_results = await self.automation.automate_investigation({
            "target": target,
            "workflow": request.get("workflow", "domain_investigation"),
        })

        # Run web scraping if scraper available
        scraping_results = None
        if self.web_scraper and request.get("enable_scraping", True):
            try:
                scraping_results = await self.web_scraper.scrape(
                    url=f"https://{target}",
                    platform="generic",
                )
            except Exception as e:
                scraping_results = {"error": str(e)}

        return {
            "target": target,
            "automation_results": auto_results,
            "scraping_results": scraping_results,
            "timestamp": datetime.utcnow().isoformat(),
            "status": "success",
        }

    def list_workflows(self) -> Dict[str, Any]:
        """List available investigation workflows"""
        if not self.automation:
            return {"error": "OSINTAutomation module not available"}

        workflows = self.automation.get_workflow_templates()
        
        return {
            "workflows": {
                workflow_id: {
                    "name": workflow.name,
                    "description": workflow.description,
                    "steps": len(workflow.steps),
                }
                for workflow_id, workflow in workflows.items()
            }
        }

    def list_techniques(self) -> Dict[str, Any]:
        """List available investigation techniques"""
        techniques = [
            {
                "id": technique.value,
                "name": technique.name,
                "description": self._get_technique_description(technique),
            }
            for technique in InvestigationTechnique
        ]
        
        return {"techniques": techniques}

    def _get_technique_description(self, technique: InvestigationTechnique) -> str:
        """Get description for investigation technique"""
        descriptions = {
            InvestigationTechnique.WHOIS: "Domain WHOIS lookup",
            InvestigationTechnique.DNS_ENUMERATION: "DNS record enumeration",
            InvestigationTechnique.SUBDOMAIN_DISCOVERY: "Subdomain discovery",
            InvestigationTechnique.SSL_CERTIFICATE: "SSL certificate analysis",
            InvestigationTechnique.SOCIAL_MEDIA_SCAN: "Social media presence scan",
            InvestigationTechnique.EMAIL_HARVESTING: "Email address harvesting",
            InvestigationTechnique.BREACH_CHECK: "Data breach checking",
            InvestigationTechnique.ARCHIVE_SEARCH: "Internet archive search",
            InvestigationTechnique.API_COLLECTION: "API-based data collection",
            InvestigationTechnique.GOOGLE_DORKING: "Google dorking queries",
            InvestigationTechnique.IMAGE_METADATA: "Image EXIF metadata extraction",
            InvestigationTechnique.REVERSE_IMAGE: "Reverse image search",
        }
        return descriptions.get(technique, "Investigation technique")

    async def create_custom_workflow(
        self,
        request: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Create custom investigation workflow.
        
        Args:
            request:
                {
                    "name": "My Custom Workflow",
                    "description": "Custom investigation",
                    "steps": [
                        {"technique": "whois", "priority": 1},
                        {"technique": "dns_enum", "priority": 1},
                    ]
                }
        
        Returns:
            Created workflow details
        """
        if not self.automation:
            return {"error": "OSINTAutomation module not available"}

        workflow = self.automation.create_custom_workflow(
            name=request.get("name"),
            description=request.get("description"),
            steps=request.get("steps", []),
        )

        return {
            "status": "created",
            "workflow": {
                "name": workflow.name,
                "description": workflow.description,
                "steps": workflow.steps,
            }
        }

    def get_cached_results(self, cache_key: str) -> Optional[Dict[str, Any]]:
        """Retrieve cached investigation results"""
        return self.cache.get(cache_key)

    def clear_cache(self):
        """Clear investigation cache"""
        self.cache.clear()


# Example integration with existing Veritaxis router
def integrate_with_veritaxis_router(veritaxis_router):
    """
    Integrate OSINT automation with main Veritaxis router.
    
    Example:
        from veritaxis_core_router import route_to_engine
        
        osint_router = OSINTAutomationRouter()
        
        # Add OSINT routing to main router
        def enhanced_route_to_engine(input_data):
            if input_data.get("type") == "osint_investigation":
                return osint_router.route_investigation(input_data)
            return route_to_engine(input_data)
    """
    osint_router = OSINTAutomationRouter()
    
    # Store original router function
    original_router = veritaxis_router.route_to_engine
    
    # Create enhanced router
    async def enhanced_router(input_data):
        # Check if OSINT investigation request
        if input_data.get("type") == "osint_investigation":
            return await osint_router.route_investigation(input_data)
        
        # Check if integrated investigation
        if input_data.get("type") == "osint_integrated":
            return await osint_router.route_integrated_investigation(input_data)
        
        # Otherwise use original router
        return original_router(input_data)
    
    # Replace router function
    veritaxis_router.route_to_engine = enhanced_router
    
    return osint_router


# Export
__all__ = [
    "OSINTAutomationRouter",
    "integrate_with_veritaxis_router",
]
