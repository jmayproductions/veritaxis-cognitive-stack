"""
ONIS (OSINT Network Intelligence System) v1.0 — Agent Swarm
============================================================

8-agent swarm for structured OSINT extraction across 7 phases.

AGENTS:
1. EntityExtractionAgent — Load and classify entities
2. NetworkMappingAgent — Build network topology
3. SystemsAgent — Identify operational systems
4. LanguageAgent — Extract communication patterns
5. BehaviorAgent — Identify behavioral patterns
6. FinancialAgent — Analyze financial flows
7. TacticsAgent — Extract tactical mechanisms
8. SynthesisAgent — Generate system synthesis report

Zero speculation. Evidence-based extraction only.
"""

from pathlib import Path
from typing import List, Dict, Optional
from collections import Counter

from .models import (
    Entity, EntityType, EntityCategory,
    Relationship, RelationshipType,
    BehavioralPattern, PatternType,
    FinancialFlow,
    TacticMechanism, TacticType,
    SystemStructure, SystemType,
    ConfidenceLevel,
    AnalysisResult
)
from .engine import ONISEngine


# ============================================================================
# AGENT 1: ENTITY EXTRACTION
# ============================================================================

class EntityExtractionAgent:
    """
    Extracts and classifies entities from dataset.
    
    Loads knowledge graph entities, persons registry, and extracted entities.
    """
    
    def __init__(self, engine: ONISEngine):
        self.engine = engine
    
    def extract(self, data_path: Path) -> List[Entity]:
        """
        Load all entities from dataset.
        
        Args:
            data_path: Path to Epstein-research-data-main
        
        Returns:
            List of Entity objects
        """
        self.engine.load_dataset(data_path)
        return list(self.engine.entities.values())
    
    def get_summary(self) -> Dict:
        """Generate entity summary statistics."""
        entities = list(self.engine.entities.values())
        
        return {
            "total_entities": len(entities),
            "by_type": Counter([e.entity_type.value for e in entities]),
            "by_category": Counter([e.category.value for e in entities if e.category]),
            "with_aliases": len([e for e in entities if e.aliases]),
            "with_doc_counts": len([e for e in entities if e.document_count > 0]),
            "top_10_by_mentions": sorted(
                [(e.name, e.document_count) for e in entities if e.document_count > 0],
                key=lambda x: -x[1]
            )[:10]
        }


# ============================================================================
# AGENT 2: NETWORK MAPPING
# ============================================================================

class NetworkMappingAgent:
    """
    Maps network topology and identifies structural patterns.
    
    Analyzes relationships to find clusters, central nodes, peripheral nodes.
    """
    
    def __init__(self, engine: ONISEngine):
        self.engine = engine
    
    def map_network(self) -> Dict:
        """
        Build network topology map.
        
        Returns:
            Dict with clusters, centrality, and node classifications
        """
        return self.engine.extract_network_clusters()
    
    def generate_report(self, network_data: Dict) -> str:
        """Generate network analysis report."""
        report = "NETWORK TOPOLOGY ANALYSIS\n"
        report += "=" * 60 + "\n\n"
        
        report += f"Total Clusters: {len(network_data['clusters'])}\n"
        report += f"Central Nodes (top 10%): {len(network_data['central_nodes'])}\n"
        report += f"Peripheral Nodes (≤2 connections): {len(network_data['peripheral_nodes'])}\n\n"
        
        # Top 10 central nodes
        report += "Top 10 Most Connected Entities:\n"
        sorted_nodes = sorted(
            network_data['degree_centrality'].items(),
            key=lambda x: -x[1]
        )[:10]
        
        for eid, degree in sorted_nodes:
            entity = self.engine.entities[eid]
            report += f"  {entity.name} ({entity.entity_type.value}): {degree} connections\n"
        
        # Largest clusters
        report += "\nLargest Network Clusters:\n"
        sorted_clusters = sorted(network_data['clusters'], key=lambda c: -len(c))[:5]
        for i, cluster in enumerate(sorted_clusters, 1):
            report += f"  Cluster {i}: {len(cluster)} entities\n"
        
        return report


