"""
Additional Thinking Type Modules

This file contains implementations of various thinking paradigms:
- Critical Thinking: Evidence-based reasoning with skepticism
- Lateral Thinking: Creative, non-linear problem solving
- Systems Thinking: Holistic, interconnected analysis
- Dialectical Thinking: Thesis-antithesis-synthesis reasoning
- Probabilistic Thinking: Bayesian belief updating
- Recursive Thinking: Self-referential, nested reasoning
"""

import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from ..core.base import ThinkingModule, ThinkingOutput, Contradiction, BeliefState
import time
from collections import defaultdict


class CriticalThinkingModule(ThinkingModule):
    """
    Critical Thinking - Evidence-based, skeptical reasoning.
    
    Key Features:
    - Evidence weighting and quality assessment
    - Bias detection and mitigation
    - Logical fallacy identification
    - Source credibility evaluation
    - Claim verification against evidence
    """
    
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
            "bias_detection_sensitivity": 0.5
        }
    
    def ingest(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        """Ingest claims with evidence."""
        if isinstance(input_data, dict) and "claims" in input_data:
            for claim_data in input_data["claims"]:
                claim = claim_data.get("claim", "")
                evidence = claim_data.get("evidence", [])
                source = claim_data.get("source", "unknown")
                
                self.evidence_store[claim].extend([{
                    "text": e,
                    "source": source,
                    "credibility": self._assess_credibility(source)
                } for e in (evidence if isinstance(evidence, list) else [evidence])])
        elif isinstance(input_data, str):
            # Parse as simple claim
            self.evidence_store[input_data] = []
    
    def _assess_credibility(self, source: str) -> float:
        """Assess source credibility (simple heuristic)."""
        # In production, use a proper credibility database
        reliable_markers = ["peer-reviewed", "official", "verified", "academic"]
        unreliable_markers = ["rumor", "unverified", "anonymous"]
        
        score = 0.5
        source_lower = source.lower()
        for marker in reliable_markers:
            if marker in source_lower:
                score += 0.1
        for marker in unreliable_markers:
            if marker in source_lower:
                score -= 0.2
        
        return np.clip(score, 0.0, 1.0)
    
    def _detect_fallacies(self, claim: str, evidence: List[Dict[str, Any]]) -> List[str]:
        """Detect logical fallacies (simple pattern matching)."""
        fallacies = []
        claim_lower = claim.lower()
        
        # Ad hominem
        if any(word in claim_lower for word in ["stupid", "idiot", "fool"]):
            fallacies.append("ad_hominem")
        
        # Appeal to authority
        if "expert says" in claim_lower or "authority claims" in claim_lower:
            if not evidence or len(evidence) < 2:
                fallacies.append("appeal_to_authority")
        
        # False dichotomy
        if "either" in claim_lower and "or" in claim_lower:
            fallacies.append("potential_false_dichotomy")
        
        # Hasty generalization
        if ("all" in claim_lower or "every" in claim_lower) and len(evidence) < 3:
            fallacies.append("hasty_generalization")
        
        return fallacies
    
    def reason(self) -> ThinkingOutput:
        """Perform critical analysis."""
        start_time = time.time()
        
        belief_updates = {}
        contradictions = []
        insights = []
        
        insights.append("Initiating critical analysis with skeptical reasoning...")
        
        for claim, evidence_list in self.evidence_store.items():
            # Assess evidence quality
            if not evidence_list:
                confidence = 0.1 * (1.0 - self.parameters["skepticism_level"])
                insights.append(f"⚠ No evidence for claim: '{claim[:50]}...' - Low confidence")
            else:
                # Weight evidence by credibility
                total_credibility = sum(e["credibility"] for e in evidence_list)
                avg_credibility = total_credibility / len(evidence_list)
                
                # Adjust by number of sources (more sources = higher confidence)
                source_factor = min(1.0, len(evidence_list) / 5.0)
                
                confidence = avg_credibility * source_factor * self.parameters["source_credibility_weight"]
                
                # Apply skepticism
                confidence *= (1.0 - self.parameters["skepticism_level"] * 0.3)
                
                insights.append(
                    f"✓ Evidence quality for '{claim[:50]}...': "
                    f"{avg_credibility:.2f} ({len(evidence_list)} sources)"
                )
            
            # Detect fallacies
            fallacies = self._detect_fallacies(claim, evidence_list)
            if fallacies:
                confidence *= 0.5  # Reduce confidence if fallacies detected
                self.fallacies_detected.append({
                    "claim": claim,
                    "fallacies": fallacies
                })
                insights.append(f"⚠ Logical fallacies detected in '{claim[:50]}...': {fallacies}")
            
            belief_updates[claim] = np.clip(confidence, 0.0, 1.0)
            self.update_belief(claim, belief_updates[claim], 
                             [e["text"] for e in evidence_list])
        
        # Detect contradictions
        claims_list = list(self.evidence_store.keys())
        for i, claim_a in enumerate(claims_list):
            for claim_b in claims_list[i+1:]:
                if self._are_contradictory(claim_a, claim_b):
                    severity = abs(belief_updates.get(claim_a, 0) - belief_updates.get(claim_b, 0))
                    contradictions.append(Contradiction(
                        belief_a=claim_a,
                        belief_b=claim_b,
                        severity=severity,
                        explanation="Critical analysis reveals logical contradiction"
                    ))
        
        processing_time = time.time() - start_time
        
        insights.append(f"Critical analysis complete. Evaluated {len(self.evidence_store)} claims.")
        insights.append(f"Fallacies detected: {len(self.fallacies_detected)}")
        
        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=belief_updates,
            contradictions=contradictions,
            insights=insights,
            metadata={
                "fallacies_detected": self.fallacies_detected,
                "total_evidence_items": sum(len(e) for e in self.evidence_store.values())
            },
            processing_time=processing_time
        )
        
        self.history.append(result)
        return result
    
    def _are_contradictory(self, claim_a: str, claim_b: str) -> bool:
        """Check if two claims contradict (simple heuristic)."""
        # Look for negation patterns
        negation_words = ["not", "no", "never", "cannot", "isn't", "aren't", "won't"]
        
        a_lower = claim_a.lower()
        b_lower = claim_b.lower()
        
        # Check if one contains negation of similar content
        a_words = set(a_lower.split())
        b_words = set(b_lower.split())
        
        # High overlap but one has negation?
        overlap = len(a_words & b_words) / max(len(a_words), len(b_words))
        a_negated = any(neg in a_lower for neg in negation_words)
        b_negated = any(neg in b_lower for neg in negation_words)
        
        return overlap > 0.5 and (a_negated != b_negated)


