"""
Quantum Thinking Module — simulated quantum cognitive processing.
Ported from Parmenion/Agents/thinking_module/thinking_types/quantum_thinking.py
"""

import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from ..base import ThinkingModule, ThinkingOutput, Contradiction, BeliefState
import time
import re


class QuantumBeliefState:
    def __init__(self, claim: str, amplitudes: Optional[np.ndarray] = None,
                 basis_states: Optional[List[str]] = None):
        self.claim = claim
        self.basis_states = basis_states or ["true", "false"]
        n = len(self.basis_states)
        self.amplitudes = amplitudes if amplitudes is not None else (
            np.ones(n, dtype=complex) / np.sqrt(n)
        )
        self.entangled_with: List[str] = []
        self.phase = 0.0

    def get_probabilities(self) -> Dict[str, float]:
        probs = np.abs(self.amplitudes) ** 2
        return {state: float(p) for state, p in zip(self.basis_states, probs)}

    def measure(self) -> Tuple[str, float]:
        probs = np.abs(self.amplitudes) ** 2
        idx = np.random.choice(len(self.basis_states), p=probs)
        return self.basis_states[idx], float(probs[idx])

    def apply_gate(self, gate: np.ndarray) -> None:
        self.amplitudes = gate @ self.amplitudes
        norm = np.sqrt(np.sum(np.abs(self.amplitudes) ** 2))
        self.amplitudes = self.amplitudes / norm

    def add_phase(self, phase: float) -> None:
        self.phase += phase
        self.amplitudes *= np.exp(1j * phase)