# ============================================================================
# AGENT 3: SYSTEMS IDENTIFICATION
# ============================================================================

class SystemsAgent:
    """
    Identifies operational systems and structures.
    
    Finds financial routing, communication networks, social access systems.
    """
    
    def __init__(self, engine: ONISEngine):
        self.engine = engine
    
    def identify_systems(self) -> List[SystemStructure]:
        """
        Identify all operational systems.
        
        Returns:
            List of SystemStructure objects
        """
        return self.engine.identify_systems()
    
    def generate_report(self, systems: List[SystemStructure]) -> str:
        """Generate systems analysis report."""
        report = "OPERATIONAL SYSTEMS ANALYSIS\n"
        report += "=" * 60 + "\n\n"
        
        report += f"Total Systems Identified: {len(systems)}\n\n"
        
        for system in systems:
            report += f"{system.name}\n"
            report += f"  Type: {system.system_type.value}\n"
            report += f"  Components: {len(system.components)}\n"
            report += f"  Inputs: {', '.join(system.inputs)}\n"
            report += f"  Outputs: {', '.join(system.outputs)}\n"
            report += f"  Confidence: {system.confidence.value.upper()}\n"
            report += f"  Description: {system.description}\n\n"
        
        return report


# ============================================================================
# AGENT 4: LANGUAGE PATTERN EXTRACTION
# ============================================================================

class LanguageAgent:
    """
    Extracts language patterns, code words, and communication vernacular.
    
    NOTE: Requires full-text corpus access for production use.
    """
    
    def __init__(self, engine: ONISEngine):
        self.engine = engine
    
    def extract_patterns(self) -> List:
        """
        Extract language patterns from communications.
        
        Returns:
            List of LanguagePattern objects (placeholder for now)
        """
        return self.engine.extract_language_patterns()
    
    def generate_report(self) -> str:
        """Generate language analysis report."""
        report = "LANGUAGE & COMMUNICATION PATTERNS\n"
        report += "=" * 60 + "\n\n"
        
        report += "NOTE: Full language pattern extraction requires full-text corpus access.\n"
        report += "This analysis requires querying the pages_fts table in full_text_corpus.db\n"
        report += "for recurring phrases, euphemisms, and contextual language patterns.\n\n"
        
        report += "Production implementation would include:\n"
        report += "  - Recurring phrase detection\n"
        report += "  - Code word extraction\n"
        report += "  - Euphemism identification\n"
        report += "  - Contextual meaning inference\n"
        report += "  - Communication style analysis\n"
        
        return report


# ============================================================================
# AGENT 5: BEHAVIORAL PATTERN IDENTIFICATION
# ============================================================================

class BehaviorAgent:
    """
    Identifies behavioral patterns from relationship data.
    
    Finds travel patterns, scheduling behaviors, communication timing.
    """
    
    def __init__(self, engine: ONISEngine):
        self.engine = engine
    
    def identify_patterns(self) -> List[BehavioralPattern]:
        """
        Identify behavioral patterns.
        
        Returns:
            List of BehavioralPattern objects
        """
        return self.engine.identify_behavioral_patterns()
    
    def generate_report(self, patterns: List[BehavioralPattern]) -> str:
        """Generate behavioral patterns report."""
        report = "BEHAVIORAL PATTERNS ANALYSIS\n"
        report += "=" * 60 + "\n\n"
        
        report += f"Total Patterns Identified: {len(patterns)}\n\n"
        
        # Group by pattern type
        by_type = {}
        for p in patterns:
            if p.pattern_type not in by_type:
                by_type[p.pattern_type] = []
            by_type[p.pattern_type].append(p)
        
        for pattern_type, type_patterns in by_type.items():
            report += f"{pattern_type.value.upper()} ({len(type_patterns)} patterns)\n"
            report += "-" * 60 + "\n"
            
            for pattern in sorted(type_patterns, key=lambda p: -p.repeatability)[:5]:
                report += f"  {pattern.name}\n"
                report += f"    Repeatability: {pattern.repeatability}\n"
                report += f"    Entities: {len(pattern.entities)}\n"
                report += f"    Confidence: {pattern.confidence.value.upper()}\n"
                report += f"    Description: {pattern.description}\n\n"
        
        return report


