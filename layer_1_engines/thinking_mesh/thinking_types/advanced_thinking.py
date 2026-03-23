"""
CriticalThinkingModule, LateralThinkingModule, SystemsThinkingModule, ProbabilisticThinkingModule
Ported from Parmenion/Agents/thinking_module/thinking_types/advanced_thinking.py
"""

import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from ..base import ThinkingModule, ThinkingOutput, Contradiction, BeliefState
import time
from collections import defaultdict


class CriticalThinkingModule(ThinkingModule):
    def __init__(self, name: str = "CriticalThinking", config: Optional[Dict[str, Any]] = None):
        self.evidence_store: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        self.fallacies_detected: List[Dict[str, Any]] = []
        super().__init__(name, config)

    def _initialize_parameters(self) -> Dict[str, float]:
        return {
            "evidence_threshold": 0.6,
            "skepticism_level": 0.7,
            "source_credibility_weight": 0.8,
            "logical_consistency_weight": 0.9,
            "bias_detection_sensitivity": 0.5,
        }

    def ingest(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        if isinstance(input_data, dict) and "claims" in input_data:
            for cd in input_data["claims"]:
                claim = cd.get("claim", "")
                evidence = cd.get("evidence", [])
                source = cd.get("source", "unknown")
                self.evidence_store[claim].extend([{
                    "text": e,
                    "source": source,
                    "credibility": self._assess_credibility(source),
                } for e in (evidence if isinstance(evidence, list) else [evidence])])
        elif isinstance(input_data, str):
            self.evidence_store[input_data] = []

    def _assess_credibility(self, source: str) -> float:
        reliable = ["peer-reviewed", "official", "verified", "academic"]
        unreliable = ["rumor", "unverified", "anonymous"]
        score = 0.5
        s = source.lower()
        for m in reliable:
            if m in s:
                score += 0.1
        for m in unreliable:
            if m in s:
                score -= 0.2
        return float(np.clip(score, 0.0, 1.0))

    def _detect_fallacies(self, claim: str, evidence: List[Dict[str, Any]]) -> List[str]:
        fallacies = []
        cl = claim.lower()
        if any(w in cl for w in ["stupid", "idiot", "fool"]):
            fallacies.append("ad_hominem")
        if ("expert says" in cl or "authority claims" in cl) and len(evidence) < 2:
            fallacies.append("appeal_to_authority")
        if "either" in cl and "or" in cl:
            fallacies.append("potential_false_dichotomy")
        if ("all" in cl or "every" in cl) and len(evidence) < 3:
            fallacies.append("hasty_generalization")
        return fallacies

    def _are_contradictory(self, a: str, b: str) -> bool:
        neg = ["not", "no", "never", "cannot", "isn't", "aren't", "won't"]
        aw, bw = set(a.lower().split()), set(b.lower().split())
        overlap = len(aw & bw) / max(len(aw), len(bw))
        return overlap > 0.5 and (
            any(n in a.lower() for n in neg) != any(n in b.lower() for n in neg)
        )

    def reason(self) -> ThinkingOutput:
        start_time = time.time()
        belief_updates, contradictions, insights = {}, [], []
        insights.append("Initiating critical analysis with skeptical reasoning...")

        for claim, evidence_list in self.evidence_store.items():
            if not evidence_list:
                confidence = 0.1 * (1.0 - self.parameters["skepticism_level"])
                insights.append(f"No evidence for claim: '{claim[:50]}' — Low confidence")
            else:
                avg_cred = sum(e["credibility"] for e in evidence_list) / len(evidence_list)
                sf = min(1.0, len(evidence_list) / 5.0)
                confidence = avg_cred * sf * self.parameters["source_credibility_weight"]
                confidence *= (1.0 - self.parameters["skepticism_level"] * 0.3)
                insights.append(f"Evidence quality for '{claim[:50]}': {avg_cred:.2f} ({len(evidence_list)} sources)")

            fallacies = self._detect_fallacies(claim, evidence_list)
            if fallacies:
                confidence *= 0.5
                self.fallacies_detected.append({"claim": claim, "fallacies": fallacies})
                insights.append(f"Fallacies in '{claim[:50]}': {fallacies}")

            belief_updates[claim] = float(np.clip(confidence, 0.0, 1.0))
            self.update_belief(claim, belief_updates[claim], [e["text"] for e in evidence_list])

        claims_list = list(self.evidence_store.keys())
        for i, ca in enumerate(claims_list):
            for cb in claims_list[i + 1:]:
                if self._are_contradictory(ca, cb):
                    contradictions.append(Contradiction(
                        belief_a=ca,
                        belief_b=cb,
                        severity=abs(belief_updates.get(ca, 0) - belief_updates.get(cb, 0)),
                        explanation="Critical analysis reveals logical contradiction",
                    ))

        insights.append(f"Critical analysis complete. {len(self.evidence_store)} claims evaluated.")
        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=belief_updates,
            contradictions=contradictions,
            insights=insights,
            metadata={"fallacies_detected": self.fallacies_detected},
            processing_time=time.time() - start_time,
        )
        self.history.append(result)
        return result


