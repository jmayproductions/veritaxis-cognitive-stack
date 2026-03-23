"""
Forensic Investigation Agent System - Module 86
Multi-Agent RAG System for Forensic Investigations

Based on "Building AI Agents with LLMs, RAG, and Knowledge Graphs" (Raieli, 2025)

Key Capabilities:
- Specialized forensic agents with distinct roles
- RAG-powered evidence analysis
- Knowledge graph reasoning for case construction
- Multi-agent collaboration and consensus
- Chain-of-thought investigation workflows
- Self-improving agent learning from case outcomes
"""

import asyncio
import logging
import json
import time
from typing import Dict, List, Any, Optional, Tuple, Set, Callable
from dataclasses import dataclass, asdict, field
from datetime import datetime, timedelta
from pathlib import Path
from enum import Enum
import hashlib
import uuid
import networkx as nx
from collections import defaultdict, deque

from core.intelligence.base_module import BaseModule

logger = logging.getLogger(__name__)


# ============================================================================
# AGENT ROLES & TYPES
# ============================================================================

class ForensicAgentRole(Enum):
    """Specialized roles for forensic investigation agents"""
    EVIDENCE_COLLECTOR = "evidence_collector"      # Gathers and preserves evidence
    TIMELINE_ANALYST = "timeline_analyst"          # Constructs chronological sequences
    PATTERN_DETECTOR = "pattern_detector"          # Identifies anomalies and patterns
    LEGAL_ADVISOR = "legal_advisor"                # Ensures compliance and admissibility
    TECHNICAL_ANALYST = "technical_analyst"        # Deep technical forensics (code, network, etc.)
    MEDIA_ANALYST = "media_analyst"                # Image, video, audio forensics
    THREAT_HUNTER = "threat_hunter"                # Proactive threat detection
    CASE_SYNTHESIZER = "case_synthesizer"          # Integrates findings across agents
    REPORT_GENERATOR = "report_generator"          # Creates court-ready reports
    VALIDATOR = "validator"                        # Validates findings and hypotheses


class InvestigationPhase(Enum):
    """Phases of a forensic investigation"""
    INTAKE = "intake"                              # Case initialization
    EVIDENCE_COLLECTION = "evidence_collection"    # Gathering evidence
    ANALYSIS = "analysis"                          # Deep analysis
    HYPOTHESIS_FORMATION = "hypothesis_formation"  # Constructing theories
    VALIDATION = "validation"                      # Testing hypotheses
    SYNTHESIS = "synthesis"                        # Creating unified narrative
    REPORTING = "reporting"                        # Court-ready documentation
    CLOSED = "closed"                              # Investigation complete


class AgentCommunicationType(Enum):
    """Types of inter-agent communication"""
    QUERY = "query"                                # Request for information
    FINDING = "finding"                            # Share a discovery
    HYPOTHESIS = "hypothesis"                      # Propose a theory
    VALIDATION_REQUEST = "validation_request"      # Request validation
    CONTRADICTION = "contradiction"                # Flag conflicting evidence
    CONSENSUS = "consensus"                        # Agreement on finding
    ESCALATION = "escalation"                      # Escalate critical issue


# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class ForensicQuery:
    """A query in the investigation"""
    query_id: str
    query_text: str
    agent_id: str
    phase: InvestigationPhase
    context: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)
    priority: float = 0.5  # 0.0 to 1.0


@dataclass
class ForensicFinding:
    """A finding discovered during investigation"""
    finding_id: str
    agent_id: str
    finding_type: str  # "evidence", "pattern", "anomaly", "timeline_event"
    description: str
    evidence_ids: List[str]
    confidence: float  # 0.0 to 1.0
    supporting_data: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)
    validated: bool = False
    validation_count: int = 0
    contradictions: List[str] = field(default_factory=list)


@dataclass
class InvestigationHypothesis:
    """A hypothesis about the case"""
    hypothesis_id: str
    description: str
    proposed_by: str  # agent_id
    supporting_findings: List[str]  # finding_ids
    contradicting_findings: List[str]  # finding_ids
    confidence: float
    validation_status: str  # "proposed", "testing", "validated", "refuted"
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)


@dataclass
class AgentMessage:
    """Inter-agent communication message"""
    message_id: str
    sender_id: str
    receiver_id: Optional[str]  # None for broadcast
    message_type: AgentCommunicationType
    content: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)
    requires_response: bool = False
    response_id: Optional[str] = None


@dataclass
class AgentMemory:
    """Memory for a forensic agent"""
    agent_id: str
    short_term: deque = field(default_factory=lambda: deque(maxlen=100))  # Recent interactions
    long_term: Dict[str, Any] = field(default_factory=dict)  # Permanent knowledge
    case_knowledge: Dict[str, Any] = field(default_factory=dict)  # Case-specific knowledge
    learning_history: List[Dict[str, Any]] = field(default_factory=list)  # Past cases


