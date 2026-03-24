"""
More Advanced Thinking Type Modules

This file contains additional thinking paradigms:
- Binary Thinking: True/false, black/white reasoning
- Recursive Thinking: Self-referential, nested reasoning
- Dialectical Thinking: Thesis-antithesis-synthesis
- Analogical Thinking: Reasoning through analogies and mappings
- Abductive Thinking: Inference to the best explanation
- Temporal Thinking: Time-based, sequential reasoning
"""

import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from ..core.base import ThinkingModule, ThinkingOutput, Contradiction, BeliefState
import time
from collections import defaultdict


class BinaryThinkingModule(ThinkingModule):
    """
    Binary Thinking - True/False, Black/White reasoning.
    
    Key Features:
    - Strict true/false categorization
    - Clear boundaries and definitions
    - No middle ground (eliminates ambiguity)
    - Fast decision making
    - Logical operations (AND, OR, NOT, XOR)
    """
    
    def __init__(self, name: str = "BinaryThinking", config: Optional[Dict[str, Any]] = None):
        self.binary_state: Dict[str, bool] = {}
        self.logical_operations: List[Dict[str, Any]] = []
        super().__init__(name, config)
    
    def _initialize_parameters(self) -> Dict[str, float]:
        return {
            "threshold": 0.5,  # Confidence threshold for true/false
            "strictness": 0.8,  # How strict the binary classification is
            "consistency_check": 0.9,  # Check for logical consistency
        }
    
    def ingest(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        """Ingest claims and categorize as true or false."""
        if isinstance(input_data, dict) and "claims" in input_data:
            for claim_data in input_data["claims"]:
                claim = claim_data.get("claim", "")
                confidence = claim_data.get("confidence", 0.5)
                
                # Strict binary categorization
                is_true = confidence >= self.parameters["threshold"]
                self.binary_state[claim] = is_true
                
                self.update_belief(claim, 1.0 if is_true else 0.0)
        elif isinstance(input_data, list):
            for claim in input_data:
                # Default to uncertain, categorize as false
                self.binary_state[claim] = False
                self.update_belief(claim, 0.5)
        elif isinstance(input_data, str):
            self.binary_state[input_data] = False
            self.update_belief(input_data, 0.5)
    
    def _apply_logical_and(self, claim_a: str, claim_b: str) -> bool:
        """Apply logical AND operation."""
        return self.binary_state.get(claim_a, False) and self.binary_state.get(claim_b, False)
    
    def _apply_logical_or(self, claim_a: str, claim_b: str) -> bool:
        """Apply logical OR operation."""
        return self.binary_state.get(claim_a, False) or self.binary_state.get(claim_b, False)
    
    def _apply_logical_not(self, claim: str) -> bool:
        """Apply logical NOT operation."""
        return not self.binary_state.get(claim, False)
    
    def _apply_logical_xor(self, claim_a: str, claim_b: str) -> bool:
        """Apply logical XOR operation."""
        a = self.binary_state.get(claim_a, False)
        b = self.binary_state.get(claim_b, False)
        return (a and not b) or (not a and b)
    
    def reason(self) -> ThinkingOutput:
        """Perform binary reasoning with logical operations."""
        start_time = time.time()
        
        belief_updates = {}
        insights = ["⚫⚪ Initiating binary thinking - strict true/false categorization..."]
        contradictions = []
        
        # Convert all beliefs to strict binary
        for claim, belief in self.beliefs.items():
            is_true = self.binary_state.get(claim, False)
            belief_updates[claim] = 1.0 if is_true else 0.0
            
            insights.append(
                f"{'✓' if is_true else '✗'} Binary classification: '{claim[:50]}...' = {is_true}"
            )
        
        # Apply logical operations between pairs
        claims_list = list(self.binary_state.keys())
        if len(claims_list) >= 2:
            insights.append("\n🔗 Logical Operations:")
            
            # AND operation
            and_result = self._apply_logical_and(claims_list[0], claims_list[1])
            self.logical_operations.append({
                "operation": "AND",
                "operands": [claims_list[0], claims_list[1]],
                "result": and_result
            })
            insights.append(f"   AND({claims_list[0][:30]}, {claims_list[1][:30]}) = {and_result}")
            
            # OR operation
            or_result = self._apply_logical_or(claims_list[0], claims_list[1])
            self.logical_operations.append({
                "operation": "OR",
                "operands": [claims_list[0], claims_list[1]],
                "result": or_result
            })
            insights.append(f"   OR({claims_list[0][:30]}, {claims_list[1][:30]}) = {or_result}")
            
            # XOR operation
            xor_result = self._apply_logical_xor(claims_list[0], claims_list[1])
            insights.append(f"   XOR({claims_list[0][:30]}, {claims_list[1][:30]}) = {xor_result}")
        
        # Check for contradictions (A and NOT A)
        for claim in claims_list:
            not_claim = f"NOT {claim}"
            if not_claim in self.binary_state:
                if self.binary_state[claim] == self.binary_state[not_claim]:
                    contradictions.append(Contradiction(
                        belief_a=claim,
                        belief_b=not_claim,
                        severity=1.0,
                        explanation="Logical contradiction: A and NOT A cannot both be true"
                    ))
        
        processing_time = time.time() - start_time
        
        insights.append(f"\nBinary reasoning complete. {len(self.binary_state)} claims categorized.")
        
        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=belief_updates,
            contradictions=contradictions,
            insights=insights,
            metadata={
                "binary_states": self.binary_state,
                "logical_operations": self.logical_operations
            },
            processing_time=processing_time
        )
        
        self.history.append(result)
        return result


