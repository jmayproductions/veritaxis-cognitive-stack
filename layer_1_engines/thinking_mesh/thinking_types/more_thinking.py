"""
BinaryThinkingModule, RecursiveThinkingModule, DialecticalThinkingModule,
AbductiveThinkingModule, AnalogicalThinkingModule
Ported from Parmenion/Agents/thinking_module/thinking_types/more_thinking.py
"""

import numpy as np
from typing import Dict, List, Any, Optional
from ..base import ThinkingModule, ThinkingOutput, Contradiction, BeliefState
import time
from collections import defaultdict


class BinaryThinkingModule(ThinkingModule):
    def __init__(self, name: str = "BinaryThinking", config: Optional[Dict[str, Any]] = None):
        self.binary_state: Dict[str, bool] = {}
        self.logical_operations: List[Dict[str, Any]] = []
        super().__init__(name, config)

    def _initialize_parameters(self) -> Dict[str, float]:
        return {
            "threshold": 0.5,
            "strictness": 0.8,
            "consistency_check": 0.9,
        }

    def ingest(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        if isinstance(input_data, dict) and "claims" in input_data:
            for claim_data in input_data["claims"]:
                claim = claim_data.get("claim", "")
                confidence = claim_data.get("confidence", 0.5)
                is_true = confidence >= self.parameters["threshold"]
                self.binary_state[claim] = is_true
                self.update_belief(claim, 1.0 if is_true else 0.0)
        elif isinstance(input_data, list):
            for claim in input_data:
                self.binary_state[claim] = False
                self.update_belief(claim, 0.5)
        elif isinstance(input_data, str):
            self.binary_state[input_data] = False
            self.update_belief(input_data, 0.5)

    def _apply_logical_and(self, claim_a: str, claim_b: str) -> bool:
        return self.binary_state.get(claim_a, False) and self.binary_state.get(claim_b, False)

    def _apply_logical_or(self, claim_a: str, claim_b: str) -> bool:
        return self.binary_state.get(claim_a, False) or self.binary_state.get(claim_b, False)

    def _apply_logical_not(self, claim: str) -> bool:
        return not self.binary_state.get(claim, False)

    def _apply_logical_xor(self, claim_a: str, claim_b: str) -> bool:
        a = self.binary_state.get(claim_a, False)
        b = self.binary_state.get(claim_b, False)
        return (a and not b) or (not a and b)

    def reason(self) -> ThinkingOutput:
        start_time = time.time()
        belief_updates = {}
        insights = ["Initiating binary thinking - strict true/false categorization..."]
        contradictions = []

        for claim, belief in self.beliefs.items():
            is_true = self.binary_state.get(claim, False)
            belief_updates[claim] = 1.0 if is_true else 0.0
            insights.append(f"Binary classification: '{claim[:50]}' = {is_true}")

        claims_list = list(self.binary_state.keys())
        if len(claims_list) >= 2:
            insights.append("Logical Operations:")
            and_result = self._apply_logical_and(claims_list[0], claims_list[1])
            self.logical_operations.append({
                "operation": "AND",
                "operands": [claims_list[0], claims_list[1]],
                "result": and_result
            })
            insights.append(f"AND({claims_list[0][:30]}, {claims_list[1][:30]}) = {and_result}")

            or_result = self._apply_logical_or(claims_list[0], claims_list[1])
            self.logical_operations.append({
                "operation": "OR",
                "operands": [claims_list[0], claims_list[1]],
                "result": or_result
            })
            insights.append(f"OR({claims_list[0][:30]}, {claims_list[1][:30]}) = {or_result}")

            xor_result = self._apply_logical_xor(claims_list[0], claims_list[1])
            insights.append(f"XOR({claims_list[0][:30]}, {claims_list[1][:30]}) = {xor_result}")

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

        insights.append(f"Binary reasoning complete. {len(self.binary_state)} claims categorized.")
        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=belief_updates,
            contradictions=contradictions,
            insights=insights,
            metadata={
                "binary_states": self.binary_state,
                "logical_operations": self.logical_operations
            },
            processing_time=time.time() - start_time,
        )
        self.history.append(result)
        return result