class LateralThinkingModule(ThinkingModule):
    def __init__(self, name: str = "LateralThinking", config: Optional[Dict[str, Any]] = None):
        self.perspectives: List[str] = []
        self.analogies: List[Tuple[str, str]] = []
        super().__init__(name, config)

    def _initialize_parameters(self) -> Dict[str, float]:
        return {
            "creativity_factor": 0.8,
            "randomness": 0.6,
            "perspective_diversity": 0.7,
            "constraint_relaxation": 0.5,
            "analogy_strength": 0.6,
        }

    def ingest(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        if isinstance(input_data, str):
            self.beliefs["original_problem"] = BeliefState(claim=input_data, confidence=1.0)
        elif isinstance(input_data, dict):
            for claim, data in input_data.items():
                self.beliefs[claim] = BeliefState(
                    claim=claim, confidence=data.get("confidence", 0.5) if isinstance(data, dict) else 0.5
                )

    def _generate_random_provocation(self, claim: str) -> str:
        provocations = [
            f"What if {claim} was completely opposite?",
            f"What if {claim} happened in reverse?",
            f"What if we had infinite resources for {claim}?",
            f"What if we couldn't use the obvious solution for {claim}?",
            f"What would a child say about {claim}?",
            f"What if {claim} was a metaphor?",
        ]
        return str(np.random.choice(provocations))

    def _generate_alternative_perspectives(self, claim: str) -> List[str]:
        perspectives = [
            f"From an optimist's view: {claim} represents opportunity",
            f"From a pessimist's view: {claim} reveals risks",
            f"From a systems perspective: {claim} is interconnected",
            f"From a historical lens: {claim} echoes past patterns",
            f"From an outsider's view: {claim} challenges assumptions",
        ]
        return list(np.random.choice(perspectives, size=min(3, len(perspectives)), replace=False))

    def _find_analogies(self, claim: str) -> List[str]:
        templates = [
            f"{claim} is like a river flowing around obstacles",
            f"{claim} resembles a tree growing from constraints",
            f"{claim} mirrors a jazz improvisation — structure + freedom",
        ]
        return [str(np.random.choice(templates))]

    def reason(self) -> ThinkingOutput:
        start_time = time.time()
        belief_updates, insights = {}, []
        insights.append("Initiating lateral thinking — exploring creative alternatives...")

        for claim, belief in self.beliefs.items():
            insights.append(f"Provocation: {self._generate_random_provocation(claim)}")
            perspectives = self._generate_alternative_perspectives(claim)
            self.perspectives.extend(perspectives)
            for p in perspectives:
                insights.append(f"Perspective: {p}")
                belief_updates[p] = float(np.random.random() * self.parameters["perspective_diversity"])
            for analogy in self._find_analogies(claim):
                insights.append(f"Analogy: {analogy}")
                belief_updates[analogy] = self.parameters["analogy_strength"]
            boost = float(np.random.random() * self.parameters["creativity_factor"] * 0.3)
            belief_updates[claim] = min(1.0, belief.confidence + boost)

        insights.append(f"Lateral thinking generated {len(self.perspectives)} perspectives")
        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=belief_updates,
            contradictions=[],
            insights=insights,
            metadata={"perspectives_generated": len(self.perspectives)},
            processing_time=time.time() - start_time,
        )
        self.history.append(result)
        return result


