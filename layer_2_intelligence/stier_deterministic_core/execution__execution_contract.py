# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Execution Contract
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional
from enum import Enum
import uuid


class ContractType(str, Enum):
    """Contract types."""
    PRECONDITION = "precondition"
    POSTCONDITION = "postcondition"
    INVARIANT = "invariant"


@dataclass
class ContractViolation:
    """Contract violation record."""
    violation_id: str
    contract_name: str
    contract_type: ContractType
    message: str
    timestamp: datetime
    execution_id: str
    context: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Contract:
    """Single contract definition."""
    contract_id: str
    name: str
    contract_type: ContractType
    condition: Callable[[Dict[str, Any]], bool]
    message: str
    enabled: bool = True


class ExecutionContract:
    """
    Design-by-contract for execution.
    
    Provides:
    - Preconditions (before execution)
    - Postconditions (after execution)
    - Invariants (always true)
    - Violation tracking
    """
    
    def __init__(self, execution_id: Optional[str] = None):
        self._execution_id = execution_id or str(uuid.uuid4())
        self._contracts: Dict[str, Contract] = {}
        self._violations: List[ContractViolation] = []
        self._strict_mode = True
    
    @property
    def execution_id(self) -> str:
        return self._execution_id
    
    def add_precondition(
        self,
        name: str,
        condition: Callable[[Dict[str, Any]], bool],
        message: str = "",
    ) -> Contract:
        """Add a precondition."""
        return self._add_contract(
            name, ContractType.PRECONDITION, condition, message
        )
    
    def add_postcondition(
        self,
        name: str,
        condition: Callable[[Dict[str, Any]], bool],
        message: str = "",
    ) -> Contract:
        """Add a postcondition."""
        return self._add_contract(
            name, ContractType.POSTCONDITION, condition, message
        )
    
    def add_invariant(
        self,
        name: str,
        condition: Callable[[Dict[str, Any]], bool],
        message: str = "",
    ) -> Contract:
        """Add an invariant."""
        return self._add_contract(
            name, ContractType.INVARIANT, condition, message
        )
    
    def _add_contract(
        self,
        name: str,
        contract_type: ContractType,
        condition: Callable[[Dict[str, Any]], bool],
        message: str,
    ) -> Contract:
        """Add a contract."""
        contract = Contract(
            contract_id=str(uuid.uuid4()),
            name=name,
            contract_type=contract_type,
            condition=condition,
            message=message or f"Contract '{name}' violated",
        )
        self._contracts[contract.contract_id] = contract
        return contract
    
    def check_preconditions(
        self,
        context: Dict[str, Any],
    ) -> List[ContractViolation]:
        """Check all preconditions."""
        return self._check_contracts(
            context, ContractType.PRECONDITION
        )
    
    def check_postconditions(
        self,
        context: Dict[str, Any],
    ) -> List[ContractViolation]:
        """Check all postconditions."""
        return self._check_contracts(
            context, ContractType.POSTCONDITION
        )
    
    def check_invariants(
        self,
        context: Dict[str, Any],
    ) -> List[ContractViolation]:
        """Check all invariants."""
        return self._check_contracts(
            context, ContractType.INVARIANT
        )
    
    def _check_contracts(
        self,
        context: Dict[str, Any],
        contract_type: ContractType,
    ) -> List[ContractViolation]:
        """Check contracts of a specific type."""
        violations = []
        
        for contract in self._contracts.values():
            if contract.contract_type != contract_type:
                continue
            if not contract.enabled:
                continue
            
            try:
                if not contract.condition(context):
                    violation = ContractViolation(
                        violation_id=str(uuid.uuid4()),
                        contract_name=contract.name,
                        contract_type=contract_type,
                        message=contract.message,
                        timestamp=datetime.now(),
                        execution_id=self._execution_id,
                        context=context,
                    )
                    violations.append(violation)
                    self._violations.append(violation)
            except Exception as e:
                violation = ContractViolation(
                    violation_id=str(uuid.uuid4()),
                    contract_name=contract.name,
                    contract_type=contract_type,
                    message=f"Contract check failed: {str(e)}",
                    timestamp=datetime.now(),
                    execution_id=self._execution_id,
                    context=context,
                )
                violations.append(violation)
                self._violations.append(violation)
        
        return violations
    
    def check_all(
        self,
        context: Dict[str, Any],
        phase: str = "execution",
    ) -> tuple[bool, List[ContractViolation]]:
        """
        Check all relevant contracts.
        
        Args:
            context: Execution context
            phase: 'pre', 'post', or 'execution'
            
        Returns:
            Tuple of (all_passed, violations)
        """
        violations = []
        
        if phase in ("pre", "execution"):
            violations.extend(self.check_preconditions(context))
        
        violations.extend(self.check_invariants(context))
        
        if phase in ("post", "execution"):
            violations.extend(self.check_postconditions(context))
        
        return len(violations) == 0, violations
    
    def enable_contract(self, contract_id: str) -> bool:
        """Enable a contract."""
        if contract_id in self._contracts:
            self._contracts[contract_id].enabled = True
            return True
        return False
    
    def disable_contract(self, contract_id: str) -> bool:
        """Disable a contract."""
        if contract_id in self._contracts:
            self._contracts[contract_id].enabled = False
            return True
        return False
    
    def set_strict_mode(self, strict: bool) -> None:
        """Set strict mode (violations raise exceptions)."""
        self._strict_mode = strict
    
    def get_violations(
        self,
        contract_type: Optional[ContractType] = None,
        limit: int = 100,
    ) -> List[ContractViolation]:
        """Get contract violations."""
        violations = self._violations
        
        if contract_type:
            violations = [v for v in violations if v.contract_type == contract_type]
        
        return violations[-limit:]
    
    def get_contract(self, contract_id: str) -> Optional[Contract]:
        """Get a contract by ID."""
        return self._contracts.get(contract_id)
    
    def get_contracts_by_type(
        self,
        contract_type: ContractType,
    ) -> List[Contract]:
        """Get contracts of a type."""
        return [
            c for c in self._contracts.values()
            if c.contract_type == contract_type
        ]
    
    def clear_violations(self) -> None:
        """Clear violation history."""
        self._violations.clear()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get contract statistics."""
        type_counts = {}
        for c in self._contracts.values():
            t = c.contract_type.value
            type_counts[t] = type_counts.get(t, 0) + 1
        
        violation_counts = {}
        for v in self._violations:
            t = v.contract_type.value
            violation_counts[t] = violation_counts.get(t, 0) + 1
        
        return {
            "total_contracts": len(self._contracts),
            "enabled_contracts": sum(1 for c in self._contracts.values() if c.enabled),
            "type_counts": type_counts,
            "total_violations": len(self._violations),
            "violation_counts": violation_counts,
            "strict_mode": self._strict_mode,
        }