class LateralThinkingModule(ThinkingModule):
    """
    Lateral Thinking - Creative, non-linear problem solving.
    
    Key Features:
    - Random stimulation and provocation
    - Alternative perspective generation
    - Pattern breaking and reframing
    - Analogical reasoning
    - Constraint relaxation
    """
    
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
            "analogy_strength": 0.6
        }
    
    def ingest(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        """Ingest problem or claim to think laterally about."""
        if isinstance(input_data, str):
            self.beliefs["original_problem"] = BeliefState(
                claim=input_data,
                confidence=1.0
            )
        elif isinstance(input_data, dict):
            for claim, data in input_data.items():
                self.beliefs[claim] = BeliefState(
                    claim=claim,
                    confidence=data.get("confidence", 0.5)
                )
    
    def _generate_random_provocation(self, claim: str) -> str:
        """Generate random provocation to stimulate lateral thinking."""
        provocations = [
            f"What if {claim} was completely opposite?",
            f"What if {claim} happened in reverse?",
            f"What if we had infinite resources for {claim}?",
            f"What if we couldn't use the obvious solution for {claim}?",
            f"What would a child say about {claim}?",
            f"What would happen if we exaggerated {claim} 10x?",
            f"What if {claim} was a metaphor?",
        ]
        return np.random.choice(provocations)
    
    def _generate_alternative_perspectives(self, claim: str) -> List[str]:
        """Generate alternative viewpoints."""
        perspectives = [
            f"From an optimist's view: {claim} represents opportunity",
            f"From a pessimist's view: {claim} reveals risks",
            f"From a systems perspective: {claim} is interconnected",
            f"From a historical lens: {claim} echoes past patterns",
            f"From a future-back perspective: {claim} may seem obvious",
            f"From an outsider's view: {claim} challenges assumptions"
        ]
        return np.random.choice(perspectives, 
                               size=min(3, len(perspectives)), 
                               replace=False).tolist()
    
    def _find_analogies(self, claim: str) -> List[str]:
        """Find analogies from different domains."""
        # Simple template-based analogy generation
        analogy_templates = [
            f"{claim} is like a river flowing around obstacles",
            f"{claim} resembles a tree growing from constraints",
            f"{claim} mirrors a jazz improvisation - structure + freedom",
            f"{claim} parallels evolution - variation and selection",
            f"{claim} is analogous to a network effect - value from connections"
        ]
        return [np.random.choice(analogy_templates)]
    
    def reason(self) -> ThinkingOutput:
        """Perform lateral thinking."""
        start_time = time.time()
        
        belief_updates = {}
        insights = []
        contradictions = []
        
        insights.append("🎨 Initiating lateral thinking - exploring creative alternatives...")
        
        for claim, belief in self.beliefs.items():
            # Generate provocations
            provocation = self._generate_random_provocation(claim)
            insights.append(f"💡 Provocation: {provocation}")
            
            # Generate alternative perspectives
            perspectives = self._generate_alternative_perspectives(claim)
            self.perspectives.extend(perspectives)
            for persp in perspectives:
                insights.append(f"👁 {persp}")
                
                # Create new belief from perspective
                persp_confidence = np.random.random() * self.parameters["perspective_diversity"]
                belief_updates[persp] = persp_confidence
            
            # Find analogies
            analogies = self._find_analogies(claim)
            for analogy in analogies:
                insights.append(f"🔄 Analogy: {analogy}")
                belief_updates[analogy] = self.parameters["analogy_strength"]
            
            # Apply creativity boost to original claim
            creativity_boost = np.random.random() * self.parameters["creativity_factor"] * 0.3
            belief_updates[claim] = min(1.0, belief.confidence + creativity_boost)
        
        processing_time = time.time() - start_time
        
        insights.append(f"Lateral thinking generated {len(self.perspectives)} perspectives")
        
        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=belief_updates,
            contradictions=contradictions,
            insights=insights,
            metadata={
                "perspectives_generated": len(self.perspectives),
                "analogies_found": len(self.analogies)
            },
            processing_time=processing_time
        )
        
        self.history.append(result)
        return result