class RecursiveThinkingModule(ThinkingModule):
    """
    Recursive Thinking - Self-referential, nested reasoning.
    
    Key Features:
    - Self-reference and self-examination
    - Nested belief structures
    - Meta-cognition (thinking about thinking)
    - Iterative refinement
    - Fractal-like reasoning patterns
    """
    
    def __init__(self, name: str = "RecursiveThinking", config: Optional[Dict[str, Any]] = None):
        self.recursion_depth = 0
        self.max_depth = 5
        self.nested_beliefs: Dict[str, List[BeliefState]] = defaultdict(list)
        super().__init__(name, config)
    
    def _initialize_parameters(self) -> Dict[str, float]:
        return {
            "recursion_factor": 0.8,  # Confidence decay per recursion level
            "self_reference_weight": 0.6,  # Weight for self-referential beliefs
            "meta_awareness": 0.7,  # Meta-cognitive awareness level
            "convergence_threshold": 0.01,  # Stop when change is small
        }
    
    def ingest(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        """Ingest claims and prepare for recursive analysis."""
        if isinstance(input_data, str):
            self.beliefs["original_claim"] = BeliefState(
                claim=input_data,
                confidence=1.0
            )
        elif isinstance(input_data, list):
            for i, claim in enumerate(input_data):
                self.beliefs[f"claim_{i}"] = BeliefState(
                    claim=claim,
                    confidence=1.0
                )
        elif isinstance(input_data, dict):
            for key, value in input_data.items():
                confidence = value if isinstance(value, (int, float)) else 1.0
                self.beliefs[key] = BeliefState(claim=key, confidence=confidence)
    
    def _recursive_examine(self, claim: str, depth: int = 0) -> float:
        """
        Recursively examine a claim by examining the examination itself.
        
        This creates nested layers of analysis where each level examines
        the validity of the previous level's examination.
        """
        if depth >= self.max_depth:
            return self.beliefs[claim].confidence
        
        # Base confidence
        current_confidence = self.beliefs[claim].confidence
        
        # Recursive examination: "How confident am I in this confidence level?"
        decay = self.parameters["recursion_factor"] ** depth
        
        # Self-referential adjustment
        meta_claim = f"Level {depth}: Examining '{claim[:30]}...'"
        meta_confidence = current_confidence * decay
        
        self.nested_beliefs[claim].append(BeliefState(
            claim=meta_claim,
            confidence=meta_confidence,
            metadata={"depth": depth, "parent": claim}
        ))
        
        # Recurse
        if abs(current_confidence - meta_confidence) > self.parameters["convergence_threshold"]:
            deeper_confidence = self._recursive_examine(claim, depth + 1)
            return (current_confidence + deeper_confidence) / 2
        
        return meta_confidence
    
    def reason(self) -> ThinkingOutput:
        """Perform recursive reasoning with self-reference."""
        start_time = time.time()
        
        belief_updates = {}
        insights = ["🔄 Initiating recursive thinking - nested self-referential analysis..."]
        
        # Recursive examination of each belief
        for claim, belief in self.beliefs.items():
            insights.append(f"\n🔍 Recursively examining: '{claim[:40]}...'")
            
            # Perform recursive examination
            final_confidence = self._recursive_examine(claim)
            belief_updates[claim] = final_confidence
            
            # Show recursion path
            recursion_depth = len(self.nested_beliefs[claim])
            insights.append(f"   Recursion depth reached: {recursion_depth}")
            insights.append(f"   Initial confidence: {belief.confidence:.3f}")
            insights.append(f"   Final confidence after recursion: {final_confidence:.3f}")
            
            # Show nested levels
            for i, nested in enumerate(self.nested_beliefs[claim][:3]):  # Show first 3 levels
                insights.append(f"   Level {i}: {nested.confidence:.3f}")
        
        # Meta-cognitive insight: thinking about the thinking process itself
        insights.append(f"\n🧠 Meta-cognitive reflection:")
        insights.append(f"   Total recursion operations: {sum(len(v) for v in self.nested_beliefs.values())}")
        insights.append(f"   Average recursion depth: {np.mean([len(v) for v in self.nested_beliefs.values()]):.2f}")
        insights.append(f"   Convergence achieved: {all(len(v) < self.max_depth for v in self.nested_beliefs.values())}")
        
        processing_time = time.time() - start_time
        
        insights.append(f"\nRecursive thinking complete. Examined {len(self.beliefs)} claims recursively.")
        
        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=belief_updates,
            contradictions=[],
            insights=insights,
            metadata={
                "max_recursion_depth": max(len(v) for v in self.nested_beliefs.values()) if self.nested_beliefs else 0,
                "total_nested_beliefs": sum(len(v) for v in self.nested_beliefs.values())
            },
            processing_time=processing_time
        )
        
        self.history.append(result)
        return result


