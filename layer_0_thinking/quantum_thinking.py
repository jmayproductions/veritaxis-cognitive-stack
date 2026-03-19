"""
Quantum-Inspired Thinking Module — Probabilistic Superposition Reasoning

IMPORTANT: This module uses quantum computing vocabulary as a metaphor for
probabilistic reasoning. It does NOT perform quantum computation. There is no
qubit hardware, no quantum gates executing on quantum processors. All operations
are classical floating-point math on a standard CPU.

What this module actually does:
- Represents beliefs as probability amplitude vectors (classical arrays)
- Applies linear transformations named after quantum gates (Pauli-X, Hadamard)
  which are simply matrix multiplications on probability distributions
- "Measurement collapse" = selecting the highest-probability hypothesis
- "Superposition" = maintaining multiple weighted hypotheses simultaneously
- "Entanglement" = tracking correlations between related belief pairs

Why the quantum metaphor is useful:
- Forces explicit representation of uncertainty across multiple states
- Prevents premature commitment to a single hypothesis before evidence is gathered
- Interference patterns model how competing evidence can suppress weak hypotheses
- Tunneling forces exploration of low-probability but high-value hypotheses

Use this module when: a problem has multiple viable interpretations and you
want to defer collapse until sufficient evidence accumulates.

Use BayesianThinkingModule instead when: you want explicit prior/likelihood
math without the quantum vocabulary overhead.
"""

import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from ..core.base import ThinkingModule, ThinkingOutput, Contradiction, BeliefState
import time


class QuantumBeliefState:
    """
    Represents a belief in quantum superposition.
    
    A quantum belief can simultaneously hold multiple contradictory states
    until "measured" (reasoned about), at which point it collapses.
    """
    
    def __init__(self, claim: str, amplitudes: Optional[np.ndarray] = None, 
                 basis_states: Optional[List[str]] = None):
        """
        Initialize quantum belief state.
        
        Args:
            claim: The belief/claim identifier
            amplitudes: Complex probability amplitudes for each basis state
            basis_states: The basis states (e.g., ["true", "false", "uncertain"])
        """
        self.claim = claim
        self.basis_states = basis_states or ["true", "false"]
        n_states = len(self.basis_states)
        
        if amplitudes is None:
            # Initialize in equal superposition
            amplitudes = np.ones(n_states, dtype=complex) / np.sqrt(n_states)
        
        self.amplitudes = amplitudes
        self.entangled_with: List[str] = []
        self.phase = 0.0
        
    def get_probabilities(self) -> Dict[str, float]:
        """Get probability distribution over basis states."""
        probs = np.abs(self.amplitudes) ** 2
        return {state: float(prob) for state, prob in zip(self.basis_states, probs)}
    
    def measure(self) -> Tuple[str, float]:
        """
        Collapse superposition to a single state.
        
        Returns:
            Tuple of (collapsed_state, confidence)
        """
        probs = np.abs(self.amplitudes) ** 2
        collapsed_idx = np.random.choice(len(self.basis_states), p=probs)
        return self.basis_states[collapsed_idx], float(probs[collapsed_idx])
    
    def apply_gate(self, gate_matrix: np.ndarray) -> None:
        """Apply a quantum gate to transform the state."""
        self.amplitudes = gate_matrix @ self.amplitudes
        # Renormalize
        norm = np.sqrt(np.sum(np.abs(self.amplitudes) ** 2))
        self.amplitudes = self.amplitudes / norm
    
    def add_phase(self, phase: float) -> None:
        """Add a phase shift to the quantum state."""
        self.phase += phase
        self.amplitudes *= np.exp(1j * phase)