# ============================================================================
# AGENT 6: FINANCIAL FLOW ANALYSIS
# ============================================================================

class FinancialAgent:
    """
    Analyzes financial flows, intermediaries, and transaction patterns.
    
    Maps money movement through shell companies and identifies concentration points.
    """
    
    def __init__(self, engine: ONISEngine):
        self.engine = engine
    
    def analyze_flows(self) -> List[FinancialFlow]:
        """
        Analyze financial flows.
        
        Returns:
            List of FinancialFlow objects
        """
        return self.engine.analyze_financial_flows()
    
    def generate_report(self, flows: List[FinancialFlow]) -> str:
        """Generate financial flow analysis report."""
        report = "FINANCIAL FLOW ANALYSIS\n"
        report += "=" * 60 + "\n\n"
        
        report += f"Total Flows Identified: {len(flows)}\n"
        report += f"Flows with Intermediaries: {len([f for f in flows if f.intermediaries])}\n"
        report += f"High Confidence Flows: {len([f for f in flows if f.confidence == ConfidenceLevel.HIGH])}\n\n"
        
        # Intermediary analysis
        intermediary_counts = Counter()
        for flow in flows:
            for intermediary_id in flow.intermediaries:
                intermediary_counts[intermediary_id] += 1
        
        if intermediary_counts:
            report += "Most Frequent Intermediaries:\n"
            for entity_id, count in intermediary_counts.most_common(10):
                entity = self.engine.entities[entity_id]
                report += f"  {entity.name} ({entity.entity_type.value}): {count} flows\n"
            report += "\n"
        
        # High-confidence flows
        high_conf = [f for f in flows if f.confidence == ConfidenceLevel.HIGH]
        if high_conf:
            report += "Sample High-Confidence Flows:\n"
            for flow in high_conf[:5]:
                source = self.engine.entities[flow.source_id]
                target = self.engine.entities[flow.target_id]
                report += f"  {source.name} → {target.name}\n"
                if flow.intermediaries:
                    intermediaries = [self.engine.entities[i].name for i in flow.intermediaries]
                    report += f"    via: {', '.join(intermediaries)}\n"
                if flow.amount:
                    report += f"    Amount: ${flow.amount:,.2f} {flow.currency}\n"
                report += f"    Evidence: {len(flow.evidence)} documents\n\n"
        
        return report


# ============================================================================
# AGENT 7: TACTICAL MECHANISMS EXTRACTION
# ============================================================================

class TacticsAgent:
    """
    Extracts repeatable tactical mechanisms from network data.
    
    Finds reputation shielding, access brokering, legal maneuvering patterns.
    """
    
    def __init__(self, engine: ONISEngine):
        self.engine = engine
    
    def identify_tactics(self) -> List[TacticMechanism]:
        """
        Identify tactical mechanisms.
        
        Returns:
            List of TacticMechanism objects
        """
        return self.engine.identify_tactics()
    
    def generate_report(self, tactics: List[TacticMechanism]) -> str:
        """Generate tactics analysis report."""
        report = "TACTICAL MECHANISMS ANALYSIS\n"
        report += "=" * 60 + "\n\n"
        
        report += f"Total Tactics Identified: {len(tactics)}\n\n"
        
        # Group by tactic type
        by_type = {}
        for t in tactics:
            if t.tactic_type not in by_type:
                by_type[t.tactic_type] = []
            by_type[t.tactic_type].append(t)
        
        for tactic_type, type_tactics in by_type.items():
            report += f"{tactic_type.value.upper()} ({len(type_tactics)} tactics)\n"
            report += "-" * 60 + "\n"
            
            for tactic in type_tactics:
                report += f"  {tactic.name}\n"
                report += f"    Description: {tactic.description}\n"
                report += f"    How It Works: {tactic.how_it_works}\n"
                report += f"    Entities Involved: {len(tactic.entities)}\n"
                report += f"    Effectiveness: {tactic.effectiveness_score:.1f}/100\n"
                report += f"    Confidence: {tactic.confidence.value.upper()}\n\n"
        
        return report