class RecursiveThinkingModule(ThinkingModule):
    def __init__(self, name: str = "RecursiveThinking", config: Optional[Dict[str, Any]] = None):
        self.recursion_depth = 0
        self.max_depth = 5
        self.nested_beliefs: Dict[str, List[BeliefState]] = defaultdict(list)
        super().__init__(name, config)

    def _initialize_parameters(self) -> Dict[str, float]:
        return {
            "recursion_factor": 0.8,
            "self_reference_weight": 0.6,
            "meta_awareness": 0.7,
            "convergence_threshold": 0.01,
        }

    def ingest(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        if isinstance(input_data, str):
            self.beliefs["original_claim"] = BeliefState(claim=input_data, confidence=1.0)
        elif isinstance(input_data, list):
            for i, claim in enumerate(input_data):
                self.beliefs[f"claim_{i}"] = BeliefState(claim=claim, confidence=1.0)
        elif isinstance(input_data, dict):
            for key, value in input_data.items():
                confidence = value if isinstance(value, (int, float)) else 1.0
                self.beliefs[key] = BeliefState(claim=key, confidence=confidence)

    def _recursive_examine(self, claim: str, depth: int = 0) -> float:
        if depth >= self.max_depth:
            return self.beliefs[claim].confidence
        current_confidence = self.beliefs[claim].confidence
        decay = self.parameters["recursion_factor"] ** depth
        meta_claim = f"Level {depth}: Examining '{claim[:30]}'"
        meta_confidence = current_confidence * decay
        self.nested_beliefs[claim].append(BeliefState(
            claim=meta_claim,
            confidence=meta_confidence,
            metadata={"depth": depth, "parent": claim}
        ))
        if abs(current_confidence - meta_confidence) > self.parameters["convergence_threshold"]:
            deeper_confidence = self._recursive_examine(claim, depth + 1)
            return (current_confidence + deeper_confidence) / 2
        return meta_confidence

    def reason(self) -> ThinkingOutput:
        start_time = time.time()
        belief_updates = {}
        insights = ["Initiating recursive thinking - nested self-referential analysis..."]

        for claim, belief in self.beliefs.items():
            insights.append(f"Recursively examining: '{claim[:40]}'")
            final_confidence = self._recursive_examine(claim)
            belief_updates[claim] = final_confidence
            recursion_depth = len(self.nested_beliefs[claim])
            insights.append(f"Recursion depth reached: {recursion_depth}")
            insights.append(f"Initial confidence: {belief.confidence:.3f}")
            insights.append(f"Final confidence after recursion: {final_confidence:.3f}")
            for i, nested in enumerate(self.nested_beliefs[claim][:3]):
                insights.append(f"Level {i}: {nested.confidence:.3f}")

        insights.append("Meta-cognitive reflection:")
        insights.append(f"Total recursion operations: {sum(len(v) for v in self.nested_beliefs.values())}")
        if self.nested_beliefs:
            insights.append(f"Average recursion depth: {np.mean([len(v) for v in self.nested_beliefs.values()]):.2f}")
        insights.append(f"Convergence achieved: {all(len(v) < self.max_depth for v in self.nested_beliefs.values())}")
        insights.append(f"Recursive thinking complete. Examined {len(self.beliefs)} claims recursively.")

        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=belief_updates,
            contradictions=[],
            insights=insights,
            metadata={
                "max_recursion_depth": max(len(v) for v in self.nested_beliefs.values()) if self.nested_beliefs else 0,
                "total_nested_beliefs": sum(len(v) for v in self.nested_beliefs.values()),
            },
            processing_time=time.time() - start_time,
        )
        self.history.append(result)
        return result