class SystemsThinkingModule(ThinkingModule):
    def __init__(self, name: str = "SystemsThinking", config: Optional[Dict[str, Any]] = None):
        self.connections: Dict[Tuple[str, str], float] = {}
        self.feedback_loops: List[List[str]] = []
        self.leverage_points: List[Dict[str, Any]] = []
        super().__init__(name, config)

    def _initialize_parameters(self) -> Dict[str, float]:
        return {
            "connection_threshold": 0.4,
            "feedback_sensitivity": 0.6,
            "emergence_factor": 0.7,
            "holistic_weight": 0.8,
            "delay_awareness": 0.5,
        }

    def ingest(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        if isinstance(input_data, dict) and "elements" in input_data:
            for element in input_data["elements"]:
                self.beliefs[element] = BeliefState(claim=element, confidence=0.5)
            for conn in input_data.get("connections", []):
                self.connections[(conn["from"], conn["to"])] = conn.get("strength", 0.5)
        elif isinstance(input_data, list):
            for element in input_data:
                self.beliefs[element] = BeliefState(claim=element, confidence=0.5)

    def _identify_feedback_loops(self) -> List[List[str]]:
        loops: List[List[str]] = []
        for start in self.beliefs:
            path = [start]
            visited: set = set()

            def dfs(node: str, depth: int = 0) -> None:
                if depth > 10:
                    return
                visited.add(node)
                for (fn, tn), strength in self.connections.items():
                    if fn == node and strength > self.parameters["connection_threshold"]:
                        if tn == start and len(path) > 2:
                            loops.append(list(path) + [tn])
                        elif tn not in visited:
                            path.append(tn)
                            dfs(tn, depth + 1)
                            path.pop()

            dfs(start)
        return loops

    def _calculate_emergence(self) -> float:
        n = len(self.beliefs)
        if n < 2:
            return 0.0
        potential = n * (n - 1) / 2
        connectivity = len(self.connections) / potential if potential > 0 else 0.0
        return min(1.0, connectivity * self.parameters["emergence_factor"])

    def reason(self) -> ThinkingOutput:
        start_time = time.time()
        belief_updates, insights = {}, []
        insights.append("Initiating systems thinking — analyzing interconnections...")

        self.feedback_loops = self._identify_feedback_loops()
        if self.feedback_loops:
            insights.append(f"Detected {len(self.feedback_loops)} feedback loops")
        emergence = self._calculate_emergence()
        insights.append(f"System emergence factor: {emergence:.2f}")

        for element, belief in self.beliefs.items():
            confidence = belief.confidence
            for (fn, tn), strength in self.connections.items():
                if tn == element and fn in self.beliefs:
                    confidence += self.beliefs[fn].confidence * strength * 0.1
            confidence += emergence * 0.2
            confidence *= self.parameters["holistic_weight"]
            belief_updates[element] = float(np.clip(confidence, 0.0, 1.0))

        for element in self.beliefs:
            outgoing = sum(1 for (fn, _) in self.connections if fn == element)
            if outgoing >= 3:
                self.leverage_points.append({"element": element, "influence": outgoing})
                insights.append(f"Leverage point: '{element}' (influences {outgoing})")

        insights.append(f"Systems analysis complete. {len(self.beliefs)} elements, {len(self.connections)} connections.")
        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=belief_updates,
            contradictions=[],
            insights=insights,
            metadata={
                "feedback_loops": len(self.feedback_loops),
                "leverage_points": len(self.leverage_points),
                "emergence_factor": emergence,
            },
            processing_time=time.time() - start_time,
        )
        self.history.append(result)
        return result


class ProbabilisticThinkingModule(ThinkingModule):
    def __init__(self, name: str = "ProbabilisticThinking", config: Optional[Dict[str, Any]] = None):
        self.priors: Dict[str, float] = {}
        self.likelihoods: Dict[str, float] = {}
        self.posteriors: Dict[str, float] = {}
        super().__init__(name, config)

    def _initialize_parameters(self) -> Dict[str, float]:
        return {
            "prior_weight": 0.3,
            "likelihood_weight": 0.7,
            "uncertainty_tolerance": 0.2,
            "update_rate": 0.5,
            "evidence_threshold": 0.6,
        }

    def ingest(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        if isinstance(input_data, dict):
            for claim, data in input_data.items():
                prior = data.get("prior", 0.5) if isinstance(data, dict) else 0.5
                self.priors[claim] = prior
                self.beliefs[claim] = BeliefState(claim=claim, confidence=prior)
        elif isinstance(input_data, list):
            for claim in input_data:
                self.priors[claim] = 0.5
                self.beliefs[claim] = BeliefState(claim=claim, confidence=0.5)

    def _bayesian_update(self, prior: float, likelihood: float) -> float:
        prior = max(0.01, min(0.99, prior))
        prior_odds = prior / (1 - prior)
        posterior_odds = prior_odds * likelihood
        return float(np.clip(posterior_odds / (1 + posterior_odds), 0.0, 1.0))

    def reason(self) -> ThinkingOutput:
        start_time = time.time()
        belief_updates, insights = {}, []
        insights.append("Initiating probabilistic reasoning with Bayesian updates...")

        for claim, belief in self.beliefs.items():
            prior = self.priors.get(claim, 0.5)
            likelihood = float(np.random.beta(5, 2))
            posterior = self._bayesian_update(prior, likelihood)
            self.posteriors[claim] = posterior
            belief_updates[claim] = posterior
            uncertainty = -(posterior * np.log2(posterior + 1e-10) +
                           (1 - posterior) * np.log2(1 - posterior + 1e-10))
            insights.append(f"Prior: {prior:.3f} → Posterior: {posterior:.3f} (uncertainty: {uncertainty:.3f}) '{claim[:40]}'")

        insights.append(f"Probabilistic update complete for {len(self.beliefs)} beliefs")
        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=belief_updates,
            contradictions=[],
            insights=insights,
            metadata={"priors": self.priors, "posteriors": self.posteriors},
            processing_time=time.time() - start_time,
        )
        self.history.append(result)
        return result
