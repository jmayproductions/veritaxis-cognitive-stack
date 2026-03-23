"""
ONIS (OSINT Network Intelligence System) v1.0 — Extraction Engine
==================================================================

7-phase evidence-based extraction pipeline for network intelligence.

PHASES:
1. Entity & Network Extraction
2. Systems & Structures
3. Language, Code Words & Vernacular
4. Behavioral Patterns
5. Financial Flow Analysis
6. Tactics & Mechanisms
7. System Synthesis

Zero speculation. Pattern-first, proof-weighted analysis.
"""

import json
from pathlib import Path
from typing import List, Dict, Optional, Set, Tuple
from datetime import datetime
from collections import Counter, defaultdict

from .models import (
    Entity, EntityType, EntityCategory,
    Relationship, RelationshipType,
    Communication, CommunicationType,
    BehavioralPattern, PatternType,
    FinancialFlow,
    TacticMechanism, TacticType,
    SystemStructure, SystemType,
    LanguagePattern,
    AnalysisResult,
    ConfidenceLevel
)


# ============================================================================
# ONIS EXTRACTION ENGINE
# ============================================================================

class ONISEngine:
    """
    OSINT Network Intelligence extraction engine.
    
    Loads Epstein dataset and runs 7-phase extraction pipeline.
    """
    
    def __init__(self, data_path: Optional[Path] = None):
        """
        Initialize engine with optional data path.
        
        Args:
            data_path: Path to Epstein-research-data-main directory
        """
        self.data_path = data_path
        self.entities: Dict[int, Entity] = {}
        self.relationships: List[Relationship] = []
        self.communications: List[Communication] = []
        self.next_entity_id = 1
        
    def load_dataset(self, data_path: Path) -> None:
        """Load dataset JSONs and CSVs."""
        self.data_path = Path(data_path)
        
        # Load knowledge graph entities
        kg_entities_path = self.data_path / "knowledge_graph_entities.json"
        if kg_entities_path.exists():
            with open(kg_entities_path, 'r', encoding='utf-8') as f:
                kg_data = json.load(f)
                self._load_kg_entities(kg_data)
        
        # Load knowledge graph relationships
        kg_rels_path = self.data_path / "knowledge_graph_relationships.json"
        if kg_rels_path.exists():
            with open(kg_rels_path, 'r', encoding='utf-8') as f:
                kg_rels = json.load(f)
                self._load_kg_relationships(kg_rels)
        
        # Load persons registry
        persons_path = self.data_path / "persons_registry.json"
        if persons_path.exists():
            with open(persons_path, 'r', encoding='utf-8') as f:
                persons = json.load(f)
                self._enrich_persons(persons)
        
        # Load extracted entities (filtered)
        entities_path = self.data_path / "extracted_entities_filtered.json"
        if entities_path.exists():
            with open(entities_path, 'r', encoding='utf-8') as f:
                extracted = json.load(f)
                self._enrich_from_extracted_entities(extracted)
    
    def _load_kg_entities(self, kg_data: List[Dict]) -> None:
        """Load entities from knowledge graph JSON."""
        for item in kg_data:
            entity_type_map = {
                "person": EntityType.PERSON,
                "organization": EntityType.ORGANIZATION,
                "shell_company": EntityType.SHELL_COMPANY,
                "location": EntityType.LOCATION,
                "property": EntityType.PROPERTY,
                "aircraft": EntityType.AIRCRAFT
            }
            
            etype = entity_type_map.get(item.get("entity_type"), EntityType.PERSON)
            
            # Parse metadata
            metadata = {}
            if item.get("metadata"):
                try:
                    metadata = json.loads(item["metadata"])
                except:
                    metadata = {"raw": item["metadata"]}
            
            # Extract category for persons
            category = None
            if etype == EntityType.PERSON and "person_type" in metadata:
                try:
                    category = EntityCategory(metadata["person_type"])
                except:
                    category = EntityCategory.OTHER
            
            entity = Entity(
                id=item["id"],
                name=item["name"],
                entity_type=etype,
                category=category,
                aliases=[item["aliases"]] if item.get("aliases") else [],
                metadata=metadata
            )
            
            self.entities[entity.id] = entity
            self.next_entity_id = max(self.next_entity_id, entity.id + 1)
    
    def _load_kg_relationships(self, kg_rels: List[Dict]) -> None:
        """Load relationships from knowledge graph JSON."""
        rel_type_map = {
            "traveled_with": RelationshipType.TRAVELED_WITH,
            "associated_with": RelationshipType.ASSOCIATED_WITH,
            "communicated_with": RelationshipType.COMMUNICATED_WITH,
            "owned_by": RelationshipType.OWNED_BY,
            "employed_by": RelationshipType.EMPLOYED_BY,
            "represented_by": RelationshipType.REPRESENTED_BY,
            "paid_by": RelationshipType.PAID_BY,
            "recruited_by": RelationshipType.RECRUITED_BY,
            "related_to": RelationshipType.RELATED_TO,
            "victim_of": RelationshipType.VICTIM_OF
        }
        
        for item in kg_rels:
            rtype = rel_type_map.get(item.get("relationship_type"), RelationshipType.ASSOCIATED_WITH)
            
            # Parse dates
            date_first = None
            date_last = None
            if item.get("date_first"):
                try:
                    date_first = datetime.fromisoformat(item["date_first"])
                except:
                    pass
            if item.get("date_last"):
                try:
                    date_last = datetime.fromisoformat(item["date_last"])
                except:
                    pass
            
            # Parse metadata for evidence
            metadata = {}
            evidence = []
            if item.get("metadata"):
                try:
                    metadata = json.loads(item["metadata"])
                    if "efta" in metadata:
                        evidence.append(metadata["efta"])
                except:
                    pass
            
            # Determine confidence based on weight and evidence
            confidence = ConfidenceLevel.MEDIUM
            weight = item.get("weight", 1.0)
            if weight > 100 or len(evidence) > 5:
                confidence = ConfidenceLevel.HIGH
            elif weight < 5:
                confidence = ConfidenceLevel.LOW
            
            rel = Relationship(
                source_id=item["source_entity_id"],
                target_id=item["target_entity_id"],
                rel_type=rtype,
                weight=weight,
                date_first=date_first,
                date_last=date_last,
                evidence=evidence,
                metadata=metadata,
                confidence=confidence
            )
            
            self.relationships.append(rel)
    
    def _enrich_persons(self, persons: List[Dict]) -> None:
        """Enrich entity data from persons registry."""
        category_map = {
            "perpetrator": EntityCategory.PERPETRATOR,
            "enabler": EntityCategory.ENABLER,
            "victim": EntityCategory.VICTIM,
            "associate": EntityCategory.ASSOCIATE,
            "business": EntityCategory.BUSINESS,
            "celebrity": EntityCategory.CELEBRITY,
            "academic": EntityCategory.ACADEMIC,
            "politician": EntityCategory.POLITICIAN,
            "legal": EntityCategory.LEGAL,
            "socialite": EntityCategory.SOCIALITE,
            "staff": EntityCategory.STAFF,
            "royalty": EntityCategory.ROYALTY,
            "financial": EntityCategory.FINANCIAL,
            "intelligence": EntityCategory.INTELLIGENCE,
            "media": EntityCategory.MEDIA,
            "other": EntityCategory.OTHER
        }
        
        for person in persons:            # Try to match with existing entities by name
            matched = False
            for eid, entity in self.entities.items():
                if entity.entity_type == EntityType.PERSON:
                    if person["name"].lower() == entity.name.lower():
                        # Enrich existing entity
                        for alias in person.get("aliases", []):
                            entity.add_alias(alias)
                        if not entity.category and person.get("category"):
                            entity.category = category_map.get(person["category"], EntityCategory.OTHER)
                        matched = True
                        break
            
            # If no match, might be a redacted name — skip creating new entities here
            # (Dataset already has comprehensive entity list in knowledge_graph)
    
    def _enrich_from_extracted_entities(self, extracted: Dict) -> None:
        """Enrich entity document counts from extracted entities."""
        if "names" in extracted:
            for name_data in extracted["names"]:
                name = name_data["entity_value"]
                doc_count = name_data["document_count"]
                
                # Match to existing entity
                for eid, entity in self.entities.items():
                    if entity.entity_type == EntityType.PERSON:
                        if name.lower() in [entity.name.lower()] + [a.lower() for a in entity.aliases]:
                            entity.document_count = max(entity.document_count, doc_count)
                            break
    
    # ========================================================================
    # PHASE 1: ENTITY & NETWORK EXTRACTION
    # ========================================================================
    
    def extract_network_clusters(self) -> Dict:
        """
        Identify network clusters, central nodes, peripheral nodes.
        
        Returns:
            Dict with clusters, centrality scores, core/peripheral classification
        """
        # Build adjacency map
        adjacency = defaultdict(set)
        for rel in self.relationships:
            adjacency[rel.source_id].add(rel.target_id)
            adjacency[rel.target_id].add(rel.source_id)
        
        # Calculate degree centrality
        degree_centrality = {eid: len(adjacency[eid]) for eid in self.entities.keys()}
        
        # Identify central nodes (top 10% by degree)
        sorted_by_degree = sorted(degree_centrality.items(), key=lambda x: -x[1])
        threshold_idx = max(1, len(sorted_by_degree) // 10)
        central_nodes = [eid for eid, _ in sorted_by_degree[:threshold_idx]]
        peripheral_nodes = [eid for eid, deg in sorted_by_degree if deg <= 2]
        
        # Simple clustering: connected components
        visited = set()
        clusters = []
        
        def dfs(node_id, cluster):
            visited.add(node_id)
            cluster.add(node_id)
            for neighbor in adjacency[node_id]:
                if neighbor not in visited:
                    dfs(neighbor, cluster)
        
        for eid in self.entities.keys():
            if eid not in visited:
                cluster = set()
                dfs(eid, cluster)
                if len(cluster) > 1:
                    clusters.append(cluster)
        
        return {
            "clusters": clusters,
            "central_nodes": central_nodes,
            "peripheral_nodes": peripheral_nodes,
            "degree_centrality": degree_centrality
        }
    
    # ========================================================================
    # PHASE 2: SYSTEMS & STRUCTURES
    # ========================================================================
    
    def identify_systems(self) -> List[SystemStructure]:
        """
        Identify recurring operational systems.
        
        Returns:
            List of SystemStructure objects
        """
        systems = []
        
        # Financial routing system (shell companies → organizations → persons)
        shell_companies = [e for e in self.entities.values() if e.entity_type == EntityType.SHELL_COMPANY]
        if shell_companies:
            owned_by_rels = [r for r in self.relationships if r.rel_type == RelationshipType.OWNED_BY]
            funds_rels = [r for r in self.relationships if r.rel_type == RelationshipType.FUNDS]
            
            if len(shell_companies) >= 3 and (owned_by_rels or funds_rels):
                system = SystemStructure(
                    system_id="SYS_FINANCIAL_ROUTING_001",
                    system_type=SystemType.FINANCIAL_ROUTING,
                    name="Shell Company Financial Routing Network",
                    description="Network of shell companies used for financial transactions",
                    components=[e.id for e in shell_companies],
                    inputs=["Capital transfers", "Asset ownership"],
                    outputs=["Obfuscated financial flows", "Tax structuring"],
                    evidence=[r.evidence[0] for r in owned_by_rels[:5] if r.evidence],
                    confidence=ConfidenceLevel.HIGH if len(shell_companies) > 5 else ConfidenceLevel.MEDIUM
                )
                systems.append(system)
        
        # Communication network (email/phone patterns)
        comm_rels = [r for r in self.relationships if r.rel_type == RelationshipType.COMMUNICATED_WITH]
        if comm_rels:
            # Identify high-frequency comm nodes
            comm_counts = Counter([r.source_id for r in comm_rels] + [r.target_id for r in comm_rels])
            hub_nodes = [eid for eid, count in comm_counts.most_common(10) if count > 20]
            
            if hub_nodes:
                system = SystemStructure(
                    system_id="SYS_COMM_NETWORK_001",
                    system_type=SystemType.COMMUNICATION_NETWORK,
                    name="High-Frequency Communication Network",
                    description="Network of entities with high communication frequency",
                    components=hub_nodes,
                    inputs=["Email traffic", "Phone communications"],
                    outputs=["Coordination", "Information flow"],
                    evidence=[r.evidence[0] for r in comm_rels[:10] if r.evidence],
                    confidence=ConfidenceLevel.HIGH if len(hub_nodes) > 5 else ConfidenceLevel.MEDIUM
                )
                systems.append(system)
        
        # Social access network (celebrities, politicians, royalty)
        high_profile = [
            e for e in self.entities.values()
            if e.entity_type == EntityType.PERSON and e.category in [
                EntityCategory.CELEBRITY, EntityCategory.POLITICIAN,
                EntityCategory.ROYALTY, EntityCategory.FINANCIAL
            ]
        ]
        
        if len(high_profile) >= 5:
            associated_rels = [
                r for r in self.relationships
                if r.source_id in [e.id for e in high_profile]
                or r.target_id in [e.id for e in high_profile]
            ]
            
            system = SystemStructure(
                system_id="SYS_SOCIAL_ACCESS_001",
                system_type=SystemType.SOCIAL_ACCESS_NETWORK,
                name="High-Profile Social Access Network",
                description="Network providing access to celebrities, politicians, and high-net-worth individuals",
                components=[e.id for e in high_profile],
                inputs=["Social connections", "Introductions"],
                outputs=["Access to power structures", "Reputational capital"],
                evidence=[r.evidence[0] for r in associated_rels[:10] if r.evidence],
                confidence=ConfidenceLevel.HIGH
            )
            systems.append(system)
        
        return systems
    
    # ========================================================================
    # PHASE 3: LANGUAGE PATTERNS
    # ========================================================================
    
    def extract_language_patterns(self) -> List[LanguagePattern]:
        """
        Extract recurring language patterns.
        
        NOTE: This requires full-text search on document corpus,
        which would be done via sqlite3 FTS queries in production.
        For now, returns placeholder structure.
        
        Returns:
            List of LanguagePattern objects
        """
        patterns = []
        
        # Placeholder: In production, this would query pages_fts table
        # and extract recurring phrases, code words, euphemisms
        
        return patterns
    
    # ========================================================================
    # PHASE 4: BEHAVIORAL PATTERNS
    # ========================================================================
    
    def identify_behavioral_patterns(self) -> List[BehavioralPattern]:
        """
        Identify behavioral patterns from relationships.
        
        Returns:
            List of BehavioralPattern objects
        """
        patterns = []
        
        # Travel pattern: High frequency of traveled_with relationships
        travel_rels = [r for r in self.relationships if r.rel_type == RelationshipType.TRAVELED_WITH]
        if travel_rels:
            # Group by entity
            travel_by_entity = defaultdict(list)
            for rel in travel_rels:
                travel_by_entity[rel.source_id].append(rel)
                travel_by_entity[rel.target_id].append(rel)
            
            # Identify high-frequency travelers
            for eid, rels in travel_by_entity.items():
                if len(rels) >= 50:
                    pattern = BehavioralPattern(
                        pattern_id=f"PATTERN_TRAVEL_{eid}",
                        pattern_type=PatternType.TRAVEL,
                        name=f"High-Frequency Travel - {self.entities[eid].name}",
                        description=f"Entity traveled with {len(rels)} different individuals/occasions",
                        entities=[eid],
                        evidence=[r.evidence[0] for r in rels[:10] if r.evidence],
                        repeatability=len(rels),
                        confidence=ConfidenceLevel.HIGH if len(rels) > 100 else ConfidenceLevel.MEDIUM
                    )
                    patterns.append(pattern)
        
        # Communication timing pattern: Email bursts
        comm_rels = [r for r in self.relationships if r.rel_type == RelationshipType.COMMUNICATED_WITH and r.metadata.get("email_count")]
        if comm_rels:
            for rel in comm_rels:
                email_count = rel.metadata.get("email_count", 0)
                if email_count > 500:
                    pattern = BehavioralPattern(
                        pattern_id=f"PATTERN_COMM_{rel.source_id}_{rel.target_id}",
                        pattern_type=PatternType.COMMUNICATION_TIMING,
                        name=f"High-Volume Email Communication",
                        description=f"{email_count} emails between entities",
                        entities=[rel.source_id, rel.target_id],
                        evidence=rel.evidence,
                        repeatability=email_count,
                        confidence=ConfidenceLevel.HIGH
                    )
                    patterns.append(pattern)
        
        return patterns
    
    # ========================================================================
    # PHASE 5: FINANCIAL FLOW ANALYSIS
    # ========================================================================
    
    def analyze_financial_flows(self) -> List[FinancialFlow]:
        """
        Analyze financial transaction patterns.
        
        Returns:
            List of FinancialFlow objects
        """
        flows = []
        
        # Extract from paid_by and funds relationships
        payment_rels = [
            r for r in self.relationships
            if r.rel_type in [RelationshipType.PAID_BY, RelationshipType.FUNDS]
        ]
        
        for rel in payment_rels:
            # Extract amount from metadata if present
            amount = None
            if "amount" in rel.metadata:
                try:
                    amount = float(rel.metadata["amount"])
                except:
                    pass
            
            flow = FinancialFlow(
                flow_id=f"FLOW_{rel.source_id}_{rel.target_id}",
                source_id=rel.source_id,
                target_id=rel.target_id,
                amount=amount,
                evidence=rel.evidence,
                confidence=rel.confidence
            )
            flows.append(flow)
        
        # Identify flows through shell companies (intermediaries)
        shell_ids = [e.id for e in self.entities.values() if e.entity_type == EntityType.SHELL_COMPANY]
        for shell_id in shell_ids:
            # Find payments TO shell
            inbound = [r for r in payment_rels if r.target_id == shell_id]
            # Find payments FROM shell
            outbound = [r for r in payment_rels if r.source_id == shell_id]
            
            # If both exist, mark shell as intermediary
            if inbound and outbound:
                for in_rel in inbound:
                    for out_rel in outbound:
                        flow = FinancialFlow(
                            flow_id=f"FLOW_SHELL_{in_rel.source_id}_{out_rel.target_id}",
                            source_id=in_rel.source_id,
                            target_id=out_rel.target_id,
                            intermediaries=[shell_id],
                            evidence=in_rel.evidence + out_rel.evidence,
                            confidence=ConfidenceLevel.HIGH
                        )
                        flows.append(flow)
        
        return flows
    
    # ========================================================================
    # PHASE 6: TACTICS & MECHANISMS
    # ========================================================================
    
    def identify_tactics(self) -> List[TacticMechanism]:
        """
        Identify repeatable tactical mechanisms.
        
        Returns:
            List of TacticMechanism objects
        """
        tactics = []
        
        # Legal representation tactic (represented_by relationships)
        legal_rels = [r for r in self.relationships if r.rel_type == RelationshipType.REPRESENTED_BY]
        if len(legal_rels) >= 3:
            # Group by target (lawyer/firm)
            lawyers = defaultdict(list)
            for rel in legal_rels:
                lawyers[rel.target_id].append(rel)
            
            for lawyer_id, rels in lawyers.items():
                if len(rels) >= 3:
                    tactic = TacticMechanism(
                        tactic_id=f"TACTIC_LEGAL_{lawyer_id}",
                        tactic_type=TacticType.LEGAL_MANEUVERING,
                        name="Centralized Legal Representation",
                        description=f"{self.entities[lawyer_id].name} represents multiple network entities",
                        how_it_works="Single legal representative handles multiple related parties",
                        observed_locations=[r.evidence[0] for r in rels if r.evidence],
                        entities=[lawyer_id] + [r.source_id for r in rels],
                        confidence=ConfidenceLevel.HIGH if len(rels) > 5 else ConfidenceLevel.MEDIUM
                    )
                    tactics.append(tactic)
        
        # Financial obfuscation (shell company usage)
        shell_ids = [e.id for e in self.entities.values() if e.entity_type == EntityType.SHELL_COMPANY]
        if len(shell_ids) >= 5:
            tactic = TacticMechanism(
                tactic_id="TACTIC_SHELL_OBFUSCATION",
                tactic_type=TacticType.FINANCIAL_OBFUSCATION,
                name="Shell Company Financial Obfuscation",
                description="Use of multiple shell companies to obscure financial flows",
                how_it_works="Layer transactions through shell entities to hide ultimate beneficiaries",
                observed_locations=[],  # Would populate from financial docs
                entities=shell_ids,
                effectiveness_score=80.0,
                confidence=ConfidenceLevel.HIGH
            )
            tactics.append(tactic)
        
        # Access brokering (high-centrality nodes connecting disparate clusters)
        network_data = self.extract_network_clusters()
        central_nodes = network_data["central_nodes"]
        
        if len(central_nodes) >= 5:
            for node_id in central_nodes[:5]:
                entity = self.entities[node_id]
                degree = network_data["degree_centrality"][node_id]
                
                tactic = TacticMechanism(
                    tactic_id=f"TACTIC_ACCESS_{node_id}",
                    tactic_type=TacticType.ACCESS_BROKERING,
                    name=f"Network Access Brokering - {entity.name}",
                    description=f"High-centrality node ({degree} connections) brokering access",
                    how_it_works="Leverage central position to facilitate introductions and access",
                    observed_locations=[],
                    entities=[node_id],
                    effectiveness_score=min(100.0, degree * 2),
                    confidence=ConfidenceLevel.HIGH if degree > 50 else ConfidenceLevel.MEDIUM
                )
                tactics.append(tactic)
        
        return tactics
    
    # ========================================================================
    # PHASE 7: SYSTEM SYNTHESIS
    # ========================================================================
    
    def synthesize_system_architecture(
        self,
        network_data: Dict,
        systems: List[SystemStructure],
        tactics: List[TacticMechanism],
        financial_flows: List[FinancialFlow]
    ) -> Dict:
        """
        Synthesize overall system architecture.
        
        Args:
            network_data: Network cluster analysis
            systems: Identified systems
            tactics: Tactical mechanisms
            financial_flows: Financial flows
        
        Returns:
            Dict with synthesis summary
        """
        synthesis = {
            "network_architecture": {
                "total_entities": len(self.entities),
                "total_relationships": len(self.relationships),
                "cluster_count": len(network_data["clusters"]),
                "central_node_count": len(network_data["central_nodes"]),
                "peripheral_node_count": len(network_data["peripheral_nodes"])
            },
            "operational_systems": {
                "count": len(systems),
                "types": Counter([s.system_type.value for s in systems]),
                "high_confidence_count": len([s for s in systems if s.confidence == ConfidenceLevel.HIGH])
            },
            "financial_architecture": {
                "flow_count": len(financial_flows),
                "intermediary_count": len([f for f in financial_flows if f.intermediaries]),
                "shell_company_count": len([e for e in self.entities.values() if e.entity_type == EntityType.SHELL_COMPANY])
            },
            "tactical_mechanisms": {
                "count": len(tactics),
                "types": Counter([t.tactic_type.value for t in tactics]),
                "high_confidence_count": len([t for t in tactics if t.confidence == ConfidenceLevel.HIGH])
            },
            "interaction_map": {
                "finance_media_overlap": self._count_cross_domain_relationships(
                    [EntityCategory.FINANCIAL, EntityCategory.BUSINESS],
                    [EntityCategory.MEDIA, EntityCategory.CELEBRITY]
                ),
                "political_financial_overlap": self._count_cross_domain_relationships(
                    [EntityCategory.POLITICIAN],
                    [EntityCategory.FINANCIAL, EntityCategory.BUSINESS]
                ),
                "legal_network_density": self._count_relationships_by_type(RelationshipType.REPRESENTED_BY)
            }
        }
        
        return synthesis
    
    def _count_cross_domain_relationships(
        self,
        categories_a: List[EntityCategory],
        categories_b: List[EntityCategory]
    ) -> int:
        """Count relationships between two category groups."""
        entities_a = {e.id for e in self.entities.values() if e.category in categories_a}
        entities_b = {e.id for e in self.entities.values() if e.category in categories_b}
        
        count = 0
        for rel in self.relationships:
            if (rel.source_id in entities_a and rel.target_id in entities_b) or \
               (rel.source_id in entities_b and rel.target_id in entities_a):
                count += 1
        
        return count
    
    def _count_relationships_by_type(self, rel_type: RelationshipType) -> int:
        """Count relationships of a specific type."""
        return len([r for r in self.relationships if r.rel_type == rel_type])
    
    # ========================================================================
    # FULL PIPELINE
    # ========================================================================
    
    def run_full_analysis(self, data_path: Optional[Path] = None) -> AnalysisResult:
        """
        Run complete 7-phase ONIS analysis.
        
        Args:
            data_path: Optional path to dataset
        
        Returns:
            AnalysisResult with all phases completed
        """
        if data_path:
            self.load_dataset(data_path)
        
        # Phase 1: Entity & Network Extraction
        network_data = self.extract_network_clusters()
        
        # Phase 2: Systems & Structures
        systems = self.identify_systems()
        
        # Phase 3: Language Patterns (placeholder for now)
        language_patterns = self.extract_language_patterns()
        
        # Phase 4: Behavioral Patterns
        behaviors = self.identify_behavioral_patterns()
        
        # Phase 5: Financial Flow Analysis
        financial_flows = self.analyze_financial_flows()
        
        # Phase 6: Tactics & Mechanisms
        tactics = self.identify_tactics()
        
        # Phase 7: System Synthesis
        synthesis = self.synthesize_system_architecture(
            network_data, systems, tactics, financial_flows
        )
        
        # Build confidence gaps list
        confidence_gaps = []
        if not language_patterns:
            confidence_gaps.append("Language patterns require full-text corpus analysis")
        if len(financial_flows) < len([r for r in self.relationships if r.rel_type in [RelationshipType.PAID_BY, RelationshipType.FUNDS]]):
            confidence_gaps.append("Some financial flows lack amount data")
        
        result = AnalysisResult(
            entities=list(self.entities.values()),
            relationships=self.relationships,
            communications=self.communications,
            entity_network=network_data,
            systems=systems,
            language_patterns=language_patterns,
            behaviors=behaviors,
            financial_flows=financial_flows,
            tactics=tactics,
            synthesis=synthesis,
            confidence_gaps=confidence_gaps
        )
        
        return result