class DialecticalThinkingModule(ThinkingModule):
    """
    Dialectical Thinking - Thesis-Antithesis-Synthesis reasoning.
    
    Key Features:
    - Thesis: Initial proposition
    - Antithesis: Opposition/contradiction
    - Synthesis: Resolution/integration
    - Hegelian dialectic process
    - Conflict resolution through integration
    """
    
    def __init__(self, name: str = "DialecticalThinking", config: Optional[Dict[str, Any]] = None):
        self.theses: Dict[str, BeliefState] = {}
        self.antitheses: Dict[str, BeliefState] = {}
        self.syntheses: Dict[str, BeliefState] = {}
        super().__init__(name, config)
    
    def _initialize_parameters(self) -> Dict[str, float]:
        return {
            "thesis_weight": 0.4,  # Weight for original thesis
            "antithesis_weight": 0.4,  # Weight for opposition
            "synthesis_emergence": 0.2,  # Weight for emergent synthesis
            "integration_strength": 0.7,  # How strongly to integrate opposites
        }
    
    def ingest(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        """Ingest theses and generate antitheses."""
        if isinstance(input_data, dict) and "theses" in input_data:
            for thesis_data in input_data["theses"]:
                thesis = thesis_data.get("thesis", "")
                self.theses[thesis] = BeliefState(
                    claim=thesis,
                    confidence=thesis_data.get("confidence", 0.7)
                )
        elif isinstance(input_data, list):
            for thesis in input_data:
                self.theses[thesis] = BeliefState(claim=thesis, confidence=0.7)
        elif isinstance(input_data, str):
            self.theses[input_data] = BeliefState(claim=input_data, confidence=0.7)
    
    def _generate_antithesis(self, thesis: str) -> str:
        """Generate antithesis (opposite) of a thesis."""
        # Simple negation patterns
        negation_phrases = [
            f"On the contrary, {thesis.lower()} is not the case",
            f"However, the opposite of {thesis[:30]}... may be true",
            f"An alternative view suggests {thesis[:30]}... is incomplete",
            f"Challenging {thesis[:30]}... reveals contradictions"
        ]
        
        return np.random.choice(negation_phrases)
    
    def _synthesize(self, thesis: str, antithesis: str) -> str:
        """Create synthesis from thesis and antithesis."""
        synthesis_templates = [
            f"Integrating both perspectives: {thesis[:30]}... and its opposite creates a higher understanding",
            f"The truth lies between {thesis[:30]}... and its contradiction",
            f"A synthesis emerges: Both {thesis[:30]}... and its opposite contain partial truths",
            f"Resolving the dialectic: {thesis[:30]}... evolves through its negation"
        ]
        
        return np.random.choice(synthesis_templates)
    
    def reason(self) -> ThinkingOutput:
        """Perform dialectical reasoning: thesis → antithesis → synthesis."""
        start_time = time.time()
        
        belief_updates = {}
        insights = ["⚖️ Initiating dialectical thinking - thesis-antithesis-synthesis process..."]
        contradictions = []
        
        # Process each thesis
        for thesis_claim, thesis_belief in self.theses.items():
            insights.append(f"\n📜 Thesis: '{thesis_claim[:50]}...'")
            insights.append(f"   Confidence: {thesis_belief.confidence:.3f}")
            
            # Generate antithesis
            antithesis_claim = self._generate_antithesis(thesis_claim)
            antithesis_confidence = 1.0 - thesis_belief.confidence  # Opposite confidence
            
            self.antitheses[antithesis_claim] = BeliefState(
                claim=antithesis_claim,
                confidence=antithesis_confidence
            )
            
            insights.append(f"\n🔄 Antithesis: '{antithesis_claim[:50]}...'")
            insights.append(f"   Confidence: {antithesis_confidence:.3f}")
            
            # Create synthesis
            synthesis_claim = self._synthesize(thesis_claim, antithesis_claim)
            
            # Synthesis confidence is a weighted integration
            synthesis_confidence = (
                thesis_belief.confidence * self.parameters["thesis_weight"] +
                antithesis_confidence * self.parameters["antithesis_weight"] +
                self.parameters["synthesis_emergence"]
            )
            synthesis_confidence = np.clip(synthesis_confidence, 0.0, 1.0)
            
            self.syntheses[synthesis_claim] = BeliefState(
                claim=synthesis_claim,
                confidence=synthesis_confidence,
                metadata={
                    "thesis": thesis_claim,
                    "antithesis": antithesis_claim
                }
            )
            
            insights.append(f"\n✨ Synthesis: '{synthesis_claim[:50]}...'")
            insights.append(f"   Integrated confidence: {synthesis_confidence:.3f}")
            
            # Update beliefs
            belief_updates[thesis_claim] = thesis_belief.confidence
            belief_updates[antithesis_claim] = antithesis_confidence
            belief_updates[synthesis_claim] = synthesis_confidence
            
            # Add contradiction between thesis and antithesis
            contradictions.append(Contradiction(
                belief_a=thesis_claim,
                belief_b=antithesis_claim,
                severity=abs(thesis_belief.confidence - antithesis_confidence),
                explanation="Dialectical opposition resolved through synthesis"
            ))
        
        processing_time = time.time() - start_time
        
        insights.append(f"\n⚖️ Dialectical process complete:")
        insights.append(f"   Theses examined: {len(self.theses)}")
        insights.append(f"   Antitheses generated: {len(self.antitheses)}")
        insights.append(f"   Syntheses created: {len(self.syntheses)}")
        
        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=belief_updates,
            contradictions=contradictions,
            insights=insights,
            metadata={
                "theses_count": len(self.theses),
                "syntheses_count": len(self.syntheses)
            },
            processing_time=processing_time
        )
        
        self.history.append(result)
        return result