# ============================================================================
# AGENT 8: SYSTEM SYNTHESIS
# ============================================================================

class SynthesisAgent:
    """
    Generates comprehensive system synthesis report.
    
    Combines findings from all 7 phases into architectural overview.
    """
    
    def __init__(self, engine: ONISEngine):
        self.engine = engine
    
    def synthesize(
        self,
        network_data: Dict,
        systems: List[SystemStructure],
        tactics: List[TacticMechanism],
        financial_flows: List[FinancialFlow]
    ) -> Dict:
        """
        Generate system synthesis.
        
        Args:
            network_data: Network topology
            systems: Operational systems
            tactics: Tactical mechanisms
            financial_flows: Financial flows
        
        Returns:
            Dict with synthesis summary
        """
        return self.engine.synthesize_system_architecture(
            network_data, systems, tactics, financial_flows
        )
    
    def generate_executive_summary(self, result: AnalysisResult) -> str:
        """Generate executive summary of complete analysis."""
        report = "ONIS EXECUTIVE SUMMARY\n"
        report += "=" * 60 + "\n\n"
        
        report += f"Analysis Date: {result.generated_at.strftime('%Y-%m-%d %H:%M')}\n\n"
        
        # Network overview
        report += "NETWORK ARCHITECTURE\n"
        report += "-" * 60 + "\n"
        synthesis = result.synthesis
        net_arch = synthesis.get("network_architecture", {})
        report += f"Total Entities: {net_arch.get('total_entities', 0)}\n"
        report += f"Total Relationships: {net_arch.get('total_relationships', 0)}\n"
        report += f"Network Clusters: {net_arch.get('cluster_count', 0)}\n"
        report += f"Central Nodes: {net_arch.get('central_node_count', 0)}\n"
        report += f"Peripheral Nodes: {net_arch.get('peripheral_node_count', 0)}\n\n"
        
        # Operational systems
        report += "OPERATIONAL SYSTEMS\n"
        report += "-" * 60 + "\n"
        op_sys = synthesis.get("operational_systems", {})
        report += f"Systems Identified: {op_sys.get('count', 0)}\n"
        report += f"High Confidence: {op_sys.get('high_confidence_count', 0)}\n"
        if "types" in op_sys:
            report += "By Type:\n"
            for sys_type, count in op_sys["types"].items():
                report += f"  {sys_type}: {count}\n"
        report += "\n"
        
        # Financial architecture
        report += "FINANCIAL ARCHITECTURE\n"
        report += "-" * 60 + "\n"
        fin_arch = synthesis.get("financial_architecture", {})
        report += f"Financial Flows: {fin_arch.get('flow_count', 0)}\n"
        report += f"Flows via Intermediaries: {fin_arch.get('intermediary_count', 0)}\n"
        report += f"Shell Companies: {fin_arch.get('shell_company_count', 0)}\n\n"
        
        # Tactical mechanisms
        report += "TACTICAL MECHANISMS\n"
        report += "-" * 60 + "\n"
        tactics = synthesis.get("tactical_mechanisms", {})
        report += f"Tactics Identified: {tactics.get('count', 0)}\n"
        report += f"High Confidence: {tactics.get('high_confidence_count', 0)}\n"
        if "types" in tactics:
            report += "By Type:\n"
            for tac_type, count in tactics["types"].items():
                report += f"  {tac_type}: {count}\n"
        report += "\n"
        
        # Cross-domain interactions
        report += "CROSS-DOMAIN INTERACTION MAP\n"
        report += "-" * 60 + "\n"
        interaction = synthesis.get("interaction_map", {})
        report += f"Finance-Media Overlaps: {interaction.get('finance_media_overlap', 0)}\n"
        report += f"Political-Financial Overlaps: {interaction.get('political_financial_overlap', 0)}\n"
        report += f"Legal Network Density: {interaction.get('legal_network_density', 0)} connections\n\n"
        
        # Behavioral patterns
        report += "BEHAVIORAL PATTERNS\n"
        report += "-" * 60 + "\n"
        report += f"Patterns Identified: {len(result.behaviors)}\n"
        high_conf_behaviors = [b for b in result.behaviors if b.confidence == ConfidenceLevel.HIGH]
        report += f"High Confidence: {len(high_conf_behaviors)}\n\n"
        
        # Confidence gaps
        if result.confidence_gaps:
            report += "CONFIDENCE GAPS\n"
            report += "-" * 60 + "\n"
            for gap in result.confidence_gaps:
                report += f"  • {gap}\n"
            report += "\n"
        
        # Final assessment
        report += "ASSESSMENT\n"
        report += "-" * 60 + "\n"
        high_conf_findings = result.get_high_confidence_findings()
        total_high_conf = sum(len(v) for v in high_conf_findings.values())
        report += f"Total High-Confidence Findings: {total_high_conf}\n"
        report += f"Analysis Completeness: "
        
        # Calculate completeness score
        completeness = 0
        if result.entities: completeness += 20
        if result.relationships: completeness += 20
        if result.systems: completeness += 15
        if result.behaviors: completeness += 15
        if result.financial_flows: completeness += 15
        if result.tactics: completeness += 15
        
        report += f"{completeness}%\n\n"
        
        report += "This analysis is based solely on structured data extraction from the\n"
        report += "Epstein Files DOJ release. All findings are evidence-weighted and\n"
        report += "marked with appropriate confidence levels. No speculative conclusions.\n"
        
        return report