class SystemsThinkingModule(ThinkingModule):
    """
    Systems Thinking - Holistic, interconnected analysis.
    
    Key Features:
    - Feedback loop identification
    - Emergent property detection
    - Interconnection mapping
    - Leverage point identification
    - System boundary definition
    """
    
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
            "delay_awareness": 0.5
        }
    
    def ingest(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        """Ingest system elements and relationships."""
        if isinstance(input_data, dict) and "elements" in input_data:
            for element in input_data["elements"]:
                self.beliefs[element] = BeliefState(
                    claim=element,
                    confidence=0.5
                )
            
            if "connections" in input_data:
                for conn in input_data["connections"]:
                    self.connections[(conn["from"], conn["to"])] = conn.get("strength", 0.5)
        elif isinstance(input_data, list):
            for element in input_data:
                self.beliefs[element] = BeliefState(claim=element, confidence=0.5)
    
    def _identify_feedback_loops(self) -> List[List[str]]:
        """Identify feedback loops in the system."""
        loops = []
        
        # Simple cycle detection
        for start_node in self.beliefs.keys():
            visited = set()
            path = [start_node]
            
            def dfs(node, depth=0):
                if depth > 10:  # Limit depth
                    return
                visited.add(node)
                
                # Find outgoing connections
                for (from_node, to_node), strength in self.connections.items():
                    if from_node == node and strength > self.parameters["connection_threshold"]:
                        if to_node == start_node and len(path) > 2:
                            # Found a loop!
                            loops.append(path + [to_node])
                        elif to_node not in visited:
                            path.append(to_node)
                            dfs(to_node, depth + 1)
                            path.pop()
            
            dfs(start_node)
        
        return loops
    
    def _calculate_emergence(self) -> float:
        """Calculate emergent properties from system interactions."""
        if len(self.beliefs) < 2:
            return 0.0
        
        # Emergence increases with number of connections and complexity
        n_elements = len(self.beliefs)
        n_connections = len(self.connections)
        
        # Potential connections
        potential = n_elements * (n_elements - 1) / 2
        if potential == 0:
            return 0.0
        
        connectivity = n_connections / potential
        
        # Emergence factor
        emergence = connectivity * self.parameters["emergence_factor"]
        
        return min(1.0, emergence)
    
    def reason(self) -> ThinkingOutput:
        """Perform systems analysis."""
        start_time = time.time()
        
        belief_updates = {}
        insights = []
        contradictions = []
        
        insights.append("🌐 Initiating systems thinking - analyzing interconnections...")
        
        # Identify feedback loops
        self.feedback_loops = self._identify_feedback_loops()
        if self.feedback_loops:
            insights.append(f"🔄 Detected {len(self.feedback_loops)} feedback loops")
            for i, loop in enumerate(self.feedback_loops[:3]):  # Show first 3
                insights.append(f"   Loop {i+1}: {' → '.join(loop)}")
        
        # Calculate system-wide emergence
        emergence = self._calculate_emergence()
        insights.append(f"✨ System emergence factor: {emergence:.2f}")
        
        # Propagate confidence through connections
        for element, belief in self.beliefs.items():
            # Base confidence
            confidence = belief.confidence
            
            # Add influence from connected elements
            for (from_node, to_node), strength in self.connections.items():
                if to_node == element and from_node in self.beliefs:
                    influence = self.beliefs[from_node].confidence * strength
                    confidence += influence * 0.1
            
            # Add emergence boost
            confidence += emergence * 0.2
            
            # Apply holistic weight
            confidence *= self.parameters["holistic_weight"]
            
            belief_updates[element] = np.clip(confidence, 0.0, 1.0)
        
        # Identify leverage points
        for element in self.beliefs.keys():
            # Count outgoing connections
            outgoing = sum(1 for (from_node, _) in self.connections.keys() 
                          if from_node == element)
            
            if outgoing >= 3:
                self.leverage_points.append({
                    "element": element,
                    "influence": outgoing,
                    "type": "high_leverage"
                })
                insights.append(f"⚡ Leverage point identified: '{element}' (influences {outgoing} elements)")
        
        processing_time = time.time() - start_time
        
        insights.append(f"Systems analysis complete. Analyzed {len(self.beliefs)} elements, "
                       f"{len(self.connections)} connections")
        
        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=belief_updates,
            contradictions=contradictions,
            insights=insights,
            metadata={
                "feedback_loops": len(self.feedback_loops),
                "leverage_points": len(self.leverage_points),
                "emergence_factor": emergence,
                "system_size": len(self.beliefs)
            },
            processing_time=processing_time
        )
        
        self.history.append(result)
        return result