class AbductiveThinkingModule(ThinkingModule):
    """
    Abductive Thinking - Inference to the best explanation.
    
    Key Features:
    - Generate multiple possible explanations
    - Evaluate explanations by simplicity and fit
    - Select most probable explanation
    - Occam's Razor application
    - Hypothesis generation and testing
    """
    
    def __init__(self, name: str = "AbductiveThinking", config: Optional[Dict[str, Any]] = None):
        self.observations: List[str] = []
        self.hypotheses: Dict[str, Dict[str, Any]] = {}
        super().__init__(name, config)
    
    def _initialize_parameters(self) -> Dict[str, float]:
        return {
            "simplicity_weight": 0.6,  # Prefer simpler explanations
            "fit_weight": 0.4,  # How well it explains observations
            "novelty_bonus": 0.1,  # Bonus for novel explanations
            "occam_factor": 0.7,  # Occam's Razor strength
        }
    
    def ingest(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        """Ingest observations to explain."""
        if isinstance(input_data, dict) and "observations" in input_data:
            self.observations = input_data["observations"]
        elif isinstance(input_data, list):
            self.observations = input_data
        elif isinstance(input_data, str):
            self.observations = [input_data]
    
    def _generate_hypotheses(self, observation: str) -> List[Dict[str, Any]]:
        """Generate possible explanations for an observation."""
        hypotheses = [
            {
                "explanation": f"Direct causation: {observation[:30]}... is caused by a simple mechanism",
                "complexity": 1,
                "fit": 0.8
            },
            {
                "explanation": f"Multiple factors: {observation[:30]}... results from several causes",
                "complexity": 3,
                "fit": 0.9
            },
            {
                "explanation": f"Systemic effect: {observation[:30]}... emerges from system properties",
                "complexity": 2,
                "fit": 0.7
            },
            {
                "explanation": f"Statistical variation: {observation[:30]}... is random noise",
                "complexity": 1,
                "fit": 0.5
            },
            {
                "explanation": f"Hidden variable: {observation[:30]}... is explained by unseen factors",
                "complexity": 2,
                "fit": 0.6
            }
        ]
        
        return hypotheses
    
    def _evaluate_hypothesis(self, hypothesis: Dict[str, Any]) -> float:
        """
        Evaluate hypothesis using Occam's Razor.
        
        Score = (fit / complexity) * weights
        """
        complexity = hypothesis["complexity"]
        fit = hypothesis["fit"]
        
        # Occam's Razor: prefer simpler explanations
        simplicity_score = 1.0 / complexity
        
        # Combined score
        score = (
            simplicity_score * self.parameters["simplicity_weight"] +
            fit * self.parameters["fit_weight"]
        )
        
        return np.clip(score, 0.0, 1.0)
    
    def reason(self) -> ThinkingOutput:
        """Perform abductive reasoning to find best explanations."""
        start_time = time.time()
        
        belief_updates = {}
        insights = ["🔍 Initiating abductive thinking - inferring best explanations..."]
        
        # For each observation, generate and evaluate hypotheses
        for observation in self.observations:
            insights.append(f"\n📊 Observation: '{observation[:50]}...'")
            insights.append(f"   Generating explanatory hypotheses...")
            
            # Generate hypotheses
            hypotheses = self._generate_hypotheses(observation)
            
            # Evaluate each hypothesis
            scored_hypotheses = []
            for hyp in hypotheses:
                score = self._evaluate_hypothesis(hyp)
                scored_hypotheses.append((hyp, score))
                
                self.hypotheses[hyp["explanation"]] = {
                    "score": score,
                    "complexity": hyp["complexity"],
                    "fit": hyp["fit"],
                    "observation": observation
                }
            
            # Sort by score (best explanations first)
            scored_hypotheses.sort(key=lambda x: x[1], reverse=True)
            
            # Show top 3 explanations
            insights.append(f"\n   🏆 Best explanations (Occam's Razor applied):")
            for i, (hyp, score) in enumerate(scored_hypotheses[:3], 1):
                insights.append(
                    f"   {i}. {hyp['explanation'][:60]}..."
                )
                insights.append(
                    f"      Score: {score:.3f} | Complexity: {hyp['complexity']} | Fit: {hyp['fit']:.2f}"
                )
                
                # Add to belief updates
                belief_updates[hyp["explanation"]] = score
        
        processing_time = time.time() - start_time
        
        insights.append(f"\n🔍 Abductive reasoning complete:")
        insights.append(f"   Observations analyzed: {len(self.observations)}")
        insights.append(f"   Hypotheses generated: {len(self.hypotheses)}")
        insights.append(f"   Best explanations selected using Occam's Razor")
        
        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=belief_updates,
            contradictions=[],
            insights=insights,
            metadata={
                "observations_count": len(self.observations),
                "hypotheses_count": len(self.hypotheses)
            },
            processing_time=processing_time
        )
        
        self.history.append(result)
        return result