# ============================================================================
# ORCHESTRATOR (CONVENIENCE WRAPPER)
# ============================================================================

class ONISOrchestrator:
    """
    Orchestrates all 8 agents in sequence.
    
    Convenience wrapper for running complete ONIS analysis.
    """
    
    def __init__(self):
        self.engine = ONISEngine()
        
        self.entity_agent = EntityExtractionAgent(self.engine)
        self.network_agent = NetworkMappingAgent(self.engine)
        self.systems_agent = SystemsAgent(self.engine)
        self.language_agent = LanguageAgent(self.engine)
        self.behavior_agent = BehaviorAgent(self.engine)
        self.financial_agent = FinancialAgent(self.engine)
        self.tactics_agent = TacticsAgent(self.engine)
        self.synthesis_agent = SynthesisAgent(self.engine)
    
    def run_full_analysis(self, data_path: Path) -> AnalysisResult:
        """
        Run complete multi-agent analysis.
        
        Args:
            data_path: Path to Epstein-research-data-main
        
        Returns:
            Complete AnalysisResult
        """
        # Run engine's full pipeline
        result = self.engine.run_full_analysis(data_path)
        
        return result
    
    def generate_all_reports(self, result: AnalysisResult) -> Dict[str, str]:
        """
        Generate all agent reports.
        
        Args:
            result: Completed AnalysisResult
        
        Returns:
            Dict mapping agent name to report text
        """
        reports = {}
        
        # Agent-specific reports
        reports["entity_summary"] = str(self.entity_agent.get_summary())
        reports["network_analysis"] = self.network_agent.generate_report(result.entity_network)
        reports["systems_analysis"] = self.systems_agent.generate_report(result.systems)
        reports["language_analysis"] = self.language_agent.generate_report()
        reports["behavioral_analysis"] = self.behavior_agent.generate_report(result.behaviors)
        reports["financial_analysis"] = self.financial_agent.generate_report(result.financial_flows)
        reports["tactical_analysis"] = self.tactics_agent.generate_report(result.tactics)
        reports["executive_summary"] = self.synthesis_agent.generate_executive_summary(result)
        
        return reports
