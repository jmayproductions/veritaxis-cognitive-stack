"""
Circuit Complexity
==================

Boolean circuits and circuit complexity.
"""

from typing import Dict, List, Set, Optional, Callable, Any
from dataclasses import dataclass, field
from enum import Enum
import uuid


class GateType(Enum):
    """Boolean gate types"""
    AND = "AND"
    OR = "OR"
    NOT = "NOT"
    NAND = "NAND"
    NOR = "NOR"


@dataclass
class BooleanGate:
    """
    Boolean gate
    
    Computes Boolean function
    """
    
    gate_id: str
    gate_type: GateType
    
    # Input wires
    inputs: List[str] = field(default_factory=list)
    
    # Output wire
    output: str = ""
    
    def __post_init__(self):
        if not self.gate_id:
            self.gate_id = f"gate_{uuid.uuid4().hex[:8]}"
    
    def evaluate(self, values: Dict[str, bool]) -> bool:
        """
        Evaluate gate on input values
        """
        if self.gate_type == GateType.NOT:
            return not values.get(self.inputs[0], False)
        elif self.gate_type == GateType.AND:
            return all(values.get(inp, False) for inp in self.inputs)
        elif self.gate_type == GateType.OR:
            return any(values.get(inp, False) for inp in self.inputs)
        elif self.gate_type == GateType.NAND:
            return not all(values.get(inp, False) for inp in self.inputs)
        elif self.gate_type == GateType.NOR:
            return not any(values.get(inp, False) for inp in self.inputs)
        return False


@dataclass
class BooleanCircuit:
    """
    Boolean circuit
    
    Directed acyclic graph of gates
    """
    
    circuit_id: str
    
    # Gates in circuit
    gates: List[BooleanGate] = field(default_factory=list)
    
    # Input variables
    inputs: List[str] = field(default_factory=list)
    
    # Output wires
    outputs: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.circuit_id:
            self.circuit_id = f"circuit_{uuid.uuid4().hex[:8]}"
    
    def add_gate(self, gate: BooleanGate):
        """Add gate to circuit"""
        self.gates.append(gate)
    
    def size(self) -> int:
        """
        Circuit size: number of gates
        """
        return len(self.gates)
    
    def depth(self) -> int:
        """
        Circuit depth: longest path from input to output
        """
        # Simplified computation
        return 0
    
    def evaluate(self, input_values: Dict[str, bool]) -> Dict[str, bool]:
        """
        Evaluate circuit on inputs
        """
        wire_values = input_values.copy()
        
        for gate in self.gates:
            output = gate.evaluate(wire_values)
            wire_values[gate.output] = output
        
        return {out: wire_values.get(out, False) for out in self.outputs}


@dataclass
class CircuitFamily:
    """
    Circuit family {C_n}
    
    One circuit for each input length n
    """
    
    family_id: str
    
    # Circuits indexed by input size
    circuits: Dict[int, BooleanCircuit] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.family_id:
            self.family_id = f"family_{uuid.uuid4().hex[:8]}"
    
    def add_circuit(self, n: int, circuit: BooleanCircuit):
        """Add circuit for input size n"""
        self.circuits[n] = circuit
    
    def get_circuit(self, n: int) -> Optional[BooleanCircuit]:
        """Get circuit for input size n"""
        return self.circuits.get(n)
    
    def size_bound(self, n: int) -> str:
        """
        Size as function of n
        """
        return f"s(n) gates"
    
    def depth_bound(self, n: int) -> str:
        """
        Depth as function of n
        """
        return f"d(n) depth"


@dataclass
class CircuitComplexity:
    """
    Circuit complexity measures
    """
    
    cc_id: str
    
    def __post_init__(self):
        if not self.cc_id:
            self.cc_id = f"circuit_complexity_{uuid.uuid4().hex[:8]}"
    
    def size_complexity(self) -> str:
        """
        Minimum circuit size
        
        C(f) = min size of circuit computing f
        """
        return "Circuit size complexity"
    
    def depth_complexity(self) -> str:
        """
        Minimum circuit depth
        
        Parallel time complexity
        """
        return "Circuit depth = parallel time"
    
    def nc_class(self) -> str:
        """
        NC (Nick's Class)
        
        Polylog depth, polynomial size
        """
        return "NC = O(log^k n) depth, poly size"
    
    def ac_class(self) -> str:
        """
        AC (constant-depth, unbounded fan-in)
        """
        return "AC = O(1) depth, unbounded fan-in"


@dataclass
class CircuitDepth:
    """
    Circuit depth and parallel complexity
    """
    
    depth_id: str
    
    def __post_init__(self):
        if not self.depth_id:
            self.depth_id = f"depth_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        Depth = longest path in circuit
        """
        return "Depth = max path length"
    
    def parallel_interpretation(self) -> str:
        """
        Depth corresponds to parallel time
        """
        return "Depth = parallel time complexity"


@dataclass
class UniformCircuits:
    """
    Uniform circuit families
    
    Circuit structure computable from n
    """
    
    uniform_id: str
    
    def __post_init__(self):
        if not self.uniform_id:
            self.uniform_id = f"uniform_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        Uniform: circuit C_n constructible from n
        
        Usually in logarithmic space
        """
        return "Circuit description efficiently computable"
    
    def p_uniform(self) -> str:
        """
        P-uniform: constructible in polynomial time
        """
        return "P-uniform circuits capture P"
    
    def logspace_uniform(self) -> str:
        """
        Logspace-uniform: constructible in log space
        """
        return "Common uniformity condition"


@dataclass
class NonUniformComplexity:
    """
    Non-uniform complexity
    
    Circuit families without uniformity constraint
    """
    
    nu_id: str
    
    def __post_init__(self):
        if not self.nu_id:
            self.nu_id = f"nonuniform_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        Non-uniform: circuit for each size independently
        
        No requirement on how circuits related
        """
        return "Arbitrary circuit family"
    
    def p_poly(self) -> str:
        """
        P/poly: polynomial-size circuits
        
        Non-uniform analog of P
        """
        return "P/poly = poly-size circuit families"
    
    def advice(self) -> str:
        """
        P/poly = problems solvable with polynomial advice
        """
        return "Polynomial-size advice string per input length"


__all__ = [
    'BooleanCircuit',
    'CircuitFamily',
    'CircuitComplexity',
    'CircuitDepth',
    'UniformCircuits',
    'NonUniformComplexity',
]
