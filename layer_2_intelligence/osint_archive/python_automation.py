"""
OSINT Python Automation Module
==============================

Automated OSINT investigation workflows using Python.
Integrates practical automation techniques with existing OSINT intelligence modules.

Inspired by "Python for OSINT 21-day course" - provides:
- API automation for data collection
- Search result aggregation
- Internet archive research
- Report generation
- Data visualization
- Workflow orchestration

Usage:
    from core.intelligence.osint.python_automation import OSINTAutomation
    
    automation = OSINTAutomation()
    results = await automation.automate_investigation({
        "target": "example.com",
        "techniques": ["whois", "dns", "subdomains", "social_media"]
    })
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Set, Tuple
import asyncio
import json
import hashlib
from pathlib import Path

try:
    import sys
    from pathlib import Path
    # Add parent modules to path
    module_path = Path(__file__).parent.parent
    if str(module_path) not in sys.path:
        sys.path.insert(0, str(module_path))
    from base_module import BaseModule
except ImportError:
    # Fallback base class
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class InvestigationTechnique(Enum):
    """OSINT investigation techniques"""
    WHOIS = "whois"
    DNS_ENUMERATION = "dns_enum"
    SUBDOMAIN_DISCOVERY = "subdomain"
    SSL_CERTIFICATE = "ssl_cert"
    SOCIAL_MEDIA_SCAN = "social_media"
    EMAIL_HARVESTING = "email_harvest"
    BREACH_CHECK = "breach_check"
    ARCHIVE_SEARCH = "archive"
    API_COLLECTION = "api_collection"
    GOOGLE_DORKING = "google_dork"
    IMAGE_METADATA = "image_exif"
    REVERSE_IMAGE = "reverse_image"


class DataFormat(Enum):
    """Output data formats"""
    JSON = "json"
    CSV = "csv"
    HTML_REPORT = "html"
    MARKDOWN = "markdown"
    PDF = "pdf"
    GRAPH = "graph"


@dataclass
class InvestigationConfig:
    """Configuration for automated investigation"""
    target: str
    techniques: List[InvestigationTechnique]
    output_format: DataFormat = DataFormat.JSON
    parallel_execution: bool = True
    rate_limit: float = 1.0
    timeout: int = 30
    proxy_enabled: bool = False
    save_artifacts: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class InvestigationResult:
    """Results from automated investigation"""
    target: str
    timestamp: datetime
    technique: InvestigationTechnique
    data: Dict[str, Any]
    status: str  # success, failed, partial
    duration: float
    artifacts: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)


@dataclass
class AutomationWorkflow:
    """Workflow definition for orchestration"""
    name: str
    description: str
    steps: List[Dict[str, Any]]
    dependencies: Dict[str, List[str]] = field(default_factory=dict)
    parallel_groups: List[List[str]] = field(default_factory=list)


class OSINTAutomation(BaseModule):
    """
    Automated OSINT investigation orchestration.
    
    Provides Python automation for routine OSINT tasks:
    - Multi-technique investigation workflows
    - API integration and data collection
    - Search aggregation across sources
    - Archive research automation
    - Report generation and visualization
    """

    # Predefined investigation workflows
    WORKFLOWS = {
        "domain_investigation": {
            "name": "Domain Investigation",
            "description": "Comprehensive domain analysis",
            "steps": [
                {"technique": "whois", "priority": 1},
                {"technique": "dns_enum", "priority": 1},
                {"technique": "subdomain", "priority": 2},
                {"technique": "ssl_cert", "priority": 2},
                {"technique": "archive", "priority": 3},
            ],
        },
        "person_investigation": {
            "name": "Person Investigation",
            "description": "Individual OSINT profile",
            "steps": [
                {"technique": "social_media", "priority": 1},
                {"technique": "email_harvest", "priority": 2},
                {"technique": "breach_check", "priority": 2},
                {"technique": "google_dork", "priority": 3},
            ],
        },
        "organization_investigation": {
            "name": "Organization Investigation",
            "description": "Company/organization analysis",
            "steps": [
                {"technique": "whois", "priority": 1},
                {"technique": "dns_enum", "priority": 1},
                {"technique": "social_media", "priority": 2},
                {"technique": "email_harvest", "priority": 2},
                {"technique": "api_collection", "priority": 3},
            ],
        },
    }

    def __init__(
        self,
        llm_client: Optional[Any] = None,
        config: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(config)
        self.llm_client = llm_client
        self.results_cache: Dict[str, List[InvestigationResult]] = {}
        self.workflow_templates: Dict[str, AutomationWorkflow] = {}
        self._load_workflows()

    def _load_workflows(self):
        """Load predefined workflow templates"""
        for workflow_id, workflow_data in self.WORKFLOWS.items():
            self.workflow_templates[workflow_id] = AutomationWorkflow(
                name=workflow_data["name"],
                description=workflow_data["description"],
                steps=workflow_data["steps"],
            )

    async def automate_investigation(
        self,
        config: Dict[str, Any],
    ) -> List[InvestigationResult]:
        """
        Run automated investigation workflow.
        
        Args:
            config: Investigation configuration
                {
                    "target": "example.com",
                    "workflow": "domain_investigation",  # or custom techniques list
                    "techniques": ["whois", "dns_enum"],  # optional override
                    "parallel": True,
                    "output_format": "json"
                }
        
        Returns:
            List of investigation results
        """
        target = config.get("target")
        workflow_id = config.get("workflow")
        techniques = config.get("techniques")

        # Get techniques from workflow or custom list
        if workflow_id and workflow_id in self.workflow_templates:
            workflow = self.workflow_templates[workflow_id]
            technique_names = [step["technique"] for step in workflow.steps]
        elif techniques:
            technique_names = techniques
        else:
            raise ValueError("Must specify either 'workflow' or 'techniques'")

        # Convert to enum
        technique_enums = [
            InvestigationTechnique(t) for t in technique_names
        ]

        # Create investigation config
        inv_config = InvestigationConfig(
            target=target,
            techniques=technique_enums,
            output_format=DataFormat(config.get("output_format", "json")),
            parallel_execution=config.get("parallel", True),
        )

        # Execute investigation
        results = await self._execute_investigation(inv_config)

        # Cache results
        cache_key = f"{target}_{datetime.utcnow().isoformat()}"
        self.results_cache[cache_key] = results

        return results

    async def _execute_investigation(
        self,
        config: InvestigationConfig,
    ) -> List[InvestigationResult]:
        """Execute investigation techniques"""
        results = []

        if config.parallel_execution:
            # Parallel execution
            tasks = [
                self._execute_technique(config.target, technique)
                for technique in config.techniques
            ]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Filter exceptions
            results = [
                r if not isinstance(r, Exception) else
                InvestigationResult(
                    target=config.target,
                    timestamp=datetime.utcnow(),
                    technique=InvestigationTechnique.WHOIS,  # placeholder
                    data={"error": str(r)},
                    status="failed",
                    duration=0.0,
                )
                for r in results
            ]
        else:
            # Sequential execution
            for technique in config.techniques:
                result = await self._execute_technique(config.target, technique)
                results.append(result)
                
                # Rate limiting
                await asyncio.sleep(config.rate_limit)

        return results

    async def _execute_technique(
        self,
        target: str,
        technique: InvestigationTechnique,
    ) -> InvestigationResult:
        """Execute single investigation technique"""
        start_time = datetime.utcnow()
        
        try:
            # Route to appropriate handler
            handler_map = {
                InvestigationTechnique.WHOIS: self._whois_lookup,
                InvestigationTechnique.DNS_ENUMERATION: self._dns_enumeration,
                InvestigationTechnique.SUBDOMAIN_DISCOVERY: self._subdomain_discovery,
                InvestigationTechnique.SSL_CERTIFICATE: self._ssl_certificate,
                InvestigationTechnique.SOCIAL_MEDIA_SCAN: self._social_media_scan,
                InvestigationTechnique.EMAIL_HARVESTING: self._email_harvesting,
                InvestigationTechnique.BREACH_CHECK: self._breach_check,
                InvestigationTechnique.ARCHIVE_SEARCH: self._archive_search,
                InvestigationTechnique.API_COLLECTION: self._api_collection,
                InvestigationTechnique.GOOGLE_DORKING: self._google_dorking,
                InvestigationTechnique.IMAGE_METADATA: self._image_metadata,
                InvestigationTechnique.REVERSE_IMAGE: self._reverse_image,
            }

            handler = handler_map.get(technique, self._not_implemented)
            data = await handler(target)
            
            duration = (datetime.utcnow() - start_time).total_seconds()
            
            return InvestigationResult(
                target=target,
                timestamp=start_time,
                technique=technique,
                data=data,
                status="success",
                duration=duration,
            )

        except Exception as e:
            duration = (datetime.utcnow() - start_time).total_seconds()
            
            return InvestigationResult(
                target=target,
                timestamp=start_time,
                technique=technique,
                data={},
                status="failed",
                duration=duration,
                errors=[str(e)],
            )

    # =========================================================================
    # Investigation Technique Implementations
    # =========================================================================

    async def _whois_lookup(self, target: str) -> Dict[str, Any]:
        """WHOIS domain lookup"""
        # Placeholder - integrate with actual WHOIS library
        return {
            "technique": "whois",
            "target": target,
            "registrar": "placeholder",
            "created_date": "placeholder",
            "updated_date": "placeholder",
            "expiry_date": "placeholder",
            "name_servers": ["ns1.example.com", "ns2.example.com"],
            "status": ["active"],
            "note": "Integrate with python-whois or whois API"
        }

    async def _dns_enumeration(self, target: str) -> Dict[str, Any]:
        """DNS record enumeration"""
        return {
            "technique": "dns_enumeration",
            "target": target,
            "records": {
                "A": ["1.2.3.4"],
                "AAAA": [],
                "MX": ["mail.example.com"],
                "TXT": ["v=spf1 include:_spf.google.com ~all"],
                "NS": ["ns1.example.com", "ns2.example.com"],
            },
            "note": "Integrate with dnspython or DNS API"
        }

    async def _subdomain_discovery(self, target: str) -> Dict[str, Any]:
        """Subdomain discovery"""
        return {
            "technique": "subdomain_discovery",
            "target": target,
            "subdomains": [
                f"www.{target}",
                f"mail.{target}",
                f"blog.{target}",
                f"api.{target}",
            ],
            "sources": ["certificate_transparency", "brute_force", "search_engines"],
            "note": "Integrate with sublist3r, amass, or CT logs API"
        }

    async def _ssl_certificate(self, target: str) -> Dict[str, Any]:
        """SSL certificate analysis"""
        return {
            "technique": "ssl_certificate",
            "target": target,
            "issuer": "Let's Encrypt",
            "subject": f"CN={target}",
            "valid_from": "2024-01-01",
            "valid_to": "2025-01-01",
            "san_domains": [target, f"www.{target}"],
            "note": "Integrate with ssl library or crt.sh API"
        }

    async def _social_media_scan(self, target: str) -> Dict[str, Any]:
        """Social media presence scan"""
        return {
            "technique": "social_media_scan",
            "target": target,
            "platforms": {
                "twitter": {"found": True, "username": f"@{target}"},
                "linkedin": {"found": True, "url": f"linkedin.com/in/{target}"},
                "facebook": {"found": False},
                "instagram": {"found": True, "username": f"@{target}"},
                "github": {"found": True, "username": target},
            },
            "note": "Integrate with existing social_network_analysis.py"
        }

    async def _email_harvesting(self, target: str) -> Dict[str, Any]:
        """Email address harvesting"""
        return {
            "technique": "email_harvesting",
            "target": target,
            "emails": [
                f"info@{target}",
                f"contact@{target}",
                f"admin@{target}",
            ],
            "sources": ["website_scraping", "search_engines", "breach_data"],
            "note": "Integrate with theHarvester or hunter.io API"
        }

    async def _breach_check(self, target: str) -> Dict[str, Any]:
        """Data breach checking"""
        return {
            "technique": "breach_check",
            "target": target,
            "breaches_found": 0,
            "services": ["haveibeenpwned"],
            "note": "Integrate with HIBP API (respecting rate limits)"
        }

    async def _archive_search(self, target: str) -> Dict[str, Any]:
        """Internet archive search"""
        return {
            "technique": "archive_search",
            "target": target,
            "wayback_snapshots": 150,
            "first_snapshot": "2010-01-01",
            "latest_snapshot": "2024-12-01",
            "url": f"https://web.archive.org/web/*/{target}",
            "note": "Integrate with Wayback Machine CDX API"
        }

    async def _api_collection(self, target: str) -> Dict[str, Any]:
        """API-based data collection"""
        return {
            "technique": "api_collection",
            "target": target,
            "apis_queried": ["shodan", "censys", "virustotal"],
            "data_collected": True,
            "note": "Integrate with various OSINT APIs"
        }

    async def _google_dorking(self, target: str) -> Dict[str, Any]:
        """Google dorking queries"""
        return {
            "technique": "google_dorking",
            "target": target,
            "dorks": [
                f"site:{target} filetype:pdf",
                f"site:{target} inurl:admin",
                f"site:{target} ext:sql",
            ],
            "note": "Integrate with existing google_dorking.py"
        }

    async def _image_metadata(self, target: str) -> Dict[str, Any]:
        """Image EXIF metadata extraction"""
        return {
            "technique": "image_metadata",
            "target": target,
            "note": "Integrate with Pillow/exiftool for EXIF extraction"
        }

    async def _reverse_image(self, target: str) -> Dict[str, Any]:
        """Reverse image search"""
        return {
            "technique": "reverse_image",
            "target": target,
            "note": "Integrate with TinEye or Google Images API"
        }

    async def _not_implemented(self, target: str) -> Dict[str, Any]:
        """Placeholder for not yet implemented techniques"""
        return {
            "status": "not_implemented",
            "target": target,
        }

    # =========================================================================
    # Report Generation
    # =========================================================================

    async def generate_report(
        self,
        results: List[InvestigationResult],
        format: DataFormat = DataFormat.JSON,
    ) -> str:
        """
        Generate investigation report.
        
        Args:
            results: Investigation results
            format: Output format (JSON, CSV, HTML, Markdown, PDF)
        
        Returns:
            Formatted report string or file path
        """
        if format == DataFormat.JSON:
            return self._generate_json_report(results)
        elif format == DataFormat.MARKDOWN:
            return self._generate_markdown_report(results)
        elif format == DataFormat.HTML_REPORT:
            return self._generate_html_report(results)
        else:
            return self._generate_json_report(results)

    def _generate_json_report(self, results: List[InvestigationResult]) -> str:
        """Generate JSON report"""
        report_data = {
            "investigation": {
                "timestamp": datetime.utcnow().isoformat(),
                "total_techniques": len(results),
                "successful": sum(1 for r in results if r.status == "success"),
                "failed": sum(1 for r in results if r.status == "failed"),
            },
            "results": [
                {
                    "target": r.target,
                    "technique": r.technique.value,
                    "status": r.status,
                    "duration": r.duration,
                    "data": r.data,
                    "errors": r.errors,
                }
                for r in results
            ],
        }
        return json.dumps(report_data, indent=2)

    def _generate_markdown_report(self, results: List[InvestigationResult]) -> str:
        """Generate Markdown report"""
        lines = [
            "# OSINT Investigation Report",
            f"\n**Generated:** {datetime.utcnow().isoformat()}",
            f"\n**Total Techniques:** {len(results)}",
            f"\n**Successful:** {sum(1 for r in results if r.status == 'success')}",
            f"\n**Failed:** {sum(1 for r in results if r.status == 'failed')}",
            "\n---\n",
        ]

        for result in results:
            lines.append(f"\n## {result.technique.value.upper()}")
            lines.append(f"\n**Target:** {result.target}")
            lines.append(f"\n**Status:** {result.status}")
            lines.append(f"\n**Duration:** {result.duration:.2f}s")
            lines.append(f"\n**Data:**\n```json\n{json.dumps(result.data, indent=2)}\n```\n")

        return "\n".join(lines)

    def _generate_html_report(self, results: List[InvestigationResult]) -> str:
        """Generate HTML report"""
        # Placeholder - implement full HTML template
        return f"""
        <!DOCTYPE html>
        <html>
        <head><title>OSINT Investigation Report</title></head>
        <body>
            <h1>OSINT Investigation Report</h1>
            <p>Generated: {datetime.utcnow().isoformat()}</p>
            <p>Total Techniques: {len(results)}</p>
            <!-- Add full report details -->
        </body>
        </html>
        """

    # =========================================================================
    # Integration with Existing Modules
    # =========================================================================

    async def integrate_with_web_scraper(
        self,
        target: str,
        web_scraper: Any,
    ) -> Dict[str, Any]:
        """
        Integrate with existing web_scraping.py module.
        
        Args:
            target: Target URL
            web_scraper: Instance of WebScraper module
        
        Returns:
            Combined OSINT + web scraping results
        """
        # Run automated investigation
        auto_results = await self.automate_investigation({
            "target": target,
            "workflow": "domain_investigation",
        })

        # Run web scraping
        scrape_results = await web_scraper.scrape(
            url=f"https://{target}",
            platform="generic",
        )

        return {
            "automation_results": auto_results,
            "scraping_results": scrape_results,
            "timestamp": datetime.utcnow().isoformat(),
        }

    def get_workflow_templates(self) -> Dict[str, AutomationWorkflow]:
        """Get available workflow templates"""
        return self.workflow_templates

    def create_custom_workflow(
        self,
        name: str,
        description: str,
        steps: List[Dict[str, Any]],
    ) -> AutomationWorkflow:
        """
        Create custom investigation workflow.
        
        Args:
            name: Workflow name
            description: Workflow description
            steps: List of technique steps with priorities
        
        Returns:
            Created workflow
        """
        workflow = AutomationWorkflow(
            name=name,
            description=description,
            steps=steps,
        )
        
        # Cache workflow
        workflow_id = name.lower().replace(" ", "_")
        self.workflow_templates[workflow_id] = workflow
        
        return workflow


# Export main class
__all__ = [
    "OSINTAutomation",
    "InvestigationTechnique",
    "InvestigationConfig",
    "InvestigationResult",
    "AutomationWorkflow",
    "DataFormat",
]