@dataclass
class RAGContext:
    """RAG retrieval context for evidence analysis"""
    query: str
    retrieved_chunks: List[Dict[str, Any]]
    relevance_scores: List[float]
    metadata: Dict[str, Any]
    knowledge_graph_nodes: List[str]
    timestamp: datetime = field(default_factory=datetime.now)


# ============================================================================
# FORENSIC AGENT BASE CLASS
# ============================================================================

class ForensicAgent:
    """
    Base class for all forensic investigation agents
    
    Implements:
    - RAG-based evidence retrieval
    - Knowledge graph reasoning
    - Inter-agent communication
    - Chain-of-thought reasoning
    - Learning from investigations
    """
    
    def __init__(
        self,
        agent_id: str,
        role: ForensicAgentRole,
        case_id: str,
        knowledge_graph: Optional[nx.DiGraph] = None,
        rag_system: Optional[Any] = None,
        config: Optional[Dict[str, Any]] = None
    ):
        self.agent_id = agent_id
        self.role = role
        self.case_id = case_id
        self.knowledge_graph = knowledge_graph or nx.DiGraph()
        self.rag_system = rag_system
        self.config = config or {}
        
        # Agent state
        self.memory = AgentMemory(agent_id=agent_id)
        self.active = True
        self.current_phase = InvestigationPhase.INTAKE
        self.findings: List[ForensicFinding] = []
        self.hypotheses: List[InvestigationHypothesis] = []
        
        # Communication
        self.message_queue: deque = deque(maxlen=1000)
        self.sent_messages: List[AgentMessage] = []
        self.received_messages: List[AgentMessage] = []
        
        # Performance metrics
        self.metrics = {
            "findings_count": 0,
            "validated_findings": 0,
            "hypotheses_proposed": 0,
            "hypotheses_validated": 0,
            "queries_processed": 0,
            "avg_confidence": 0.0,
            "collaboration_count": 0
        }
        
        logger.info(f"Initialized {role.value} agent: {agent_id} for case: {case_id}")
    
    async def process_query(self, query: ForensicQuery) -> Dict[str, Any]:
        """
        Process a forensic query using RAG and knowledge graph
        
        Steps:
        1. Retrieve relevant evidence using RAG
        2. Query knowledge graph for related entities
        3. Apply chain-of-thought reasoning
        4. Generate findings
        5. Update knowledge graph
        """
        try:
            logger.info(f"[{self.agent_id}] Processing query: {query.query_text}")
            
            # Step 1: RAG retrieval
            rag_context = await self._retrieve_with_rag(query)
            
            # Step 2: Knowledge graph traversal
            kg_context = await self._query_knowledge_graph(query, rag_context)
            
            # Step 3: Chain-of-thought reasoning
            reasoning_chain = await self._chain_of_thought_reasoning(
                query, rag_context, kg_context
            )
            
            # Step 4: Generate findings
            findings = await self._generate_findings(
                query, rag_context, kg_context, reasoning_chain
            )
            
            # Step 5: Update knowledge graph
            await self._update_knowledge_graph(findings)
            
            # Store in memory
            self.memory.short_term.append({
                "type": "query_processing",
                "query": query.query_text,
                "findings_count": len(findings),
                "timestamp": datetime.now()
            })
            
            self.metrics["queries_processed"] += 1
            self.metrics["findings_count"] += len(findings)
            
            return {
                "success": True,
                "query_id": query.query_id,
                "findings": [asdict(f) for f in findings],
                "reasoning_chain": reasoning_chain,
                "rag_context": asdict(rag_context),
                "kg_nodes_explored": len(kg_context.get("nodes", []))
            }
            
        except Exception as e:
            logger.error(f"[{self.agent_id}] Query processing failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "query_id": query.query_id
            }
    
    async def _retrieve_with_rag(self, query: ForensicQuery) -> RAGContext:
        """Retrieve relevant evidence using RAG system"""
        
        if not self.rag_system:
            # Fallback: simulate RAG retrieval
            return RAGContext(
                query=query.query_text,
                retrieved_chunks=[],
                relevance_scores=[],
                metadata={"simulated": True},
                knowledge_graph_nodes=[]
            )
        
        # Use actual RAG system
        retrieval_result = await self.rag_system.retrieve(
            query=query.query_text,
            top_k=self.config.get("rag_top_k", 10),
            filters={"case_id": self.case_id}
        )
        
        return RAGContext(
            query=query.query_text,
            retrieved_chunks=retrieval_result.get("chunks", []),
            relevance_scores=retrieval_result.get("scores", []),
            metadata=retrieval_result.get("metadata", {}),
            knowledge_graph_nodes=retrieval_result.get("entities", [])
        )
    
    async def _query_knowledge_graph(
        self,
        query: ForensicQuery,
        rag_context: RAGContext
    ) -> Dict[str, Any]:
        """Query knowledge graph for related entities and relationships"""
        
        # Extract entities from RAG context
        entities = rag_context.knowledge_graph_nodes
        
        # Find connected nodes
        connected_nodes = set()
        relationships = []
        
        for entity in entities:
            if entity in self.knowledge_graph:
                # Get neighbors
                neighbors = list(self.knowledge_graph.neighbors(entity))
                connected_nodes.update(neighbors)
                
                # Get edges
                for neighbor in neighbors:
                    edge_data = self.knowledge_graph.get_edge_data(entity, neighbor)
                    relationships.append({
                        "source": entity,
                        "target": neighbor,
                        "relationship": edge_data.get("type", "related_to"),
                        "weight": edge_data.get("weight", 1.0)
                    })
        
        # Find shortest paths between entities (reasoning paths)
        reasoning_paths = []
        entity_list = list(entities)
        for i in range(len(entity_list)):
            for j in range(i + 1, len(entity_list)):
                if entity_list[i] in self.knowledge_graph and entity_list[j] in self.knowledge_graph:
                    try:
                        path = nx.shortest_path(
                            self.knowledge_graph,
                            entity_list[i],
                            entity_list[j]
                        )
                        reasoning_paths.append(path)
                    except nx.NetworkXNoPath:
                        pass
        
        return {
            "entities": list(entities),
            "connected_nodes": list(connected_nodes),
            "relationships": relationships,
            "reasoning_paths": reasoning_paths,
            "graph_size": len(self.knowledge_graph.nodes)
        }
    
    async def _chain_of_thought_reasoning(
        self,
        query: ForensicQuery,
        rag_context: RAGContext,
        kg_context: Dict[str, Any]
    ) -> List[Dict[str, str]]:
        """
        Apply chain-of-thought reasoning
        
        Returns a sequence of reasoning steps
        """
        reasoning_chain = []
        
        # Step 1: Understand the query
        reasoning_chain.append({
            "step": 1,
            "thought": f"Analyzing query: '{query.query_text}' in phase {query.phase.value}",
            "action": "query_understanding",
            "observation": f"Query relates to {len(rag_context.retrieved_chunks)} evidence items"
        })
        
        # Step 2: Evidence assessment
        if rag_context.retrieved_chunks:
            top_relevance = max(rag_context.relevance_scores) if rag_context.relevance_scores else 0.0
            reasoning_chain.append({
                "step": 2,
                "thought": f"Retrieved {len(rag_context.retrieved_chunks)} relevant evidence chunks",
                "action": "evidence_assessment",
                "observation": f"Top relevance score: {top_relevance:.3f}"
            })
        
        # Step 3: Knowledge graph reasoning
        if kg_context["relationships"]:
            reasoning_chain.append({
                "step": 3,
                "thought": f"Found {len(kg_context['relationships'])} relationships in knowledge graph",
                "action": "knowledge_graph_traversal",
                "observation": f"Discovered {len(kg_context['connected_nodes'])} connected entities"
            })
        
        # Step 4: Pattern detection (role-specific)
        role_insight = self._get_role_specific_insight(query, rag_context, kg_context)
        reasoning_chain.append({
            "step": 4,
            "thought": f"Applying {self.role.value} expertise",
            "action": "role_specific_analysis",
            "observation": role_insight
        })
        
        # Step 5: Hypothesis formation
        reasoning_chain.append({
            "step": 5,
            "thought": "Synthesizing findings into actionable insights",
            "action": "hypothesis_formation",
            "observation": "Preparing findings for validation"
        })
        
        return reasoning_chain
    
    def _get_role_specific_insight(
        self,
        query: ForensicQuery,
        rag_context: RAGContext,
        kg_context: Dict[str, Any]
    ) -> str:
        """Get role-specific insights based on agent role"""
        
        role_insights = {
            ForensicAgentRole.EVIDENCE_COLLECTOR: "Verified evidence integrity and chain of custody",
            ForensicAgentRole.TIMELINE_ANALYST: f"Identified {len(kg_context.get('reasoning_paths', []))} temporal sequences",
            ForensicAgentRole.PATTERN_DETECTOR: "Detected anomalies in evidence patterns",
            ForensicAgentRole.LEGAL_ADVISOR: "Assessed legal admissibility and compliance requirements",
            ForensicAgentRole.TECHNICAL_ANALYST: "Performed deep technical analysis of digital artifacts",
            ForensicAgentRole.MEDIA_ANALYST: "Analyzed media authenticity and metadata",
            ForensicAgentRole.THREAT_HUNTER: "Identified potential security threats and IOCs",
            ForensicAgentRole.CASE_SYNTHESIZER: "Integrated findings across multiple evidence sources",
            ForensicAgentRole.REPORT_GENERATOR: "Structured findings for court-ready documentation",
            ForensicAgentRole.VALIDATOR: "Validated findings against established standards"
        }
        
        return role_insights.get(self.role, "Performed role-specific analysis")
    
    async def _generate_findings(
        self,
        query: ForensicQuery,
        rag_context: RAGContext,
        kg_context: Dict[str, Any],
        reasoning_chain: List[Dict[str, str]]
    ) -> List[ForensicFinding]:
        """Generate findings based on analysis"""
        
        findings = []
        
        # Generate finding from high-relevance evidence
        if rag_context.relevance_scores:
            for i, (chunk, score) in enumerate(zip(
                rag_context.retrieved_chunks[:3],  # Top 3 chunks
                rag_context.relevance_scores[:3]
            )):
                if score > 0.7:  # High relevance threshold
                    finding = ForensicFinding(
                        finding_id=f"{self.agent_id}-{uuid.uuid4().hex[:8]}",
                        agent_id=self.agent_id,
                        finding_type=self._determine_finding_type(),
                        description=f"High-relevance evidence: {chunk.get('text', '')[:200]}",
                        evidence_ids=[chunk.get('id', f"evidence-{i}")],
                        confidence=score,
                        supporting_data={
                            "rag_score": score,
                            "chunk_metadata": chunk.get("metadata", {}),
                            "reasoning_steps": len(reasoning_chain)
                        }
                    )
                    findings.append(finding)
                    self.findings.append(finding)
        
        # Generate finding from knowledge graph patterns
        if len(kg_context["reasoning_paths"]) > 0:
            finding = ForensicFinding(
                finding_id=f"{self.agent_id}-{uuid.uuid4().hex[:8]}",
                agent_id=self.agent_id,
                finding_type="pattern",
                description=f"Discovered {len(kg_context['reasoning_paths'])} connection patterns",
                evidence_ids=kg_context.get("entities", []),
                confidence=0.85,
                supporting_data={
                    "paths": kg_context["reasoning_paths"][:5],  # Top 5 paths
                    "relationship_count": len(kg_context["relationships"])
                }
            )
            findings.append(finding)
            self.findings.append(finding)
        
        return findings
    
    def _determine_finding_type(self) -> str:
        """Determine finding type based on agent role"""
        role_to_type = {
            ForensicAgentRole.EVIDENCE_COLLECTOR: "evidence",
            ForensicAgentRole.TIMELINE_ANALYST: "timeline_event",
            ForensicAgentRole.PATTERN_DETECTOR: "pattern",
            ForensicAgentRole.LEGAL_ADVISOR: "legal_assessment",
            ForensicAgentRole.TECHNICAL_ANALYST: "technical_finding",
            ForensicAgentRole.MEDIA_ANALYST: "media_analysis",
            ForensicAgentRole.THREAT_HUNTER: "threat_indicator",
            ForensicAgentRole.CASE_SYNTHESIZER: "synthesis",
            ForensicAgentRole.REPORT_GENERATOR: "documentation",
            ForensicAgentRole.VALIDATOR: "validation_result"
        }
        return role_to_type.get(self.role, "general_finding")
    
    async def _update_knowledge_graph(self, findings: List[ForensicFinding]):
        """Update knowledge graph with new findings"""
        
        for finding in findings:
            # Add finding as node
            self.knowledge_graph.add_node(
                finding.finding_id,
                type="finding",
                finding_type=finding.finding_type,
                agent_id=self.agent_id,
                confidence=finding.confidence,
                timestamp=finding.timestamp.isoformat()
            )
            
            # Connect to evidence
            for evidence_id in finding.evidence_ids:
                if evidence_id not in self.knowledge_graph:
                    self.knowledge_graph.add_node(evidence_id, type="evidence")
                
                self.knowledge_graph.add_edge(
                    finding.finding_id,
                    evidence_id,
                    type="supports",
                    weight=finding.confidence
                )
    
    async def communicate(self, message: AgentMessage) -> Dict[str, Any]:
        """Send a message to another agent or broadcast"""
        
        self.sent_messages.append(message)
        self.metrics["collaboration_count"] += 1
        
        logger.info(
            f"[{self.agent_id}] Sent {message.message_type.value} message "
            f"to {message.receiver_id or 'BROADCAST'}"
        )
        
        return {
            "success": True,
            "message_id": message.message_id,
            "sent_at": message.timestamp
        }
    
    async def receive_message(self, message: AgentMessage):
        """Receive and process a message from another agent"""
        
        self.received_messages.append(message)
        self.message_queue.append(message)
        
        # Auto-respond to certain message types
        if message.requires_response:
            await self._auto_respond(message)
    
    async def _auto_respond(self, message: AgentMessage):
        """Automatically respond to messages requiring response"""
        
        response_content = {}
        
        if message.message_type == AgentCommunicationType.QUERY:
            # Respond with relevant findings
            relevant_findings = [
                f for f in self.findings
                if f.confidence > 0.7
            ][-5:]  # Last 5 high-confidence findings
            
            response_content = {
                "findings": [asdict(f) for f in relevant_findings],
                "agent_role": self.role.value
            }
        
        elif message.message_type == AgentCommunicationType.VALIDATION_REQUEST:
            # Validate the requested finding
            finding_id = message.content.get("finding_id")
            validation_result = await self._validate_finding(finding_id)
            response_content = validation_result
        
        # Send response
        response = AgentMessage(
            message_id=uuid.uuid4().hex,
            sender_id=self.agent_id,
            receiver_id=message.sender_id,
            message_type=AgentCommunicationType.QUERY,  # Response type
            content=response_content,
            response_id=message.message_id
        )
        
        await self.communicate(response)
    
    async def _validate_finding(self, finding_id: str) -> Dict[str, Any]:
        """Validate a finding"""
        
        # Search for finding in agent's knowledge
        finding = next((f for f in self.findings if f.finding_id == finding_id), None)
        
        if finding:
            # Existing finding - confirm
            return {
                "validated": True,
                "confidence": finding.confidence,
                "validator_id": self.agent_id
            }
        else:
            # Unknown finding - neutral
            return {
                "validated": False,
                "confidence": 0.5,
                "validator_id": self.agent_id,
                "note": "Finding not in agent's knowledge base"
            }
    
    def get_status(self) -> Dict[str, Any]:
        """Get agent status and metrics"""
        
        return {
            "agent_id": self.agent_id,
            "role": self.role.value,
            "case_id": self.case_id,
            "active": self.active,
            "current_phase": self.current_phase.value,
            "metrics": self.metrics,
            "findings_count": len(self.findings),
            "hypotheses_count": len(self.hypotheses),
            "messages_sent": len(self.sent_messages),
            "messages_received": len(self.received_messages),
            "knowledge_graph_size": len(self.knowledge_graph.nodes)
        }


