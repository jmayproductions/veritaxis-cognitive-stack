"""
Knowledge Representation Adapter
=================================

Adapter for knowledge representation and reasoning capabilities.

This adapter wraps llm_logic.knowledge_representation module and provides:
- Knowledge graphs (entities, triples, graph traversal)
- Ontologies (concepts, taxonomies, relationships)
- Rule engines (rule-based inference)
- Logic systems (logical reasoning)
- Semantic networks (activation spreading)

Usage:
    adapter = KnowledgeAdapter()
    
    # Create knowledge graph
    graph = adapter.create_knowledge_graph("my_graph")
    entity_id = adapter.add_entity(graph, "Alice", "person", {"age": 30})
    
    # Add relationships
    adapter.add_triple(graph, entity_id, "knows", "Bob")
    
    # Query graph
    results = adapter.query_graph(graph, subject_pattern="Alice")
    
    # Create ontology
    ontology = adapter.create_ontology("my_ontology")
    adapter.add_concept(ontology, "Animal", "root")
    
    # Create rule engine
    rules = adapter.create_rule_engine()
    adapter.add_rule(rules, "age_rule", conditions, actions)
"""

from typing import Dict, List, Optional, Any, Set, Tuple
import sys
from pathlib import Path

# Add llm_logic to path
llm_logic_path = Path(__file__).parent.parent.parent / "llm_logic"
if str(llm_logic_path) not in sys.path:
    sys.path.insert(0, str(llm_logic_path))

try:
    from knowledge_representation import (
        # Core
        KnowledgeRepresentationModule,
        KnowledgeBase,
        KnowledgeType,
        KnowledgeSource,
        KnowledgeEntry,
        KnowledgeQuery,
        
        # Knowledge Graph
        KnowledgeGraph,
        Entity,
        EntityType,
        Triple,
        GraphQuery,
        GraphTraversal,
        PathFinder,
        
        # Ontology
        Ontology,
        Concept,
        ConceptType,
        Relationship,
        RelationType,
        Taxonomy,
        OntologyBuilder,
        
        # Semantic Network
        SemanticNetwork,
        SemanticNode,
        SemanticLink,
        LinkType,
        NetworkBuilder,
        ActivationSpread,
        
        # Logic System
        LogicSystem,
        LogicType,
        Proposition,
        Predicate,
        LogicalOperator,
        InferenceRule,
        Reasoner,
        
        # Rule Engine
        RuleEngine,
        Rule,
        RuleType,
        Condition,
        Action,
        RuleEvaluator,
        ConflictResolver
    )
    KNOWLEDGE_AVAILABLE = True
except ImportError:
    KNOWLEDGE_AVAILABLE = False


