"""
OSINT Investigation Lifecycle Orchestrator
==========================================

Implements the complete Khera OSINT investigation workflow:
PLAN → COLLECT → PROCESS → ANALYZE → REPORT → REFINE

Each investigation follows a structured lifecycle with full traceability,
multi-source collection, automated analysis, and iterative refinement.

Usage:
    from core.intelligence.osint.investigation_lifecycle import InvestigationOrchestrator

    orchestrator = InvestigationOrchestrator()
    investigation = orchestrator.create_investigation(
        title="Corporate threat assessment",
        objectives=["Map attack surface", "Identify data leaks"],
        targets=["example.com", "key_personnel"]
    )
    results = await orchestrator.execute(investigation.id)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
from uuid import uuid4

try:
    from ..base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class InvestigationPhase(Enum):
    PLANNING = "planning"
    COLLECTION = "collection"
    PROCESSING = "processing"
    ANALYSIS = "analysis"
    REPORTING = "reporting"
    REFINEMENT = "refinement"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class InvestigationPriority(Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


@dataclass
class InvestigationObjective:
    description: str
    priority: InvestigationPriority
    success_criteria: List[str]
    assigned_agents: List[str] = field(default_factory=list)
    status: str = "pending"


@dataclass
class DataSource:
    name: str
    type: str  # social_media, website, forum, darknet, public_records, etc.
    targets: List[str]
    collection_params: Dict[str, Any] = field(default_factory=dict)
    enabled: bool = True


@dataclass
class CollectionResult:
    source: str
    timestamp: datetime
    data: Dict[str, Any]
    metadata: Dict[str, Any] = field(default_factory=dict)
    hash: Optional[str] = None


@dataclass
class AnalysisReport:
    findings: List[str]
    patterns: List[Dict[str, Any]]
    risk_score: float
    recommendations: List[str]
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Investigation:
    id: str
    title: str
    objectives: List[InvestigationObjective]
    targets: List[str]
    sources: List[DataSource]
    phase: InvestigationPhase = InvestigationPhase.PLANNING
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    collected_data: List[CollectionResult] = field(default_factory=list)
    analysis_reports: List[AnalysisReport] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class InvestigationOrchestrator(BaseModule):
    """Manages the complete OSINT investigation lifecycle."""

    def __init__(
        self,
        collectors: Optional[Dict[str, Callable]] = None,
        processors: Optional[Dict[str, Callable]] = None,
        analyzers: Optional[Dict[str, Callable]] = None,
        config: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(config)
        self.investigations: Dict[str, Investigation] = {}
        self.collectors = collectors or {}
        self.processors = processors or {}
        self.analyzers = analyzers or {}

    def create_investigation(
        self,
        title: str,
        objectives: List[Dict[str, Any]],
        targets: List[str],
        sources: Optional[List[Dict[str, Any]]] = None,
    ) -> Investigation:
        """Create a new investigation with defined scope."""
        inv_id = str(uuid4())
        
        obj_list = [
            InvestigationObjective(
                description=obj["description"],
                priority=InvestigationPriority(obj.get("priority", "medium")),
                success_criteria=obj.get("success_criteria", []),
            )
            for obj in objectives
        ]
        
        source_list = [
            DataSource(
                name=src["name"],
                type=src["type"],
                targets=src.get("targets", targets),
                collection_params=src.get("params", {}),
            )
            for src in (sources or [])
        ]
        
        investigation = Investigation(
            id=inv_id,
            title=title,
            objectives=obj_list,
            targets=targets,
            sources=source_list,
        )
        
        self.investigations[inv_id] = investigation
        return investigation

    async def execute(self, investigation_id: str) -> Investigation:
        """Execute the complete investigation lifecycle."""
        inv = self.investigations.get(investigation_id)
        if not inv:
            raise ValueError(f"Investigation {investigation_id} not found")

        # Phase 1: PLAN
        inv.phase = InvestigationPhase.PLANNING
        await self._plan_phase(inv)

        # Phase 2: COLLECT
        inv.phase = InvestigationPhase.COLLECTION
        await self._collect_phase(inv)

        # Phase 3: PROCESS
        inv.phase = InvestigationPhase.PROCESSING
        await self._process_phase(inv)

        # Phase 4: ANALYZE
        inv.phase = InvestigationPhase.ANALYSIS
        await self._analyze_phase(inv)

        # Phase 5: REPORT
        inv.phase = InvestigationPhase.REPORTING
        await self._report_phase(inv)

        # Phase 6: REFINE
        inv.phase = InvestigationPhase.REFINEMENT
        await self._refine_phase(inv)

        inv.phase = InvestigationPhase.COMPLETED
        inv.updated_at = datetime.utcnow()
        return inv

    async def _plan_phase(self, inv: Investigation):
        """Refine objectives and select data sources."""
        # Validate objectives and targets
        for obj in inv.objectives:
            if not obj.success_criteria:
                obj.success_criteria = [f"Gather relevant data for: {obj.description}"]
        
        # Auto-select sources if not specified
        if not inv.sources:
            inv.sources = self._recommend_sources(inv.targets)

    async def _collect_phase(self, inv: Investigation):
        """Gather data from all configured sources."""
        for source in inv.sources:
            if not source.enabled:
                continue
            
            collector = self.collectors.get(source.type)
            if not collector:
                continue
            
            try:
                data = await collector(source.targets, source.collection_params)
                result = CollectionResult(
                    source=source.name,
                    timestamp=datetime.utcnow(),
                    data=data,
                    metadata={"source_type": source.type},
                )
                inv.collected_data.append(result)
            except Exception as exc:
                inv.metadata.setdefault("errors", []).append(
                    {"phase": "collection", "source": source.name, "error": str(exc)}
                )

    async def _process_phase(self, inv: Investigation):
        """Normalize, deduplicate, and enrich collected data."""
        for result in inv.collected_data:
            processor = self.processors.get(result.source)
            if processor:
                try:
                    result.data = await processor(result.data)
                except Exception as exc:
                    inv.metadata.setdefault("errors", []).append(
                        {"phase": "processing", "source": result.source, "error": str(exc)}
                    )

    async def _analyze_phase(self, inv: Investigation):
        """Extract patterns, correlations, and insights."""
        for analyzer_name, analyzer_fn in self.analyzers.items():
            try:
                report = await analyzer_fn(inv.collected_data, inv.objectives)
                inv.analysis_reports.append(report)
            except Exception as exc:
                inv.metadata.setdefault("errors", []).append(
                    {"phase": "analysis", "analyzer": analyzer_name, "error": str(exc)}
                )

    async def _report_phase(self, inv: Investigation):
        """Generate structured deliverables."""
        summary = {
            "investigation_id": inv.id,
            "title": inv.title,
            "targets": inv.targets,
            "sources_queried": len(inv.sources),
            "data_points_collected": len(inv.collected_data),
            "analysis_reports": len(inv.analysis_reports),
            "key_findings": [],
            "risk_scores": [],
        }
        
        for report in inv.analysis_reports:
            summary["key_findings"].extend(report.findings[:3])
            summary["risk_scores"].append(report.risk_score)
        
        inv.metadata["executive_summary"] = summary

    async def _refine_phase(self, inv: Investigation):
        """Identify gaps and recommend follow-up actions."""
        completed_objectives = sum(
            1 for obj in inv.objectives if obj.status == "completed"
        )
        total_objectives = len(inv.objectives)
        
        if completed_objectives < total_objectives:
            inv.metadata["refinement_needed"] = True
            inv.metadata["incomplete_objectives"] = [
                obj.description for obj in inv.objectives if obj.status != "completed"
            ]
        else:
            inv.metadata["refinement_needed"] = False

    def _recommend_sources(self, targets: List[str]) -> List[DataSource]:
        """Auto-recommend data sources based on targets."""
        sources = []
        for target in targets:
            if "." in target:  # likely a domain
                sources.append(DataSource(
                    name=f"web_investigation_{target}",
                    type="website",
                    targets=[target],
                ))
            if "@" in target:  # email
                sources.append(DataSource(
                    name=f"email_investigation_{target}",
                    type="email_osint",
                    targets=[target],
                ))
        return sources

    def get_investigation(self, investigation_id: str) -> Optional[Investigation]:
        return self.investigations.get(investigation_id)

    def list_investigations(self, phase: Optional[InvestigationPhase] = None) -> List[Investigation]:
        if phase:
            return [inv for inv in self.investigations.values() if inv.phase == phase]
        return list(self.investigations.values())


# Example usage
if __name__ == "__main__":
    async def dummy_collector(targets, params):
        return {"targets": targets, "data": ["sample1", "sample2"]}

    orchestrator = InvestigationOrchestrator(
        collectors={"website": dummy_collector},
    )

    investigation = orchestrator.create_investigation(
        title="Test Investigation",
        objectives=[
            {
                "description": "Map attack surface",
                "priority": "high",
                "success_criteria": ["List all subdomains"],
            }
        ],
        targets=["example.com"],
        sources=[
            {"name": "web_scrape", "type": "website", "targets": ["example.com"]}
        ],
    )

    print(f"Created investigation: {investigation.id}")
    print(f"Objectives: {len(investigation.objectives)}")
    print(f"Sources: {len(investigation.sources)}")