class AnalogicalThinkingModule(ThinkingModule):
    """
    Analogical Thinking - Reasoning through analogies and mappings.
    
    Key Features:
    - Map structure between domains
    - Transfer knowledge via analogies
    - Find similar patterns
    - Cross-domain reasoning
    - Metaphorical understanding
    """
    
    def __init__(self, name: str = "AnalogicalThinking", config: Optional[Dict[str, Any]] = None):
        self.source_domain: Dict[str, Any] = {}
        self.target_domain: Dict[str, Any] = {}
        self.mappings: List[Dict[str, Any]] = []
        super().__init__(name, config)
    
    def _initialize_parameters(self) -> Dict[str, float]:
        return {
            "similarity_threshold": 0.6,  # Min similarity for analogy
            "structural_weight": 0.7,  # Weight for structural similarity
            "surface_weight": 0.3,  # Weight for surface similarity
            "transfer_confidence": 0.6,  # Confidence in knowledge transfer
        }
    
    def ingest(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        """Ingest source and target domains for analogy."""
        if isinstance(input_data, dict):
            if "source" in input_data:
                self.source_domain = input_data["source"]
            if "target" in input_data:
                self.target_domain = input_data["target"]
        elif isinstance(input_data, str):
            self.target_domain = {"problem": input_data}
    
    def _find_analogies(self, target_problem: str) -> List[Dict[str, Any]]:
        """Find analogies from different domains."""
        analogies = [
            {
                "source": "Water flowing through pipes",
                "target": target_problem,
                "mapping": "flow → process, pipes → channels, pressure → force",
                "similarity": 0.7
            },
            {
                "source": "Ecosystem balance",
                "target": target_problem,
                "mapping": "species → components, predation → interaction, balance → stability",
                "similarity": 0.75
            },
            {
                "source": "Computer network",
                "target": target_problem,
                "mapping": "nodes → elements, connections → relationships, bandwidth → capacity",
                "similarity": 0.8
            },
            {
                "source": "Economic market",
                "target": target_problem,
                "mapping": "supply/demand → balance, price → value, competition → optimization",
                "similarity": 0.65
            }
        ]
        
        return analogies
    
    def _evaluate_analogy(self, analogy: Dict[str, Any]) -> float:
        """Evaluate quality of an analogy."""
        similarity = analogy["similarity"]
        
        # Structural alignment score
        structural_score = similarity * self.parameters["structural_weight"]
        
        # Surface similarity (less important)
        surface_score = 0.5 * self.parameters["surface_weight"]
        
        return structural_score + surface_score
    
    def reason(self) -> ThinkingOutput:
        """Perform analogical reasoning."""
        start_time = time.time()
        
        belief_updates = {}
        insights = ["🔄 Initiating analogical thinking - finding cross-domain patterns..."]
        
        # Process target problem
        target_problem = self.target_domain.get("problem", "Unknown problem")
        insights.append(f"\n🎯 Target problem: '{target_problem[:50]}...'")
        
        # Find analogies
        insights.append(f"\n🔍 Searching for analogous situations...")
        analogies = self._find_analogies(target_problem)
        
        # Evaluate and apply analogies
        for analogy in analogies:
            score = self._evaluate_analogy(analogy)
            
            if score >= self.parameters["similarity_threshold"]:
                insights.append(f"\n✨ Analogy found:")
                insights.append(f"   Source: {analogy['source']}")
                insights.append(f"   Mapping: {analogy['mapping']}")
                insights.append(f"   Similarity: {analogy['similarity']:.2f}")
                insights.append(f"   Quality score: {score:.3f}")
                
                # Create transferred belief
                transferred_belief = f"By analogy with {analogy['source']}: {target_problem}"
                belief_updates[transferred_belief] = score * self.parameters["transfer_confidence"]
                
                self.mappings.append({
                    "source": analogy["source"],
                    "target": target_problem,
                    "mapping": analogy["mapping"],
                    "score": score
                })
        
        processing_time = time.time() - start_time
        
        insights.append(f"\n🔄 Analogical reasoning complete:")
        insights.append(f"   Analogies found: {len(self.mappings)}")
        insights.append(f"   Knowledge transferred across {len(self.mappings)} domains")
        
        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=belief_updates,
            contradictions=[],
            insights=insights,
            metadata={
                "analogies_found": len(self.mappings),
                "mappings": self.mappings
            },
            processing_time=processing_time
        )
        
        self.history.append(result)
        return result