class QuantumThinkingModule(ThinkingModule):
    """
    Quantum Thinking Module - explores multiple possibilities simultaneously.
    
    Key Features:
    - Superposition: Holds multiple hypotheses simultaneously
    - Entanglement: Creates correlations between related beliefs
    - Interference: Amplifies coherent beliefs, cancels contradictions
    - Tunneling: Explores low-probability but potentially correct paths
    - Decoherence: Gradual collapse to classical beliefs over time
    """
    
    def __init__(self, name: str = "QuantumThinking", config: Optional[Dict[str, Any]] = None):
        """Initialize quantum thinking module."""
        self.quantum_beliefs: Dict[str, QuantumBeliefState] = {}
        self.entanglement_map: Dict[Tuple[str, str], float] = {}
        self.coherence_time = 10  # Time before decoherence
        self.measurement_count = 0
        super().__init__(name, config)
    
    def _initialize_parameters(self) -> Dict[str, float]:
        """Initialize quantum-specific parameters."""
        return {
            "superposition_threshold": 0.3,  # Min amplitude for superposition
            "entanglement_strength": 0.5,    # Correlation strength
            "tunneling_probability": 0.1,     # Explore unlikely paths
            "decoherence_rate": 0.05,         # Rate of collapse to classical
            "interference_weight": 0.7,       # Constructive/destructive interference
            "measurement_noise": 0.02         # Quantum measurement uncertainty
        }
    
    def ingest(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        """
        Ingest input and create quantum superposition of possibilities.
        
        Args:
            input_data: Input text, claims, or data
            context: Additional context
        """
        if isinstance(input_data, str):
            # Parse input as claims
            claims = self._extract_claims(input_data)
        elif isinstance(input_data, list):
            claims = input_data
        elif isinstance(input_data, dict) and "claims" in input_data:
            claims = input_data["claims"]
        else:
            claims = [str(input_data)]
        
        # Create quantum superposition for each claim
        for claim in claims:
            if claim not in self.quantum_beliefs:
                # Initialize in superposition of true/false/uncertain
                self.quantum_beliefs[claim] = QuantumBeliefState(
                    claim=claim,
                    basis_states=["true", "false", "uncertain"]
                )
        
        # Detect and create entanglements
        if context and "relations" in context:
            for rel in context["relations"]:
                self._create_entanglement(rel["claim_a"], rel["claim_b"], rel.get("strength", 0.5))
    
    def _extract_claims(self, text: str) -> List[str]:
        """Extract claims from text (simple heuristic)."""
        # Split by sentences and filter
        import re
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if len(s.strip()) > 10]
    
    def _create_entanglement(self, claim_a: str, claim_b: str, strength: float) -> None:
        """
        Create quantum entanglement between two beliefs.
        
        When beliefs are entangled, measuring one affects the other.
        """
        if claim_a in self.quantum_beliefs and claim_b in self.quantum_beliefs:
            self.entanglement_map[(claim_a, claim_b)] = strength
            self.quantum_beliefs[claim_a].entangled_with.append(claim_b)
            self.quantum_beliefs[claim_b].entangled_with.append(claim_a)
    
    def _apply_hadamard_gate(self, belief: QuantumBeliefState) -> None:
        """
        Apply Hadamard gate to create/enhance superposition.
        
        Hadamard gate creates equal superposition from basis states.
        """
        n = len(belief.basis_states)
        if n == 2:
            H = np.array([[1, 1], [1, -1]], dtype=complex) / np.sqrt(2)
        else:
            # Generalized Hadamard for n states
            H = np.ones((n, n), dtype=complex) / np.sqrt(n)
        
        belief.apply_gate(H)
    
    def _apply_phase_gate(self, belief: QuantumBeliefState, phase: float) -> None:
        """
        Apply phase gate to modify interference patterns.
        
        Phase shifts can create constructive or destructive interference.
        """
        belief.add_phase(phase)
    
    def _apply_interference(self, belief_a: QuantumBeliefState, 
                           belief_b: QuantumBeliefState) -> None:
        """
        Apply quantum interference between two beliefs.
        
        Coherent beliefs interfere constructively (amplification).
        Contradictory beliefs interfere destructively (cancellation).
        """
        weight = self.parameters["interference_weight"]
        
        # Calculate phase difference
        phase_diff = belief_a.phase - belief_b.phase
        
        # Constructive interference if phases align
        if abs(phase_diff) < np.pi / 2:
            # Amplify both
            factor = 1.0 + weight * np.cos(phase_diff)
            belief_a.amplitudes *= factor
            belief_b.amplitudes *= factor
        else:
            # Destructive interference
            factor = 1.0 - weight * abs(np.cos(phase_diff))
            belief_a.amplitudes *= factor
            belief_b.amplitudes *= factor
        
        # Renormalize
        for belief in [belief_a, belief_b]:
            norm = np.sqrt(np.sum(np.abs(belief.amplitudes) ** 2))
            if norm > 0:
                belief.amplitudes /= norm
    
    def _quantum_tunneling(self, belief: QuantumBeliefState) -> None:
        """
        Apply quantum tunneling to explore unlikely possibilities.
        
        Tunneling allows the system to escape local minima and explore
        low-probability but potentially important states.
        """
        tunnel_prob = self.parameters["tunneling_probability"]
        
        # Add small amplitude to low-probability states
        probs = np.abs(belief.amplitudes) ** 2
        min_prob_idx = np.argmin(probs)
        
        # Tunnel some amplitude to the least likely state
        belief.amplitudes[min_prob_idx] += tunnel_prob * np.exp(1j * np.random.random() * 2 * np.pi)
        
        # Renormalize
        norm = np.sqrt(np.sum(np.abs(belief.amplitudes) ** 2))
        belief.amplitudes /= norm
    
    def _apply_decoherence(self) -> None:
        """
        Apply decoherence to gradually collapse quantum states.
        
        Over time, quantum superpositions collapse to classical states.
        """
        rate = self.parameters["decoherence_rate"]
        
        for belief in self.quantum_beliefs.values():
            probs = np.abs(belief.amplitudes) ** 2
            max_idx = np.argmax(probs)
            
            # Gradually increase dominant state, decrease others
            for i in range(len(belief.amplitudes)):
                if i == max_idx:
                    belief.amplitudes[i] *= (1.0 + rate)
                else:
                    belief.amplitudes[i] *= (1.0 - rate)
            
            # Renormalize
            norm = np.sqrt(np.sum(np.abs(belief.amplitudes) ** 2))
            belief.amplitudes /= norm
    
    def reason(self) -> ThinkingOutput:
        """
        Perform quantum reasoning through superposition, entanglement, and measurement.
        
        Returns:
            ThinkingOutput with belief updates from quantum measurement
        """
        start_time = time.time()
        
        insights = []
        belief_updates = {}
        contradictions = []
        
        # Phase 1: Apply quantum operations
        insights.append("Initiating quantum superposition analysis...")
        
        for claim, qbelief in self.quantum_beliefs.items():
            # Apply Hadamard to enhance superposition
            if np.random.random() < 0.3:
                self._apply_hadamard_gate(qbelief)
            
            # Apply random phase for interference
            phase = np.random.random() * 2 * np.pi
            self._apply_phase_gate(qbelief, phase)
            
            # Quantum tunneling for exploration
            if np.random.random() < self.parameters["tunneling_probability"]:
                self._quantum_tunneling(qbelief)
        
        # Phase 2: Apply interference between entangled beliefs
        insights.append("Applying quantum interference between entangled beliefs...")
        
        for (claim_a, claim_b), strength in self.entanglement_map.items():
            if claim_a in self.quantum_beliefs and claim_b in self.quantum_beliefs:
                self._apply_interference(
                    self.quantum_beliefs[claim_a],
                    self.quantum_beliefs[claim_b]
                )
        
        # Phase 3: Apply decoherence
        self._apply_decoherence()
        
        # Phase 4: Measure (collapse) quantum states
        insights.append("Collapsing quantum superpositions through measurement...")
        
        for claim, qbelief in self.quantum_beliefs.items():
            collapsed_state, confidence = qbelief.measure()
            
            # Add measurement noise
            noise = np.random.normal(0, self.parameters["measurement_noise"])
            confidence = np.clip(confidence + noise, 0.0, 1.0)
            
            # Convert to belief update
            if collapsed_state == "true":
                belief_updates[claim] = confidence
            elif collapsed_state == "false":
                belief_updates[claim] = 1.0 - confidence
            else:  # uncertain
                belief_updates[claim] = 0.5
            
            # Update classical belief
            self.update_belief(claim, belief_updates[claim])
            
            # Get probability distribution for insight
            probs = qbelief.get_probabilities()
            insights.append(
                f"Quantum measurement of '{claim[:50]}...': {collapsed_state} "
                f"(confidence: {confidence:.3f}, distribution: {probs})"
            )
        
        # Phase 5: Detect quantum contradictions (entangled opposite states)
        for (claim_a, claim_b), strength in self.entanglement_map.items():
            if claim_a in belief_updates and claim_b in belief_updates:
                # Check if entangled beliefs have opposite collapsed states
                if (belief_updates[claim_a] > 0 and belief_updates[claim_b] < 0) or \
                   (belief_updates[claim_a] < 0 and belief_updates[claim_b] > 0):
                    contradictions.append(Contradiction(
                        belief_a=claim_a,
                        belief_b=claim_b,
                        severity=strength * abs(belief_updates[claim_a] - belief_updates[claim_b]),
                        explanation=f"Quantum entanglement reveals contradiction (strength: {strength:.2f})"
                    ))
        
        self.measurement_count += 1
        processing_time = time.time() - start_time
        
        insights.append(f"Quantum reasoning complete. Performed {self.measurement_count} measurements.")
        insights.append(f"Active superpositions: {len(self.quantum_beliefs)}, "
                       f"Entanglements: {len(self.entanglement_map)}")
        
        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=belief_updates,
            contradictions=contradictions,
            insights=insights,
            metadata={
                "measurement_count": self.measurement_count,
                "superposition_states": len(self.quantum_beliefs),
                "entanglements": len(self.entanglement_map),
                "decoherence_applied": True,
                "quantum_parameters": self.parameters
            },
            processing_time=processing_time
        )
        
        self.history.append(result)
        return result
    
    def get_quantum_state_vector(self) -> Dict[str, np.ndarray]:
        """
        Export quantum state vectors for all beliefs.
        
        Returns:
            Dictionary mapping claims to their amplitude vectors
        """
        return {
            claim: qbelief.amplitudes.copy() 
            for claim, qbelief in self.quantum_beliefs.items()
        }
    
    def export(self) -> Dict[str, Any]:
        """Export quantum module state."""
        base_export = super().export()
        base_export.update({
            "quantum_states": {
                claim: {
                    "basis_states": qb.basis_states,
                    "probabilities": qb.get_probabilities(),
                    "entangled_with": qb.entangled_with,
                    "phase": float(qb.phase)
                }
                for claim, qb in self.quantum_beliefs.items()
            },
            "entanglement_map": {
                f"{a}|{b}": strength 
                for (a, b), strength in self.entanglement_map.items()
            },
            "measurement_count": self.measurement_count
        })
        return base_export
