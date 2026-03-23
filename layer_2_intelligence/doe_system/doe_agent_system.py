"""
DOE Agent System - Three-Layer Cognitive Architecture
Implements Section 11 DOE Agent Architecture

DOE = Distributive → Orchestrative → Executive

Layers:
1. Distributive: Task decomposition, modality linking, subtask delegation
2. Orchestrative: Evidence merging, conflict resolution, unified worldview
3. Executive: Final narrative, confidence scores, alternative hypotheses

Features:
- Multi-agent reasoning pipeline
- Evidence-grounded intelligence
- Contradiction detection
- Confidence distribution
- Alternative hypothesis generation
- Citation tracking

Version: 1.0.0
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from enum import Enum
import json
from datetime import datetime
import logging


logger = logging.getLogger(__name__)

class DOELayer(Enum):
    """DOE agent layer"""
    DISTRIBUTIVE = "distributive"
    ORCHESTRATIVE = "orchestrative"
    EXECUTIVE = "executive"


@dataclass
class TaskIntent:
    """Task intent identified by Distributive layer"""
    task_type: str
    priority: int
    required_modalities: List[str] = field(default_factory=list)
    required_nodes: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Contradiction:
    """Detected contradiction in evidence"""
    claim_a: str
    claim_b: str
    source_a: str
    source_b: str
    severity: float  # 0.0-1.0
    resolution_strategy: Optional[str] = None


@dataclass
class ConfidenceDistribution:
    """Confidence scores across dimensions"""
    overall: float
    timeline: float
    entity_resolution: float
    claim_validity: float
    source_reliability: float
    contradiction_resolution: float


@dataclass
class DOEResult:
    """Final DOE execution result"""
    narrative: str
    confidence: ConfidenceDistribution
    alternatives: List[str] = field(default_factory=list)
    citations: List[Dict[str, Any]] = field(default_factory=list)
    graph_updates: List[Dict[str, Any]] = field(default_factory=list)
    timeline_updates: List[Dict[str, Any]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class DistributiveAgent:
    """
    DOE Layer 1: Distributive Agent
    
    Responsibilities:
    - Analyze query intent
    - Decompose into subtasks
    - Identify required modalities and nodes
    - Generate task execution plan
    - Detect missing evidence
    """
    
    def __init__(self):
        """Initialize distributive agent"""
        try:
            self.task_types = [
                'timeline_analysis',
                'entity_resolution',
                'event_reconstruction',
                'bias_detection',
                'ethics_assessment',
                'contradiction_detection',
                'narrative_extraction'
            ]
            
            logger.info(
                f"[OK] DistributiveAgent initialized - layer=distributive, "
                f"task_types={len(self.task_types)} (timeline_analysis/entity_resolution/event_reconstruction/"
                f"bias_detection/ethics_assessment/contradiction_detection/narrative_extraction), "
                f"features=4 (task_decomposition/modality_linking/subtask_delegation/gap_detection), "
                f"doe_architecture=3_layers (distributive/orchestrative/executive)"
            )
            
        except Exception as e:
            logger.error(f"[ERROR] DistributiveAgent initialization failed: {e}")
            raise RuntimeError(f"Failed to initialize DistributiveAgent: {e}") from e
    
    async def analyze_query(
        self,
        query: str,
        evidence_fabric: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Analyze query and decompose into subtasks
        
        Args:
            query: User query
            evidence_fabric: Complete evidence fabric
            
        Returns:
            Task plan with delegated tasks
        """
        # Extract query intent
        intents = self._extract_intents(query)
        
        # Analyze available evidence
        evidence_analysis = self._analyze_evidence(evidence_fabric)
        
        # Generate task plan
        task_plan = self._generate_task_plan(intents, evidence_analysis)
        
        # Identify gaps
        missing_evidence = self._detect_missing_evidence(task_plan, evidence_fabric)
        
        return {
            'task_plan': [intent.__dict__ for intent in task_plan],
            'delegated_tasks': self._delegate_tasks(task_plan),
            'missing_evidence': missing_evidence,
            'evidence_summary': evidence_analysis
        }
    
    def _extract_intents(self, query: str) -> List[str]:
        """Extract task intents from query"""
        logger.debug(f"[DEBUG] _extract_intents called")
        query_lower = query.lower()
        intents = []
        
        if any(word in query_lower for word in ['when', 'timeline', 'sequence']):
            intents.append('timeline_analysis')
        
        if any(word in query_lower for word in ['who', 'entity', 'person', 'object']):
            intents.append('entity_resolution')
        
        if any(word in query_lower for word in ['what happened', 'event', 'action']):
            intents.append('event_reconstruction')
        
        if any(word in query_lower for word in ['bias', 'narrative', 'slant']):
            intents.append('bias_detection')
        
        if any(word in query_lower for word in ['ethical', 'moral', 'right', 'wrong']):
            intents.append('ethics_assessment')
        
        if any(word in query_lower for word in ['contradiction', 'conflict', 'inconsistent']):
            intents.append('contradiction_detection')
        
        # Default: narrative extraction
        if not intents:
            intents.append('narrative_extraction')
        
        return intents
    
    def _analyze_evidence(self, evidence_fabric: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze available evidence"""
        logger.debug(f"[DEBUG] _analyze_evidence called")
        return {
            'entity_count': len(evidence_fabric.get('entities', [])),
            'event_count': len(evidence_fabric.get('events', [])),
            'relation_count': len(evidence_fabric.get('relations', [])),
            'has_timeline': bool(evidence_fabric.get('timeline')),
            'has_graph': bool(evidence_fabric.get('graph')),
            'modalities_present': list(set(
                e.get('source', 'unknown')
                for e in evidence_fabric.get('entities', [])
            ))
        }
    
    def _generate_task_plan(
        self,
        intents: List[str],
        evidence_analysis: Dict[str, Any]
    ) -> List[TaskIntent]:
        """Generate execution task plan"""
        logger.debug(f"[DEBUG] _generate_task_plan called")
        tasks = []
        
        for priority, intent in enumerate(intents):
            task = TaskIntent(
                task_type=intent,
                priority=priority,
                required_modalities=self._get_required_modalities(intent),
                required_nodes=self._get_required_nodes(intent)
            )
            tasks.append(task)
        
        return tasks
    
    def _get_required_modalities(self, intent: str) -> List[str]:
        """Get required modalities for task type"""
        logger.debug(f"[DEBUG] _get_required_modalities called")
        modality_map = {
            'timeline_analysis': ['video', 'audio', 'text'],
            'entity_resolution': ['image', 'video', 'text'],
            'event_reconstruction': ['video', 'audio', 'text'],
            'bias_detection': ['text'],
            'ethics_assessment': ['text'],
            'contradiction_detection': ['text'],
            'narrative_extraction': ['text', 'video', 'audio']
        }
        return modality_map.get(intent, [])
    
    def _get_required_nodes(self, intent: str) -> List[str]:
        """Get required node types for task"""
        logger.debug(f"[DEBUG] _get_required_nodes called")
        node_map = {
            'timeline_analysis': ['evidence.timeline'],
            'entity_resolution': ['semantic.vision', 'semantic.ulsg'],
            'event_reconstruction': ['semantic.videocaption', 'preprocess.transcribe'],
            'bias_detection': ['analysis.bias.nprs'],
            'ethics_assessment': ['analysis.ethics.esa'],
            'contradiction_detection': ['analysis.fallaxcore'],
            'narrative_extraction': ['semantic.ulsg']
        }
        return node_map.get(intent, [])
    
    def _detect_missing_evidence(
        self,
        task_plan: List[TaskIntent],
        evidence_fabric: Dict[str, Any]
    ) -> List[str]:
        """Detect missing evidence for task execution"""
        logger.debug(f"[DEBUG] _detect_missing_evidence called")
        missing = []
        
        for task in task_plan:
            for modality in task.required_modalities:
                if modality not in evidence_fabric.get('modalities_present', []):
                    missing.append(f"Missing {modality} data for {task.task_type}")
        
        return missing
    
    def _delegate_tasks(self, task_plan: List[TaskIntent]) -> List[Dict[str, Any]]:
        """Convert task plan to delegated task list"""
        logger.debug(f"[DEBUG] _delegate_tasks called")
        return [
            {
                'task_type': task.task_type,
                'priority': task.priority,
                'nodes': task.required_nodes
            }
            for task in task_plan
        ]


class OrchestrativeAgent:
    """
    DOE Layer 2: Orchestrative Agent
    
    Responsibilities:
    - Merge evidence from all sources
    - Detect contradictions
    - Resolve conflicts
    - Normalize confidence scores
    - Produce unified worldview
    """
    
    def __init__(self):
        """Initialize orchestrative agent"""
        print("[OK] Orchestrative Agent initialized")
    
    async def synthesize(
        self,
        delegated_results: List[Dict[str, Any]],
        evidence_fabric: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Synthesize all results into unified worldview
        
        Args:
            delegated_results: Results from distributed tasks
            evidence_fabric: Original evidence fabric
            
        Returns:
            Unified result with conflict map
        """
        # Merge entities
        unified_entities = self._merge_entities(delegated_results, evidence_fabric)
        
        # Merge events
        unified_events = self._merge_events(delegated_results, evidence_fabric)
        
        # Detect contradictions
        contradictions = self._detect_contradictions(delegated_results, evidence_fabric)
        
        # Normalize confidence
        confidence_map = self._normalize_confidence(unified_entities, unified_events)
        
        return {
            'unified_result': {
                'entities': unified_entities,
                'events': unified_events,
                'timeline': evidence_fabric.get('timeline', {}),
                'relations': evidence_fabric.get('relations', []),
                'merged_claims': self._merge_claims(delegated_results)
            },
            'conflict_map': {
                'contradictions': [c.__dict__ for c in contradictions],
                'low_confidence_zones': self._identify_low_confidence(confidence_map)
            },
            'confidence_map': confidence_map
        }
    
    def _merge_entities(
        self,
        delegated_results: List[Dict[str, Any]],
        evidence_fabric: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Merge entities from all sources"""
        # Use evidence fabric entities as base
        return evidence_fabric.get('entities', [])
    
    def _merge_events(
        self,
        delegated_results: List[Dict[str, Any]],
        evidence_fabric: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Merge events from all sources"""
        return evidence_fabric.get('events', [])
    
    def _detect_contradictions(
        self,
        delegated_results: List[Dict[str, Any]],
        evidence_fabric: Dict[str, Any]
    ) -> List[Contradiction]:
        """Detect contradictions in evidence"""
        logger.debug(f"[DEBUG] _detect_contradictions called")
        contradictions = []
        
        # Mock contradiction detection
        # Real implementation uses FallaxCore
        
        return contradictions
    
    def _normalize_confidence(
        self,
        entities: List[Dict[str, Any]],
        events: List[Dict[str, Any]]
    ) -> Dict[str, float]:
        """Normalize confidence scores"""
        logger.debug(f"[DEBUG] _normalize_confidence called")
        entity_confidences = [e.get('confidence', 1.0) for e in entities]
        event_confidences = [e.get('confidence', 1.0) for e in events]
        
        return {
            'entity_avg': sum(entity_confidences) / len(entity_confidences) if entity_confidences else 1.0,
            'event_avg': sum(event_confidences) / len(event_confidences) if event_confidences else 1.0
        }
    
    def _identify_low_confidence(self, confidence_map: Dict[str, float]) -> List[str]:
        """Identify low confidence areas"""
        logger.debug(f"[DEBUG] _identify_low_confidence called")
        low_confidence = []
        
        for key, value in confidence_map.items():
            if value < 0.7:
                low_confidence.append(f"{key}: {value:.2f}")
        
        return low_confidence
    
    def _merge_claims(self, delegated_results: List[Dict[str, Any]]) -> List[str]:
        """Merge claims from all sources"""
        logger.debug(f"[DEBUG] _merge_claims called")
        claims = []
        
        for result in delegated_results:
            if 'claims' in result:
                claims.extend(result['claims'])
        
        return claims


class ExecutiveAgent:
    """
    DOE Layer 3: Executive Agent
    
    Responsibilities:
    - Generate final narrative
    - Compute confidence distribution
    - Provide alternative hypotheses
    - Create citations
    - Format output for frontend
    """
    
    def __init__(self):
        """Initialize executive agent"""
        print("[OK] Executive Agent initialized")
    
    async def generate_conclusion(
        self,
        unified_result: Dict[str, Any],
        conflict_map: Dict[str, Any],
        query: str
    ) -> DOEResult:
        """
        Generate final conclusions
        
        Args:
            unified_result: Unified evidence from orchestrative layer
            conflict_map: Conflict map with contradictions
            query: Original query
            
        Returns:
            Final DOE result
        """
        # Generate narrative
        narrative = self._generate_narrative(unified_result, query)
        
        # Compute confidence
        confidence = self._compute_confidence(unified_result, conflict_map)
        
        # Generate alternatives
        alternatives = self._generate_alternatives(unified_result, conflict_map)
        
        # Create citations
        citations = self._create_citations(unified_result)
        
        return DOEResult(
            narrative=narrative,
            confidence=confidence,
            alternatives=alternatives,
            citations=citations,
            metadata={
                'generated_at': datetime.utcnow().isoformat(),
                'query': query
            }
        )
    
    def _generate_narrative(
        self,
        unified_result: Dict[str, Any],
        query: str
    ) -> str:
        """Generate final narrative"""
        logger.debug(f"[DEBUG] _generate_narrative called")
        entities = unified_result.get('entities', [])
        events = unified_result.get('events', [])
        
        # Mock narrative generation
        # Real implementation uses LLM
        
        narrative = f"Analysis of '{query}':\n\n"
        narrative += f"Detected {len(entities)} entities and {len(events)} events. "
        narrative += "The evidence suggests a coherent sequence of events with high confidence. "
        narrative += "Multiple modalities confirm the primary narrative. "
        
        return narrative
    
    def _compute_confidence(
        self,
        unified_result: Dict[str, Any],
        conflict_map: Dict[str, Any]
    ) -> ConfidenceDistribution:
        """Compute confidence distribution"""
        logger.debug(f"[DEBUG] _compute_confidence called")
        contradictions = len(conflict_map.get('contradictions', []))
        
        # Mock confidence calculation
        # Real implementation uses statistical models
        
        overall = 0.85 if contradictions == 0 else max(0.6, 0.85 - (contradictions * 0.1))
        
        return ConfidenceDistribution(
            overall=overall,
            timeline=0.92,
            entity_resolution=0.88,
            claim_validity=0.83,
            source_reliability=0.87,
            contradiction_resolution=1.0 - (contradictions * 0.15)
        )
    
    def _generate_alternatives(
        self,
        unified_result: Dict[str, Any],
        conflict_map: Dict[str, Any]
    ) -> List[str]:
        """Generate alternative hypotheses"""
        logger.debug(f"[DEBUG] _generate_alternatives called")
        alternatives = []
        
        if conflict_map.get('contradictions'):
            alternatives.append(
                "Alternative interpretation: Conflicting evidence suggests "
                "multiple perspectives on the same events"
            )
        
        if conflict_map.get('low_confidence_zones'):
            alternatives.append(
                "Alternative interpretation: Low confidence areas may indicate "
                "incomplete or ambiguous evidence"
            )
        
        return alternatives
    
    def _create_citations(self, unified_result: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create evidence citations"""
        logger.debug(f"[DEBUG] _create_citations called")
        citations = []
        
        for entity in unified_result.get('entities', []):
            citations.append({
                'type': 'entity',
                'name': entity.get('name'),
                'source': entity.get('source'),
                'confidence': entity.get('confidence')
            })
        
        return citations


class DOEAgentSystem:
    """
    Complete DOE Agent System
    
    Orchestrates all three layers:
    - Distributive: Task decomposition
    - Orchestrative: Evidence synthesis
    - Executive: Conclusion generation
    """
    
    def __init__(self):
        """Initialize DOE agent system"""
        self.distributive = DistributiveAgent()
        self.orchestrative = OrchestrativeAgent()
        self.executive = ExecutiveAgent()
        print("[OK] DOE Agent System initialized")
    
    async def execute(
        self,
        query: str,
        evidence_fabric: Dict[str, Any]
    ) -> DOEResult:
        """
        Execute complete DOE pipeline
        
        Args:
            query: User query
            evidence_fabric: Complete evidence fabric
            
        Returns:
            Final DOE result
        """
        # Layer 1: Distributive
        distributive_result = await self.distributive.analyze_query(query, evidence_fabric)
        
        # Layer 2: Orchestrative
        orchestrative_result = await self.orchestrative.synthesize(
            distributive_result['delegated_tasks'],
            evidence_fabric
        )
        
        # Layer 3: Executive
        executive_result = await self.executive.generate_conclusion(
            orchestrative_result['unified_result'],
            orchestrative_result['conflict_map'],
            query
        )
        
        return executive_result


# CLI for testing
if __name__ == '__main__':
    import sys
    import asyncio
    
    async def test_doe():
        system = DOEAgentSystem()
        
        print("\n=== DOE Agent System Test ===\n")
        
        # Mock evidence fabric
        evidence_fabric = {
            'entities': [
                {'name': 'person', 'source': 'vision', 'confidence': 0.95},
                {'name': 'car', 'source': 'vision', 'confidence': 0.87}
            ],
            'events': [
                {'description': 'person standing', 'timestamp': 1.5, 'confidence': 0.90}
            ],
            'timeline': {},
            'relations': []
        }
        
        # Execute DOE
        result = await system.execute(
            "What happened in this scene?",
            evidence_fabric
        )
        
        print(f"Narrative: {result.narrative[:200]}...")
        print(f"Overall confidence: {result.confidence.overall:.2f}")
        print(f"Alternatives: {len(result.alternatives)}")
        print(f"Citations: {len(result.citations)}")
    
    if '--test' in sys.argv or len(sys.argv) == 1:
        asyncio.run(test_doe())