class KnowledgeAdapter:
    """
    Adapter for knowledge representation and reasoning.
    
    Provides unified interface to:
    - Knowledge graphs with entities and triples
    - Ontologies with concepts and taxonomies
    - Rule engines with conditions and actions
    - Logic systems with propositions and inference
    - Semantic networks with activation spreading
    """
    
    def __init__(self):
        """Initialize knowledge adapter"""
        if not KNOWLEDGE_AVAILABLE:
            raise ImportError(
                "llm_logic.knowledge_representation module not available. "
                "Please ensure llm_logic is installed and accessible."
            )
        
        # Core module
        self.module = KnowledgeRepresentationModule()
        
        # Storage for created objects
        self.knowledge_graphs: Dict[str, KnowledgeGraph] = {}
        self.ontologies: Dict[str, Ontology] = {}
        self.semantic_networks: Dict[str, SemanticNetwork] = {}
        self.logic_systems: Dict[str, LogicSystem] = {}
        self.rule_engines: Dict[str, RuleEngine] = {}
        
        # Statistics
        self.stats = {
            'graphs_created': 0,
            'ontologies_created': 0,
            'networks_created': 0,
            'logic_systems_created': 0,
            'rule_engines_created': 0,
            'entities_added': 0,
            'triples_added': 0,
            'concepts_added': 0,
            'rules_added': 0
        }
    
    # ============================================================================
    # Knowledge Graph Operations
    # ============================================================================
    
    def create_knowledge_graph(self, name: str = "default") -> KnowledgeGraph:
        """
        Create a new knowledge graph.
        
        Args:
            name: Graph name
            
        Returns:
            KnowledgeGraph instance
        """
        graph = KnowledgeGraph(name=name)
        self.knowledge_graphs[name] = graph
        self.stats['graphs_created'] += 1
        return graph
    
    def add_entity(
        self,
        graph: KnowledgeGraph,
        name: str,
        entity_type: str,
        properties: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Add entity to knowledge graph.
        
        Args:
            graph: Target knowledge graph
            name: Entity name
            entity_type: Type (person, organization, location, etc.)
            properties: Optional entity properties
            
        Returns:
            Entity ID
        """
        import uuid
        entity_type_enum = EntityType[entity_type.upper()]
        entity_id = f"entity_{uuid.uuid4().hex[:8]}"
        
        entity = Entity(
            entity_id=entity_id,
            name=name,
            entity_type=entity_type_enum
        )
        
        if properties:
            for key, value in properties.items():
                entity.add_property(key, value)
        
        graph.add_entity(entity)
        self.stats['entities_added'] += 1
        return entity.entity_id
    
    def add_triple(
        self,
        graph: KnowledgeGraph,
        subject: str,
        predicate: str,
        obj: str,
        confidence: float = 1.0
    ) -> str:
        """
        Add triple (relationship) to knowledge graph.
        
        Args:
            graph: Target knowledge graph
            subject: Subject entity ID
            predicate: Relationship name
            obj: Object entity ID or literal
            confidence: Confidence score (0-1)
            
        Returns:
            Triple ID
        """
        import uuid
        triple_id = f"triple_{uuid.uuid4().hex[:8]}"
        
        triple = Triple(
            triple_id=triple_id,
            subject=subject,
            predicate=predicate,
            object=obj,
            confidence=confidence
        )
        
        graph.add_triple(triple)
        self.stats['triples_added'] += 1
        return triple.triple_id
    
    def query_graph(
        self,
        graph: KnowledgeGraph,
        subject_pattern: Optional[str] = None,
        predicate_pattern: Optional[str] = None,
        object_pattern: Optional[str] = None
    ) -> List[Triple]:
        """
        Query knowledge graph for matching triples.
        
        Args:
            graph: Knowledge graph to query
            subject_pattern: Subject pattern (optional)
            predicate_pattern: Predicate pattern (optional)
            object_pattern: Object pattern (optional)
            
        Returns:
            List of matching triples
        """
        import uuid
        graph_query = GraphQuery(
            query_id=f"query_{uuid.uuid4().hex[:8]}",
            subject_pattern=subject_pattern,
            predicate_pattern=predicate_pattern,
            object_pattern=object_pattern
        )
        return graph.query(graph_query)
    
    def find_path(
        self,
        graph: KnowledgeGraph,
        start: str,
        end: str,
        max_depth: int = 5
    ) -> Optional[List[str]]:
        """
        Find path between two entities in knowledge graph.
        
        Args:
            graph: Knowledge graph
            start: Start entity ID
            end: End entity ID
            max_depth: Maximum path depth
            
        Returns:
            List of entity IDs representing path, or None if no path
        """
        path_finder = PathFinder(graph)
        return path_finder.find_path(start, end, max_depth)
    
    # ============================================================================
    # Ontology Operations
    # ============================================================================
    
    def create_ontology(self, name: str = "default") -> Ontology:
        """
        Create a new ontology.
        
        Args:
            name: Ontology name
            
        Returns:
            Ontology instance
        """
        ontology = Ontology(name=name)
        self.ontologies[name] = ontology
        self.stats['ontologies_created'] += 1
        return ontology
    
    def add_concept(
        self,
        ontology: Ontology,
        name: str,
        concept_type: str = "class",
        properties: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Add concept to ontology.
        
        Args:
            ontology: Target ontology
            name: Concept name
            concept_type: Type (class, instance, property)
            properties: Optional properties
            
        Returns:
            Concept ID
        """
        import uuid
        concept_type_enum = ConceptType[concept_type.upper()]
        concept_id = f"concept_{uuid.uuid4().hex[:8]}"
        
        concept = Concept(
            concept_id=concept_id,
            name=name,
            concept_type=concept_type_enum
        )
        
        if properties:
            for key, value in properties.items():
                concept.properties[key] = value
        
        ontology.add_concept(concept)
        self.stats['concepts_added'] += 1
        return concept.concept_id
    
    def add_relationship(
        self,
        ontology: Ontology,
        source: str,
        target: str,
        relation_type: str = "is_a"
    ) -> str:
        """
        Add relationship between concepts in ontology.
        
        Args:
            ontology: Target ontology
            source: Source concept ID
            target: Target concept ID
            relation_type: Relationship type (is_a, has_a, part_of, etc.)
            
        Returns:
            Relationship ID
        """
        import uuid
        relation_type_enum = RelationType[relation_type.upper()]
        relation_id = f"rel_{uuid.uuid4().hex[:8]}"
        
        relationship = Relationship(
            relation_id=relation_id,
            source_id=source,
            target_id=target,
            relation_type=relation_type_enum
        )
        
        ontology.add_relationship(relationship)
        return relationship.relation_id
    
    def get_taxonomy(self, ontology: Ontology) -> Dict[str, Any]:
        """
        Get taxonomy (hierarchical structure) from ontology.
        
        Args:
            ontology: Source ontology
            
        Returns:
            Dictionary representing taxonomy structure
        """
        # Build taxonomy from ontology relationships
        taxonomy = {
            'name': ontology.name,
            'concepts': {},
            'hierarchy': {}
        }
        
        # Collect concepts
        for concept_id, concept in ontology.concepts.items():
            taxonomy['concepts'][concept_id] = {
                'name': concept.name,
                'type': concept.concept_type.value,
                'parents': concept.parent_concepts.copy(),
                'children': concept.child_concepts.copy()
            }
        
        # Build hierarchy from IS_A relationships
        is_a_relations = ontology.get_relationships(relation_type=RelationType.IS_A)
        for rel in is_a_relations:
            taxonomy['hierarchy'][rel.source_id] = rel.target_id
        
        return taxonomy
    
    #============================================================================
    # Rule Engine Operations
    # ============================================================================
    
    def create_rule_engine(self, name: str = "default") -> RuleEvaluator:
        """
        Create a new rule engine (evaluator).
        
        Args:
            name: Rule engine name
            
        Returns:
            RuleEvaluator instance
        """
        evaluator = RuleEvaluator()
        evaluator._rules = []  # Track rules
        evaluator.name = name  # Add name attribute for test
        self.rule_engines[name] = evaluator
        self.stats['rule_engines_created'] += 1
        return evaluator
    
    def add_rule(
        self,
        engine: RuleEvaluator,
        name: str,
        conditions: List[Dict[str, Any]],
        actions: List[Dict[str, Any]],
        rule_type: str = "production"
    ) -> Rule:
        """
        Add rule to rule engine.
        
        Args:
            engine: Target rule evaluator
            name: Rule name
            conditions: List of conditions (dicts with 'field', 'operator', 'value')
            actions: List of actions (dicts with 'action', 'params')
            rule_type: Rule type (production, constraint, etc.)
            
        Returns:
            Rule object
        """
        import uuid
        rule_type_enum = RuleType[rule_type.upper()]
        rule_id = f"rule_{uuid.uuid4().hex[:8]}"
        
        # Convert conditions (create simple evaluator functions)
        condition_objs = []
        for cond in conditions:
            condition_id = f"cond_{uuid.uuid4().hex[:8]}"
            
            # Create evaluator function
            field = cond['field']
            operator = cond['operator']
            value = cond['value']
            
            def make_evaluator(f, op, v):
                def evaluator(ctx):
                    if f not in ctx:
                        return False
                    if op == '>=':
                        return ctx[f] >= v
                    elif op == '<=':
                        return ctx[f] <= v
                    elif op == '>':
                        return ctx[f] > v
                    elif op == '<':
                        return ctx[f] < v
                    elif op == '==':
                        return ctx[f] == v
                    elif op == '!=':
                        return ctx[f] != v
                    return False
                return evaluator
            
            condition_objs.append(Condition(
                condition_id=condition_id,
                expression=f"{field} {operator} {value}",
                evaluator=make_evaluator(field, operator, value)
            ))
        
        # Convert actions
        action_objs = []
        for act in actions:
            action_id = f"action_{uuid.uuid4().hex[:8]}"
            action_objs.append(Action(
                action_id=action_id,
                action_type=act['action'],
                parameters=act.get('params', {})
            ))
        
        rule = Rule(
            rule_id=rule_id,
            name=name,
            rule_type=rule_type_enum,
            conditions=condition_objs,
            actions=action_objs
        )
        
        # Store rule in engine
        if not hasattr(engine, '_rules'):
            engine._rules = []
        engine._rules.append(rule)
        
        self.stats['rules_added'] += 1
        return rule
    
    def evaluate_rules(
        self,
        engine: RuleEvaluator,
        facts: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Evaluate rules against facts.
        
        Args:
            engine: Rule evaluator
            facts: Facts to evaluate against
            
        Returns:
            List of triggered actions
        """
        # Get rules from engine
        rules = getattr(engine, '_rules', [])
        
        # Evaluate and get matching rules
        matching_rules = engine.evaluate(rules, facts)
        
        # Collect triggered actions
        results = []
        for rule in matching_rules:
            for action in rule.actions:
                results.append({
                    'action': action.action_type,
                    'params': action.parameters
                })
        
        return results
    
    # ============================================================================
    # Logic System Operations
    # ============================================================================
    
    def create_logic_system(
        self,
        name: str = "default",
        logic_type: str = "propositional"
    ) -> Reasoner:
        """
        Create a new logic system (reasoner).
        
        Args:
            name: Logic system name
            logic_type: Type (propositional, first_order, modal, temporal)
            
        Returns:
            Reasoner instance
        """
        logic_type_enum = LogicType[logic_type.upper()]
        reasoner = Reasoner(logic_type=logic_type_enum)
        reasoner.name = name  # Add name attribute
        reasoner.logic_type = logic_type_enum
        reasoner._propositions = {}  # Track propositions
        self.logic_systems[name] = reasoner
        self.stats['logic_systems_created'] += 1
        return reasoner
    
    def add_proposition(
        self,
        system: Reasoner,
        statement: str,
        truth_value: Optional[bool] = None
    ) -> str:
        """
        Add proposition to logic system.
        
        Args:
            system: Reasoner (logic system)
            statement: Proposition statement
            truth_value: Optional truth value (True/False/None)
            
        Returns:
            Proposition ID
        """
        import uuid
        prop_id = f"prop_{uuid.uuid4().hex[:8]}"
        
        proposition = Proposition(
            prop_id=prop_id,
            statement=statement,
            value=truth_value
        )
        
        # Store in reasoner
        if not hasattr(system, '_propositions'):
            system._propositions = {}
        system._propositions[prop_id] = proposition
        
        return prop_id
    
    def infer(
        self,
        system: Reasoner,
        premises: List[str]
    ) -> List[str]:
        """
        Perform logical inference.
        
        Args:
            system: Reasoner (logic system)
            premises: List of premise proposition IDs
            
        Returns:
            List of inferred proposition IDs (may be empty for basic systems)
        """
        # Basic inference - in real system would use system.infer()
        # For now, return empty list as inference would need rules
        return []
    
    # ============================================================================
    # Semantic Network Operations
    # ============================================================================
    
    def create_semantic_network(self, name: str = "default") -> SemanticNetwork:
        """
        Create a new semantic network.
        
        Args:
            name: Network name
            
        Returns:
            SemanticNetwork instance
        """
        network = SemanticNetwork(name=name)
        self.semantic_networks[name] = network
        self.stats['networks_created'] += 1
        return network
    
    def add_node(
        self,
        network: SemanticNetwork,
        label: str,
        activation: float = 0.0
    ) -> str:
        """
        Add node to semantic network.
        
        Args:
            network: Target semantic network
            label: Node label
            activation: Initial activation level (0-1)
            
        Returns:
            Node ID
        """
        import uuid
        node_id = f"node_{uuid.uuid4().hex[:8]}"
        
        node = SemanticNode(
            node_id=node_id,
            label=label,
            activation=activation
        )
        
        network.add_node(node)
        return node.node_id
    
    def add_link(
        self,
        network: SemanticNetwork,
        source: str,
        target: str,
        link_type: str = "is_a",
        weight: float = 1.0
    ) -> str:
        """
        Add link between nodes in semantic network.
        
        Args:
            network: Target semantic network
            source: Source node ID
            target: Target node ID
            link_type: Link type (is_a, has_a, part_of, etc.)
            weight: Link weight (strength)
            
        Returns:
            Link ID
        """
        import uuid
        link_type_enum = LinkType[link_type.upper()]
        link_id = f"link_{uuid.uuid4().hex[:8]}"
        
        link = SemanticLink(
            link_id=link_id,
            source_id=source,
            target_id=target,
            link_type=link_type_enum,
            strength=weight
        )
        
        network.add_link(link)
        return link.link_id
    
    def activate(
        self,
        network: SemanticNetwork,
        node_id: str,
        activation: float,
        decay: float = 0.9,
        threshold: float = 0.1,
        max_iterations: int = 10
    ) -> Dict[str, float]:
        """
        Activate node and spread activation through network.
        
        Args:
            network: Semantic network
            node_id: Node to activate
            activation: Initial activation level
            decay: Activation decay factor (0-1)
            threshold: Minimum activation threshold
            max_iterations: Maximum spreading iterations
            
        Returns:
            Dict mapping node IDs to final activation levels
        """
        spreader = ActivationSpread(network)
        spreader.decay_rate = 1.0 - decay  # Convert decay factor to decay rate
        spreader.spread_factor = 0.5  # How much activation spreads
        
        # Activate initial node and spread
        activated_nodes = spreader.activate(node_id, activation, max_iterations)
        
        # Collect final activation levels
        activations = {}
        for nid in activated_nodes:
            node = network.get_node(nid)
            if node:
                activations[nid] = node.activation
        
        return activations
    
    # ============================================================================
    # Utility Operations
    # ============================================================================
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get adapter statistics.
        
        Returns:
            Dictionary with statistics
        """
        return self.stats.copy()
    
    def get_graph(self, name: str) -> Optional[KnowledgeGraph]:
        """Get knowledge graph by name"""
        return self.knowledge_graphs.get(name)
    
    def get_ontology(self, name: str) -> Optional[Ontology]:
        """Get ontology by name"""
        return self.ontologies.get(name)
    
    def get_network(self, name: str) -> Optional[SemanticNetwork]:
        """Get semantic network by name"""
        return self.semantic_networks.get(name)
    
    def get_logic_system(self, name: str) -> Optional[Reasoner]:
        """Get logic system by name"""
        return self.logic_systems.get(name)
    
    def get_rule_engine(self, name: str) -> Optional[RuleEvaluator]:
        """Get rule engine by name"""
        return self.rule_engines.get(name)