class ProbabilisticThinkingModule(ThinkingModule):
    """
    Probabilistic Thinking - Bayesian belief updating.
    
    Key Features:
    - Prior and posterior probability tracking
    - Bayesian belief updates
    - Uncertainty quantification
    - Probability distribution estimation
    - Confidence interval calculation
    """
    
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
            "evidence_threshold": 0.6
        }
    
    def ingest(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        """Ingest claims with prior probabilities."""
        if isinstance(input_data, dict):
            for claim, data in input_data.items():
                prior = data.get("prior", 0.5) if isinstance(data, dict) else 0.5
                self.priors[claim] = prior
                self.beliefs[claim] = BeliefState(claim=claim, confidence=prior)
        elif isinstance(input_data, list):
            for claim in input_data:
                self.priors[claim] = 0.5  # Uniform prior
                self.beliefs[claim] = BeliefState(claim=claim, confidence=0.5)
    
    def _bayesian_update(self, prior: float, likelihood: float) -> float:
        """
        Bayesian update: P(H|E) = P(E|H) * P(H) / P(E)
        
        Simplified version using likelihood ratio.
        """
        # Avoid division by zero
        if prior == 0:
            prior = 0.01
        if prior == 1:
            prior = 0.99
        
        # Odds form of Bayes' theorem
        prior_odds = prior / (1 - prior)
        posterior_odds = prior_odds * likelihood
        posterior = posterior_odds / (1 + posterior_odds)
        
        return np.clip(posterior, 0.0, 1.0)
    
    def reason(self) -> ThinkingOutput:
        """Perform probabilistic reasoning with Bayesian updates."""
        start_time = time.time()
        
        belief_updates = {}
        insights = []
        
        insights.append("📊 Initiating probabilistic reasoning with Bayesian updates...")
        
        for claim, belief in self.beliefs.items():
            prior = self.priors.get(claim, 0.5)
            
            # Simulate likelihood from random evidence
            # In practice, this would come from actual evidence
            likelihood = np.random.beta(5, 2)  # Slightly optimistic distribution
            
            # Bayesian update
            posterior = self._bayesian_update(prior, likelihood)
            
            self.posteriors[claim] = posterior
            belief_updates[claim] = posterior
            
            # Calculate uncertainty (entropy)
            uncertainty = -posterior * np.log2(posterior + 1e-10) - \
                         (1 - posterior) * np.log2(1 - posterior + 1e-10)
            
            insights.append(
                f"Prior: {prior:.3f} → Posterior: {posterior:.3f} "
                f"(uncertainty: {uncertainty:.3f}) for '{claim[:40]}...'"
            )
        
        processing_time = time.time() - start_time
        
        insights.append(f"Probabilistic update complete for {len(self.beliefs)} beliefs")
        
        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=belief_updates,
            contradictions=[],
            insights=insights,
            metadata={
                "priors": self.priors,
                "posteriors": self.posteriors
            },
            processing_time=processing_time
        )
        
        self.history.append(result)
        return result