class QuantumThinkingModule(ThinkingModule):
    def __init__(self, name: str = "QuantumThinking", config: Optional[Dict[str, Any]] = None):
        self.quantum_beliefs: Dict[str, QuantumBeliefState] = {}
        self.entanglement_map: Dict[Tuple[str, str], float] = {}
        self.coherence_time = 10
        self.measurement_count = 0
        super().__init__(name, config)

    def _initialize_parameters(self) -> Dict[str, float]:
        return {
            "superposition_threshold": 0.3,
            "entanglement_strength": 0.5,
            "tunneling_probability": 0.1,
            "decoherence_rate": 0.05,
            "interference_weight": 0.7,
            "measurement_noise": 0.02,
        }

    def ingest(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        if isinstance(input_data, str):
            claims = self._extract_claims(input_data)
        elif isinstance(input_data, list):
            claims = input_data
        elif isinstance(input_data, dict) and "claims" in input_data:
            claims = input_data["claims"]
        else:
            claims = [str(input_data)]

        for claim in claims:
            if claim not in self.quantum_beliefs:
                self.quantum_beliefs[claim] = QuantumBeliefState(
                    claim=claim,
                    basis_states=["true", "false", "uncertain"],
                )

        if context and "relations" in context:
            for rel in context["relations"]:
                self._create_entanglement(rel["claim_a"], rel["claim_b"], rel.get("strength", 0.5))

    def _extract_claims(self, text: str) -> List[str]:
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if len(s.strip()) > 10]

    def _create_entanglement(self, claim_a: str, claim_b: str, strength: float) -> None:
        if claim_a in self.quantum_beliefs and claim_b in self.quantum_beliefs:
            self.entanglement_map[(claim_a, claim_b)] = strength
            self.quantum_beliefs[claim_a].entangled_with.append(claim_b)
            self.quantum_beliefs[claim_b].entangled_with.append(claim_a)

    def _apply_hadamard_gate(self, belief: QuantumBeliefState) -> None:
        n = len(belief.basis_states)
        H = np.array([[1, 1], [1, -1]], dtype=complex) / np.sqrt(2) if n == 2 else (
            np.ones((n, n), dtype=complex) / np.sqrt(n)
        )
        belief.apply_gate(H)

    def _apply_phase_gate(self, belief: QuantumBeliefState, phase: float) -> None:
        belief.add_phase(phase)

    def _apply_interference(self, ba: QuantumBeliefState, bb: QuantumBeliefState) -> None:
        weight = self.parameters["interference_weight"]
        phase_diff = ba.phase - bb.phase
        if abs(phase_diff) < np.pi / 2:
            factor = 1.0 + weight * np.cos(phase_diff)
        else:
            factor = 1.0 - weight * abs(np.cos(phase_diff))
        ba.amplitudes *= factor
        bb.amplitudes *= factor
        for b in (ba, bb):
            norm = np.sqrt(np.sum(np.abs(b.amplitudes) ** 2))
            if norm > 0:
                b.amplitudes /= norm

    def _quantum_tunneling(self, belief: QuantumBeliefState) -> None:
        tp = self.parameters["tunneling_probability"]
        probs = np.abs(belief.amplitudes) ** 2
        idx = int(np.argmin(probs))
        belief.amplitudes[idx] += tp * np.exp(1j * np.random.random() * 2 * np.pi)
        norm = np.sqrt(np.sum(np.abs(belief.amplitudes) ** 2))
        belief.amplitudes /= norm

    def _apply_decoherence(self) -> None:
        rate = self.parameters["decoherence_rate"]
        for belief in self.quantum_beliefs.values():
            probs = np.abs(belief.amplitudes) ** 2
            max_idx = int(np.argmax(probs))
            for i in range(len(belief.amplitudes)):
                belief.amplitudes[i] *= (1.0 + rate) if i == max_idx else (1.0 - rate)
            norm = np.sqrt(np.sum(np.abs(belief.amplitudes) ** 2))
            belief.amplitudes /= norm

    def reason(self) -> ThinkingOutput:
        start_time = time.time()
        insights, belief_updates, contradictions = [], {}, []

        insights.append("Initiating quantum superposition analysis...")

        for claim, qb in self.quantum_beliefs.items():
            if np.random.random() < 0.3:
                self._apply_hadamard_gate(qb)
            self._apply_phase_gate(qb, np.random.random() * 2 * np.pi)
            if np.random.random() < self.parameters["tunneling_probability"]:
                self._quantum_tunneling(qb)

        insights.append("Applying quantum interference between entangled beliefs...")
        for (ca, cb), strength in self.entanglement_map.items():
            if ca in self.quantum_beliefs and cb in self.quantum_beliefs:
                self._apply_interference(self.quantum_beliefs[ca], self.quantum_beliefs[cb])

        self._apply_decoherence()
        insights.append("Collapsing quantum superpositions through measurement...")

        for claim, qb in self.quantum_beliefs.items():
            collapsed_state, confidence = qb.measure()
            noise = np.random.normal(0, self.parameters["measurement_noise"])
            confidence = float(np.clip(confidence + noise, 0.0, 1.0))

            if collapsed_state == "true":
                belief_updates[claim] = confidence
            elif collapsed_state == "false":
                belief_updates[claim] = -confidence
            else:
                belief_updates[claim] = 0.0

            self.update_belief(claim, belief_updates[claim])
            insights.append(
                f"Quantum measurement of '{claim[:50]}': {collapsed_state} "
                f"(confidence: {confidence:.3f})"
            )

        for (ca, cb), strength in self.entanglement_map.items():
            if ca in belief_updates and cb in belief_updates:
                if (belief_updates[ca] > 0 and belief_updates[cb] < 0) or \
                   (belief_updates[ca] < 0 and belief_updates[cb] > 0):
                    contradictions.append(Contradiction(
                        belief_a=ca,
                        belief_b=cb,
                        severity=strength * abs(belief_updates[ca] - belief_updates[cb]),
                        explanation=f"Quantum entanglement contradiction (strength: {strength:.2f})",
                    ))

        self.measurement_count += 1
        insights.append(f"Quantum reasoning complete. Measurements: {self.measurement_count}")

        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=belief_updates,
            contradictions=contradictions,
            insights=insights,
            metadata={
                "measurement_count": self.measurement_count,
                "superposition_states": len(self.quantum_beliefs),
                "entanglements": len(self.entanglement_map),
            },
            processing_time=time.time() - start_time,
        )
        self.history.append(result)
        return result

    def export(self) -> Dict[str, Any]:
        base = super().export()
        base.update({
            "quantum_states": {
                claim: {
                    "basis_states": qb.basis_states,
                    "probabilities": qb.get_probabilities(),
                    "entangled_with": qb.entangled_with,
                    "phase": float(qb.phase),
                }
                for claim, qb in self.quantum_beliefs.items()
            },
            "entanglement_map": {f"{a}|{b}": s for (a, b), s in self.entanglement_map.items()},
            "measurement_count": self.measurement_count,
        })
        return base