class DialecticalThinkingModule(ThinkingModule):
    def __init__(self, name: str = "DialecticalThinking", config: Optional[Dict[str, Any]] = None):
        self.theses: Dict[str, BeliefState] = {}
        self.antitheses: Dict[str, BeliefState] = {}
        self.syntheses: Dict[str, BeliefState] = {}
        super().__init__(name, config)

    def _initialize_parameters(self) -> Dict[str, float]:
        return {
            "thesis_weight": 0.4,
            "antithesis_weight": 0.4,
            "synthesis_emergence": 0.2,
            "integration_strength": 0.7,
        }

    def ingest(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        if isinstance(input_data, dict) and "theses" in input_data:
            for thesis_data in input_data["theses"]:
                thesis = thesis_data.get("thesis", "")
                self.theses[thesis] = BeliefState(
                    claim=thesis, confidence=thesis_data.get("confidence", 0.7)
                )
        elif isinstance(input_data, list):
            for thesis in input_data:
                self.theses[thesis] = BeliefState(claim=thesis, confidence=0.7)
        elif isinstance(input_data, str):
            self.theses[input_data] = BeliefState(claim=input_data, confidence=0.7)

    def _generate_antithesis(self, thesis: str) -> str:
        negation_phrases = [
            f"On the contrary, {thesis.lower()} is not the case",
            f"However, the opposite of {thesis[:30]} may be true",
            f"An alternative view suggests {thesis[:30]} is incomplete",
            f"Challenging {thesis[:30]} reveals contradictions"
        ]
        return str(np.random.choice(negation_phrases))

    def _synthesize(self, thesis: str, antithesis: str) -> str:
        synthesis_templates = [
            f"Integrating both perspectives: {thesis[:30]} and its opposite creates a higher understanding",
            f"The truth lies between {thesis[:30]} and its contradiction",
            f"A synthesis emerges: Both {thesis[:30]} and its opposite contain partial truths",
            f"Resolving the dialectic: {thesis[:30]} evolves through its negation"
        ]
        return str(np.random.choice(synthesis_templates))

    def reason(self) -> ThinkingOutput:
        start_time = time.time()
        belief_updates = {}
        insights = ["Initiating dialectical thinking - thesis-antithesis-synthesis process..."]
        contradictions = []

        for thesis_claim, thesis_belief in self.theses.items():
            insights.append(f"Thesis: '{thesis_claim[:50]}'")
            insights.append(f"Confidence: {thesis_belief.confidence:.3f}")

            antithesis_claim = self._generate_antithesis(thesis_claim)
            antithesis_confidence = 1.0 - thesis_belief.confidence
            self.antitheses[antithesis_claim] = BeliefState(
                claim=antithesis_claim, confidence=antithesis_confidence
            )
            insights.append(f"Antithesis: '{antithesis_claim[:50]}'")
            insights.append(f"Confidence: {antithesis_confidence:.3f}")

            synthesis_claim = self._synthesize(thesis_claim, antithesis_claim)
            synthesis_confidence = float(np.clip(
                thesis_belief.confidence * self.parameters["thesis_weight"] +
                antithesis_confidence * self.parameters["antithesis_weight"] +
                self.parameters["synthesis_emergence"],
                0.0, 1.0
            ))
            self.syntheses[synthesis_claim] = BeliefState(
                claim=synthesis_claim,
                confidence=synthesis_confidence,
                metadata={"thesis": thesis_claim, "antithesis": antithesis_claim}
            )
            insights.append(f"Synthesis: '{synthesis_claim[:50]}'")
            insights.append(f"Integrated confidence: {synthesis_confidence:.3f}")

            belief_updates[thesis_claim] = thesis_belief.confidence
            belief_updates[antithesis_claim] = antithesis_confidence
            belief_updates[synthesis_claim] = synthesis_confidence

            contradictions.append(Contradiction(
                belief_a=thesis_claim,
                belief_b=antithesis_claim,
                severity=abs(thesis_belief.confidence - antithesis_confidence),
                explanation="Dialectical opposition resolved through synthesis"
            ))

        insights.append(f"Dialectical process complete:")
        insights.append(f"Theses examined: {len(self.theses)}")
        insights.append(f"Antitheses generated: {len(self.antitheses)}")
        insights.append(f"Syntheses created: {len(self.syntheses)}")

        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=belief_updates,
            contradictions=contradictions,
            insights=insights,
            metadata={
                "theses_count": len(self.theses),
                "syntheses_count": len(self.syntheses),
            },
            processing_time=time.time() - start_time,
        )
        self.history.append(result)
        return result