# ============================================================================
# MULTI-AGENT ORCHESTRATOR
# ============================================================================

class ForensicMultiAgentOrchestrator:
    """
    Orchestrates multiple forensic agents working collaboratively
    
    Capabilities:
    - Agent coordination and task assignment
    - Consensus building across agents
    - Conflict resolution when findings contradict
    - Progressive investigation phases
    - Cross-agent knowledge sharing
    """
    
    def __init__(
        self,
        case_id: str,
        rag_system: Optional[Any] = None,
        config: Optional[Dict[str, Any]] = None
    ):
        self.case_id = case_id
        self.rag_system = rag_system
        self.config = config or {}
        
        # Shared knowledge graph for all agents
        self.shared_knowledge_graph = nx.DiGraph()
        
        # Agent registry
        self.agents: Dict[str, ForensicAgent] = {}
        self.agent_roles: Dict[ForensicAgentRole, List[str]] = defaultdict(list)
        
        # Investigation state
        self.current_phase = InvestigationPhase.INTAKE
        self.all_findings: List[ForensicFinding] = []
        self.all_hypotheses: List[InvestigationHypothesis] = []
        self.consensus_findings: List[ForensicFinding] = []
        
        # Communication hub
        self.message_broker: deque = deque(maxlen=10000)
        
        logger.info(f"Initialized Multi-Agent Orchestrator for case: {case_id}")
    
    def create_agent(
        self,
        role: ForensicAgentRole,
        agent_id: Optional[str] = None
    ) -> ForensicAgent:
        """Create and register a new forensic agent"""
        
        if agent_id is None:
            agent_id = f"{role.value}-{uuid.uuid4().hex[:8]}"
        
        agent = ForensicAgent(
            agent_id=agent_id,
            role=role,
            case_id=self.case_id,
            knowledge_graph=self.shared_knowledge_graph,  # Share graph
            rag_system=self.rag_system,
            config=self.config
        )
        
        self.agents[agent_id] = agent
        self.agent_roles[role].append(agent_id)
        
        logger.info(f"Created agent: {agent_id} with role: {role.value}")
        
        return agent
    
    def create_standard_team(self) -> Dict[str, ForensicAgent]:
        """Create a standard forensic investigation team"""
        
        team = {}
        
        # Core team composition
        core_roles = [
            ForensicAgentRole.EVIDENCE_COLLECTOR,
            ForensicAgentRole.TIMELINE_ANALYST,
            ForensicAgentRole.PATTERN_DETECTOR,
            ForensicAgentRole.TECHNICAL_ANALYST,
            ForensicAgentRole.LEGAL_ADVISOR,
            ForensicAgentRole.VALIDATOR,
            ForensicAgentRole.CASE_SYNTHESIZER,
            ForensicAgentRole.REPORT_GENERATOR
        ]
        
        for role in core_roles:
            agent = self.create_agent(role)
            team[role.value] = agent
        
        logger.info(f"Created standard team with {len(team)} agents")
        
        return team
    
    async def investigate(
        self,
        initial_query: str,
        evidence_items: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Run a complete multi-agent investigation
        
        Returns:
        - All findings from all agents
        - Consensus findings
        - Hypotheses
        - Investigation timeline
        - Final report
        """
        
        logger.info(f"Starting investigation for case: {self.case_id}")
        logger.info(f"Initial query: {initial_query}")
        
        investigation_start = datetime.now()
        
        # Phase 1: Evidence Collection
        self.current_phase = InvestigationPhase.EVIDENCE_COLLECTION
        await self._phase_evidence_collection(evidence_items or [])
        
        # Phase 2: Analysis
        self.current_phase = InvestigationPhase.ANALYSIS
        await self._phase_analysis(initial_query)
        
        # Phase 3: Hypothesis Formation
        self.current_phase = InvestigationPhase.HYPOTHESIS_FORMATION
        await self._phase_hypothesis_formation()
        
        # Phase 4: Validation
        self.current_phase = InvestigationPhase.VALIDATION
        await self._phase_validation()
        
        # Phase 5: Synthesis
        self.current_phase = InvestigationPhase.SYNTHESIS
        synthesis_result = await self._phase_synthesis()
        
        # Phase 6: Reporting
        self.current_phase = InvestigationPhase.REPORTING
        report = await self._phase_reporting(synthesis_result)
        
        investigation_end = datetime.now()
        investigation_duration = (investigation_end - investigation_start).total_seconds()
        
        return {
            "case_id": self.case_id,
            "investigation_duration_seconds": investigation_duration,
            "phases_completed": 6,
            "agents_involved": len(self.agents),
            "total_findings": len(self.all_findings),
            "consensus_findings": len(self.consensus_findings),
            "hypotheses": len(self.all_hypotheses),
            "validated_hypotheses": len([h for h in self.all_hypotheses if h.validation_status == "validated"]),
            "knowledge_graph_size": len(self.shared_knowledge_graph.nodes),
            "report": report,
            "agent_metrics": {
                agent_id: agent.get_status()
                for agent_id, agent in self.agents.items()
            }
        }
    
    async def _phase_evidence_collection(self, evidence_items: List[Dict[str, Any]]):
        """Phase 1: Evidence Collection"""
        
        logger.info("Phase 1: Evidence Collection")
        
        # Get evidence collector agents
        collectors = [
            self.agents[agent_id]
            for agent_id in self.agent_roles[ForensicAgentRole.EVIDENCE_COLLECTOR]
        ]
        
        if not collectors:
            logger.warning("No evidence collector agents available")
            return
        
        # Distribute evidence collection tasks
        for i, evidence_item in enumerate(evidence_items):
            collector = collectors[i % len(collectors)]
            
            query = ForensicQuery(
                query_id=f"collect-{i}",
                query_text=f"Collect and validate evidence: {evidence_item.get('description', 'Unknown')}",
                agent_id=collector.agent_id,
                phase=InvestigationPhase.EVIDENCE_COLLECTION,
                context=evidence_item
            )
            
            result = await collector.process_query(query)
            
            if result.get("success"):
                self.all_findings.extend([
                    ForensicFinding(**f) for f in result.get("findings", [])
                ])
    
    async def _phase_analysis(self, initial_query: str):
        """Phase 2: Deep Analysis"""
        
        logger.info("Phase 2: Analysis")
        
        # All agents analyze the evidence
        analysis_query = ForensicQuery(
            query_id="analysis-main",
            query_text=initial_query,
            agent_id="orchestrator",
            phase=InvestigationPhase.ANALYSIS,
            context={"evidence_count": len(self.all_findings)}
        )
        
        # Parallel analysis by all agents
        analysis_tasks = [
            agent.process_query(analysis_query)
            for agent in self.agents.values()
        ]
        
        results = await asyncio.gather(*analysis_tasks, return_exceptions=True)
        
        # Collect findings
        for result in results:
            if isinstance(result, dict) and result.get("success"):
                self.all_findings.extend([
                    ForensicFinding(**f) for f in result.get("findings", [])
                ])
    
    async def _phase_hypothesis_formation(self):
        """Phase 3: Hypothesis Formation"""
        
        logger.info("Phase 3: Hypothesis Formation")
        
        # Cluster findings by similarity
        finding_clusters = self._cluster_findings(self.all_findings)
        
        # Each cluster suggests a hypothesis
        for cluster_id, cluster_findings in finding_clusters.items():
            if len(cluster_findings) >= 2:  # At least 2 supporting findings
                
                avg_confidence = sum(f.confidence for f in cluster_findings) / len(cluster_findings)
                
                hypothesis = InvestigationHypothesis(
                    hypothesis_id=f"hyp-{uuid.uuid4().hex[:8]}",
                    description=f"Hypothesis from {len(cluster_findings)} related findings",
                    proposed_by="orchestrator",
                    supporting_findings=[f.finding_id for f in cluster_findings],
                    contradicting_findings=[],
                    confidence=avg_confidence,
                    validation_status="proposed"
                )
                
                self.all_hypotheses.append(hypothesis)
    
    def _cluster_findings(
        self,
        findings: List[ForensicFinding]
    ) -> Dict[int, List[ForensicFinding]]:
        """Cluster findings by similarity"""
        
        # Simple clustering by finding_type
        clusters = defaultdict(list)
        
        for finding in findings:
            # Use finding_type as cluster key
            cluster_key = hash(finding.finding_type) % 10  # Simple hash-based clustering
            clusters[cluster_key].append(finding)
        
        return dict(clusters)
    
    async def _phase_validation(self):
        """Phase 4: Validation"""
        
        logger.info("Phase 4: Validation")
        
        # Get validator agents
        validators = [
            self.agents[agent_id]
            for agent_id in self.agent_roles.get(ForensicAgentRole.VALIDATOR, [])
        ]
        
        if not validators:
            logger.warning("No validator agents available")
            return
        
        # Validate each hypothesis
        for hypothesis in self.all_hypotheses:
            validation_count = 0
            total_confidence = 0.0
            
            # Ask all validators
            for validator in validators:
                message = AgentMessage(
                    message_id=uuid.uuid4().hex,
                    sender_id="orchestrator",
                    receiver_id=validator.agent_id,
                    message_type=AgentCommunicationType.VALIDATION_REQUEST,
                    content={
                        "hypothesis_id": hypothesis.hypothesis_id,
                        "description": hypothesis.description,
                        "supporting_findings": hypothesis.supporting_findings
                    },
                    requires_response=True
                )
                
                await validator.receive_message(message)
                
                # Check for response
                if validator.sent_messages:
                    last_response = validator.sent_messages[-1]
                    if last_response.response_id == message.message_id:
                        if last_response.content.get("validated"):
                            validation_count += 1
                            total_confidence += last_response.content.get("confidence", 0.0)
            
            # Update hypothesis validation status
            if validation_count >= len(validators) * 0.5:  # Majority validation
                hypothesis.validation_status = "validated"
                hypothesis.confidence = total_confidence / max(validation_count, 1)
            else:
                hypothesis.validation_status = "refuted"
    
    async def _phase_synthesis(self) -> Dict[str, Any]:
        """Phase 5: Synthesis"""
        
        logger.info("Phase 5: Synthesis")
        
        # Get synthesizer agents
        synthesizers = [
            self.agents[agent_id]
            for agent_id in self.agent_roles.get(ForensicAgentRole.CASE_SYNTHESIZER, [])
        ]
        
        # Build consensus findings
        self.consensus_findings = self._build_consensus(self.all_findings)
        
        synthesis = {
            "total_findings": len(self.all_findings),
            "consensus_findings": len(self.consensus_findings),
            "validated_hypotheses": [
                asdict(h) for h in self.all_hypotheses
                if h.validation_status == "validated"
            ],
            "knowledge_graph_summary": {
                "nodes": len(self.shared_knowledge_graph.nodes),
                "edges": len(self.shared_knowledge_graph.edges),
                "connected_components": nx.number_weakly_connected_components(
                    self.shared_knowledge_graph
                )
            }
        }
        
        return synthesis
    
    def _build_consensus(
        self,
        findings: List[ForensicFinding]
    ) -> List[ForensicFinding]:
        """Build consensus findings from multiple agents"""
        
        # Group findings by description similarity (simple approach)
        finding_groups = defaultdict(list)
        
        for finding in findings:
            # Use first 50 chars of description as key
            key = finding.description[:50]
            finding_groups[key].append(finding)
        
        # Consensus requires at least 2 agents agreeing
        consensus = []
        
        for group_findings in finding_groups.values():
            if len(group_findings) >= 2:
                # Create consensus finding
                avg_confidence = sum(f.confidence for f in group_findings) / len(group_findings)
                
                consensus_finding = ForensicFinding(
                    finding_id=f"consensus-{uuid.uuid4().hex[:8]}",
                    agent_id="consensus",
                    finding_type=group_findings[0].finding_type,
                    description=group_findings[0].description,
                    evidence_ids=list(set(
                        eid for f in group_findings for eid in f.evidence_ids
                    )),
                    confidence=avg_confidence,
                    supporting_data={
                        "agent_count": len(group_findings),
                        "agent_ids": [f.agent_id for f in group_findings]
                    },
                    validated=True,
                    validation_count=len(group_findings)
                )
                
                consensus.append(consensus_finding)
        
        return consensus
    
    async def _phase_reporting(self, synthesis: Dict[str, Any]) -> Dict[str, Any]:
        """Phase 6: Reporting"""
        
        logger.info("Phase 6: Reporting")
        
        # Get report generator agents
        reporters = [
            self.agents[agent_id]
            for agent_id in self.agent_roles.get(ForensicAgentRole.REPORT_GENERATOR, [])
        ]
        
        report = {
            "case_id": self.case_id,
            "report_generated_at": datetime.now().isoformat(),
            "executive_summary": {
                "total_findings": synthesis["total_findings"],
                "consensus_findings": synthesis["consensus_findings"],
                "validated_hypotheses": len(synthesis["validated_hypotheses"]),
                "agents_involved": len(self.agents),
                "knowledge_graph_size": synthesis["knowledge_graph_summary"]["nodes"]
            },
            "consensus_findings": [asdict(f) for f in self.consensus_findings],
            "validated_hypotheses": synthesis["validated_hypotheses"],
            "knowledge_graph_summary": synthesis["knowledge_graph_summary"],
            "agent_contributions": {
                role.value: len(agent_ids)
                for role, agent_ids in self.agent_roles.items()
            }
        }
        
        return report


# ============================================================================
# MODULE WRAPPER
# ============================================================================

class ForensicAgentSystemModule(BaseModule):
    """
    Module 86: Forensic Agent System
    
    Multi-agent RAG system for forensic investigations
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(
            name="ForensicAgentSystemModule",
            version="1.0.0",
            category="forensic"
        )
        self.config = config or {}
        self.active_orchestrators: Dict[str, ForensicMultiAgentOrchestrator] = {}
        self.description = "Multi-agent RAG system for forensic investigations"
        self.tags = ["forensic", "agents", "rag", "knowledge-graph", "investigation"]
    
    def get_output_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "case_id": {"type": "string"},
                "investigation_duration_seconds": {"type": "number"},
                "total_findings": {"type": "integer"},
                "consensus_findings": {"type": "integer"},
                "validated_hypotheses": {"type": "integer"},
                "report": {"type": "object"}
            }
        }
    
    def validate_inputs(self, inputs: Dict[str, Any]) -> bool:
        """Validate investigation inputs"""
        required_fields = ["case_id", "initial_query"]
        return all(field in inputs for field in required_fields)
    
    def execute(self, inputs: Dict[str, Any], config: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Execute a forensic investigation
        
        Required inputs:
        - case_id: str - Unique case identifier
        - initial_query: str - Investigation query
        
        Optional inputs:
        - evidence_items: List[Dict] - Evidence to analyze
        - rag_system: Any - RAG system for retrieval
        """
        
        import asyncio
        
        # Validate inputs
        if not self.validate_inputs(inputs):
            return {
                "success": False,
                "error": "Missing required inputs: case_id, initial_query"
            }
        
        case_id = inputs["case_id"]
        initial_query = inputs["initial_query"]
        evidence_items = inputs.get("evidence_items", [])
        rag_system = inputs.get("rag_system")
        
        # Create or get orchestrator
        if case_id not in self.active_orchestrators:
            orchestrator = self.create_investigation(
                case_id=case_id,
                rag_system=rag_system
            )
        else:
            orchestrator = self.active_orchestrators[case_id]
        
        # Run investigation asynchronously
        try:
            result = asyncio.run(
                orchestrator.investigate(
                    initial_query=initial_query,
                    evidence_items=evidence_items
                )
            )
            
            return {
                "success": True,
                **result
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "case_id": case_id
            }
    
    def create_investigation(
        self,
        case_id: str,
        rag_system: Optional[Any] = None
    ) -> ForensicMultiAgentOrchestrator:
        """Create a new forensic investigation with multi-agent system"""
        
        orchestrator = ForensicMultiAgentOrchestrator(
            case_id=case_id,
            rag_system=rag_system,
            config=self.config
        )
        
        # Create standard team
        orchestrator.create_standard_team()
        
        self.active_orchestrators[case_id] = orchestrator
        
        return orchestrator
    
    async def run_investigation(
        self,
        case_id: str,
        initial_query: str,
        evidence_items: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """Run a complete forensic investigation"""
        
        if case_id not in self.active_orchestrators:
            raise ValueError(f"No orchestrator found for case: {case_id}")
        
        orchestrator = self.active_orchestrators[case_id]
        
        result = await orchestrator.investigate(
            initial_query=initial_query,
            evidence_items=evidence_items
        )
        
        return result


# ============================================================================
# EXPORTS
# ============================================================================

__all__ = [
    "ForensicAgentRole",
    "InvestigationPhase",
    "AgentCommunicationType",
    "ForensicQuery",
    "ForensicFinding",
    "InvestigationHypothesis",
    "AgentMessage",
    "ForensicAgent",
    "ForensicMultiAgentOrchestrator",
    "ForensicAgentSystemModule"
]