class AbductiveThinkingModule(ThinkingModule):
    def __init__(self, name: str = "AbductiveThinking", config: Optional[Dict[str, Any]] = None):
        self.observations: List[str] = []
        self.hypotheses: Dict[str, Dict[str, Any]] = {}
        super().__init__(name, config)

    def _initialize_parameters(self) -> Dict[str, float]:
        return {
            "simplicity_weight": 0.6,
            "fit_weight": 0.4,
            "novelty_bonus": 0.1,
            "occam_factor": 0.7,
        }

    def ingest(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        if isinstance(input_data, dict) and "observations" in input_data:
            self.observations = input_data["observations"]
        elif isinstance(input_data, list):
            self.observations = input_data
        elif isinstance(input_data, str):
            self.observations = [input_data]

    def _generate_hypotheses(self, observation: str) -> List[Dict[str, Any]]:
        return [
            {"explanation": f"Direct causation: {observation[:30]} is caused by a simple mechanism",
             "complexity": 1, "fit": 0.8},
            {"explanation": f"Multiple factors: {observation[:30]} results from several causes",
             "complexity": 3, "fit": 0.9},
            {"explanation": f"Systemic effect: {observation[:30]} emerges from system properties",
             "complexity": 2, "fit": 0.7},
            {"explanation": f"Statistical variation: {observation[:30]} is random noise",
             "complexity": 1, "fit": 0.5},
            {"explanation": f"Hidden variable: {observation[:30]} is explained by unseen factors",
             "complexity": 2, "fit": 0.6},
        ]

    def _evaluate_hypothesis(self, hypothesis: Dict[str, Any]) -> float:
        simplicity_score = 1.0 / hypothesis["complexity"]
        score = (
            simplicity_score * self.parameters["simplicity_weight"] +
            hypothesis["fit"] * self.parameters["fit_weight"]
        )
        return float(np.clip(score, 0.0, 1.0))

    def reason(self) -> ThinkingOutput:
        start_time = time.time()
        belief_updates = {}
        insights = ["Initiating abductive thinking - inferring best explanations..."]

        for observation in self.observations:
            insights.append(f"Observation: '{observation[:50]}'")
            insights.append("Generating explanatory hypotheses...")
            hypotheses = self._generate_hypotheses(observation)
            scored_hypotheses = []
            for hyp in hypotheses:
                score = self._evaluate_hypothesis(hyp)
                scored_hypotheses.append((hyp, score))
                self.hypotheses[hyp["explanation"]] = {
                    "score": score,
                    "complexity": hyp["complexity"],
                    "fit": hyp["fit"],
                    "observation": observation,
                }
            scored_hypotheses.sort(key=lambda x: x[1], reverse=True)
            insights.append("Best explanations (Occam's Razor applied):")
            for i, (hyp, score) in enumerate(scored_hypotheses[:3], 1):
                insights.append(f"{i}. {hyp['explanation'][:60]}")
                insights.append(f"Score: {score:.3f} | Complexity: {hyp['complexity']} | Fit: {hyp['fit']:.2f}")
                belief_updates[hyp["explanation"]] = score

        insights.append(f"Abductive reasoning complete:")
        insights.append(f"Observations analyzed: {len(self.observations)}")
        insights.append(f"Hypotheses generated: {len(self.hypotheses)}")
        insights.append("Best explanations selected using Occam's Razor")

        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=belief_updates,
            contradictions=[],
            insights=insights,
            metadata={
                "observations_count": len(self.observations),
                "hypotheses_count": len(self.hypotheses),
            },
            processing_time=time.time() - start_time,
        )
        self.history.append(result)
        return result


class AnalogicalThinkingModule(ThinkingModule):
    def __init__(self, name: str = "AnalogicalThinking", config: Optional[Dict[str, Any]] = None):
        self.source_domain: Dict[str, Any] = {}
        self.target_domain: Dict[str, Any] = {}
        self.mappings: List[Dict[str, Any]] = []
        super().__init__(name, config)

    def _initialize_parameters(self) -> Dict[str, float]:
        return {
            "similarity_threshold": 0.6,
            "structural_weight": 0.7,
            "surface_weight": 0.3,
            "transfer_confidence": 0.6,
        }

    def ingest(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        if isinstance(input_data, dict):
            if "source" in input_data:
                self.source_domain = input_data["source"]
            if "target" in input_data:
                self.target_domain = input_data["target"]
        elif isinstance(input_data, str):
            self.target_domain = {"problem": input_data}

    def _find_analogies(self, target_problem: str) -> List[Dict[str, Any]]:
        return [
            {"source": "Water flowing through pipes", "target": target_problem,
             "mapping": "flow -> process, pipes -> channels, pressure -> force", "similarity": 0.7},
            {"source": "Ecosystem balance", "target": target_problem,
             "mapping": "species -> components, predation -> interaction, balance -> stability", "similarity": 0.75},
            {"source": "Computer network", "target": target_problem,
             "mapping": "nodes -> elements, connections -> relationships, bandwidth -> capacity", "similarity": 0.8},
            {"source": "Economic market", "target": target_problem,
             "mapping": "supply/demand -> balance, price -> value, competition -> optimization", "similarity": 0.65},
        ]

    def _evaluate_analogy(self, analogy: Dict[str, Any]) -> float:
        structural_score = analogy["similarity"] * self.parameters["structural_weight"]
        surface_score = 0.5 * self.parameters["surface_weight"]
        return structural_score + surface_score

    def reason(self) -> ThinkingOutput:
        start_time = time.time()
        belief_updates = {}
        insights = ["Initiating analogical thinking - finding cross-domain patterns..."]

        target_problem = self.target_domain.get("problem", "Unknown problem")
        insights.append(f"Target problem: '{target_problem[:50]}'")
        insights.append("Searching for analogous situations...")
        analogies = self._find_analogies(target_problem)

        for analogy in analogies:
            score = self._evaluate_analogy(analogy)
            if score >= self.parameters["similarity_threshold"]:
                insights.append(f"Analogy found:")
                insights.append(f"Source: {analogy['source']}")
                insights.append(f"Mapping: {analogy['mapping']}")
                insights.append(f"Similarity: {analogy['similarity']:.2f}")
                insights.append(f"Quality score: {score:.3f}")
                transferred_belief = f"By analogy with {analogy['source']}: {target_problem}"
                belief_updates[transferred_belief] = score * self.parameters["transfer_confidence"]
                self.mappings.append({
                    "source": analogy["source"],
                    "target": target_problem,
                    "mapping": analogy["mapping"],
                    "score": score,
                })

        insights.append(f"Analogical reasoning complete:")
        insights.append(f"Analogies found: {len(self.mappings)}")
        insights.append(f"Knowledge transferred across {len(self.mappings)} domains")

        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=belief_updates,
            contradictions=[],
            insights=insights,
            metadata={
                "analogies_found": len(self.mappings),
                "mappings": self.mappings,
            },
            processing_time=time.time() - start_time,
        )
        self.history.append(result)
        return result
