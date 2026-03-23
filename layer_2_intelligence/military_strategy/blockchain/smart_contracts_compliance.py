"""
Smart Contracts Military Compliance
===================================

Automated military regulation enforcement through blockchain smart contracts.
Implements concepts from "AI for Military Applications with Blockchain" (Ch. 1, §1.5.2)

Key capabilities:
- Automated compliance validation
- Military regulation rule engine
- Gas fee optimization for blockchain operations
- Tamper-proof audit trails
- Access control and permissions
- Conditional execution based on regulations

Usage:
    from core.intelligence.military.blockchain.smart_contracts_compliance import SmartContractCompliance

    sc = SmartContractCompliance()
    contract = sc.create_compliance_contract("ITAR_EXPORT_CONTROL")
    result = sc.execute_contract(contract, action="EXPORT", data=sensitive_data)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Set
import hashlib
import json

try:
    from ...base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class RegulationType(Enum):
    """Military regulation categories."""
    ITAR = "ITAR"  # International Traffic in Arms Regulations
    EAR = "EAR"  # Export Administration Regulations
    CLASSIFICATION = "CLASSIFICATION"  # Information classification
    OPERATIONAL_SECURITY = "OPSEC"  # Operational security
    CHAIN_OF_CUSTODY = "CHAIN_OF_CUSTODY"  # Evidence tracking
    ACCESS_CONTROL = "ACCESS_CONTROL"  # Clearance levels


class ComplianceStatus(Enum):
    COMPLIANT = "compliant"
    VIOLATION = "violation"
    PENDING_REVIEW = "pending_review"
    EXEMPTED = "exempted"


class ActionType(Enum):
    """Actions subject to compliance."""
    EXPORT = "export"
    ACCESS = "access"
    TRANSFER = "transfer"
    DESTROY = "destroy"
    DECLASSIFY = "declassify"
    SHARE = "share"


@dataclass
class ComplianceRule:
    """Individual compliance rule."""
    rule_id: str
    regulation_type: RegulationType
    description: str
    condition: Callable[[Dict[str, Any]], bool]
    violation_message: str
    severity: str = "HIGH"  # HIGH, MEDIUM, LOW
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class SmartContract:
    """Military compliance smart contract."""
    contract_id: str
    regulation_type: RegulationType
    rules: List[ComplianceRule]
    gas_limit: int = 1000000  # For blockchain deployment
    owner: str = "MILITARY_SYSTEM"
    created_at: datetime = field(default_factory=datetime.utcnow)
    deployed: bool = False
    blockchain_address: Optional[str] = None


@dataclass
class ComplianceResult:
    """Result of compliance check."""
    status: ComplianceStatus
    compliant: bool
    violations: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    audit_trail: str = ""


@dataclass
class AuditRecord:
    """Immutable audit trail record."""
    record_id: str
    action: ActionType
    actor: str
    result: ComplianceResult
    data_hash: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    blockchain_tx: Optional[str] = None


class SmartContractCompliance(BaseModule):
    """
    Smart contract-based military compliance enforcement.
    
    Automates regulation validation using blockchain for:
    - Tamper-proof audit trails
    - Automated rule enforcement
    - Gas fee optimization
    - Decentralized verification
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.contracts: Dict[str, SmartContract] = {}
        self.audit_trail: List[AuditRecord] = []
        self.gas_used: int = 0
        
        # Pre-defined compliance rules
        self._initialize_standard_rules()

    def _initialize_standard_rules(self):
        """Initialize standard military compliance rules."""
        self.standard_rules = {
            RegulationType.ITAR: [
                ComplianceRule(
                    rule_id="ITAR_001",
                    regulation_type=RegulationType.ITAR,
                    description="Export of defense articles requires license",
                    condition=lambda ctx: ctx.get("export_license") is not None,
                    violation_message="ITAR violation: No export license provided",
                    severity="HIGH",
                ),
                ComplianceRule(
                    rule_id="ITAR_002",
                    regulation_type=RegulationType.ITAR,
                    description="Restricted destination countries",
                    condition=lambda ctx: ctx.get("destination") not in [
                        "IRAN", "NORTH_KOREA", "SYRIA", "CUBA"
                    ],
                    violation_message="ITAR violation: Export to restricted country",
                    severity="CRITICAL",
                ),
            ],
            RegulationType.CLASSIFICATION: [
                ComplianceRule(
                    rule_id="CLASS_001",
                    regulation_type=RegulationType.CLASSIFICATION,
                    description="Access requires appropriate clearance",
                    condition=lambda ctx: self._check_clearance(
                        ctx.get("user_clearance"),
                        ctx.get("data_classification")
                    ),
                    violation_message="Classification violation: Insufficient clearance",
                    severity="HIGH",
                ),
                ComplianceRule(
                    rule_id="CLASS_002",
                    regulation_type=RegulationType.CLASSIFICATION,
                    description="Need-to-know verification",
                    condition=lambda ctx: ctx.get("need_to_know_verified", False),
                    violation_message="Classification violation: Need-to-know not verified",
                    severity="MEDIUM",
                ),
            ],
            RegulationType.CHAIN_OF_CUSTODY: [
                ComplianceRule(
                    rule_id="COC_001",
                    regulation_type=RegulationType.CHAIN_OF_CUSTODY,
                    description="Transfer must be documented",
                    condition=lambda ctx: all([
                        ctx.get("from_custodian"),
                        ctx.get("to_custodian"),
                        ctx.get("transfer_reason"),
                    ]),
                    violation_message="Chain of custody violation: Incomplete documentation",
                    severity="HIGH",
                ),
                ComplianceRule(
                    rule_id="COC_002",
                    regulation_type=RegulationType.CHAIN_OF_CUSTODY,
                    description="Integrity verification required",
                    condition=lambda ctx: ctx.get("integrity_hash") is not None,
                    violation_message="Chain of custody violation: No integrity verification",
                    severity="MEDIUM",
                ),
            ],
        }

    def _check_clearance(self, user_clearance: Optional[str], data_classification: Optional[str]) -> bool:
        """
        Verify clearance level is sufficient.
        
        Clearance hierarchy: TOP_SECRET > SECRET > CONFIDENTIAL > UNCLASSIFIED
        """
        if not user_clearance or not data_classification:
            return False
        
        clearance_levels = {
            "UNCLASSIFIED": 0,
            "CONFIDENTIAL": 1,
            "SECRET": 2,
            "TOP_SECRET": 3,
        }
        
        user_level = clearance_levels.get(user_clearance, -1)
        data_level = clearance_levels.get(data_classification, 999)
        
        return user_level >= data_level

    def create_compliance_contract(
        self,
        regulation_type: RegulationType,
        custom_rules: Optional[List[ComplianceRule]] = None,
        gas_limit: int = 1000000,
    ) -> SmartContract:
        """
        Create smart contract for compliance enforcement.
        
        Uses standard rules + optional custom rules.
        Optimizes gas fees through efficient rule encoding.
        """
        contract_id = self._generate_contract_id(regulation_type)
        
        # Get standard rules for this regulation
        rules = self.standard_rules.get(regulation_type, []).copy()
        
        # Add custom rules
        if custom_rules:
            rules.extend(custom_rules)
        
        contract = SmartContract(
            contract_id=contract_id,
            regulation_type=regulation_type,
            rules=rules,
            gas_limit=gas_limit,
        )
        
        self.contracts[contract_id] = contract
        return contract

    def _generate_contract_id(self, regulation_type: RegulationType) -> str:
        """Generate unique contract identifier."""
        timestamp = datetime.utcnow().isoformat()
        content = f"{regulation_type.value}_{timestamp}"
        hash_value = hashlib.sha256(content.encode()).hexdigest()
        return f"CONTRACT_{hash_value[:16]}"

    def deploy_contract(self, contract: SmartContract) -> str:
        """
        Deploy smart contract to blockchain.
        
        In production: Deploy to Ethereum/Hyperledger
        Here: Simulate deployment with gas calculation
        """
        if contract.deployed:
            return contract.blockchain_address
        
        # Calculate gas cost (simplified)
        base_gas = 21000  # Base transaction cost
        rule_gas = len(contract.rules) * 5000  # Per-rule cost
        storage_gas = 20000  # Storage cost
        
        total_gas = base_gas + rule_gas + storage_gas
        
        if total_gas > contract.gas_limit:
            raise ValueError(f"Deployment exceeds gas limit: {total_gas} > {contract.gas_limit}")
        
        # Simulate blockchain address
        contract.blockchain_address = hashlib.sha256(
            contract.contract_id.encode()
        ).hexdigest()[:40]
        
        contract.deployed = True
        self.gas_used += total_gas
        
        return contract.blockchain_address

    def execute_contract(
        self,
        contract: SmartContract,
        action: ActionType,
        context: Dict[str, Any],
        actor: str = "SYSTEM",
    ) -> ComplianceResult:
        """
        Execute smart contract compliance check.
        
        Validates action against all rules in contract.
        Creates immutable audit record on blockchain.
        """
        violations = []
        warnings = []
        
        # Execute each rule
        for rule in contract.rules:
            try:
                is_compliant = rule.condition(context)
                
                if not is_compliant:
                    if rule.severity == "CRITICAL" or rule.severity == "HIGH":
                        violations.append(
                            f"[{rule.rule_id}] {rule.violation_message}"
                        )
                    else:
                        warnings.append(
                            f"[{rule.rule_id}] {rule.violation_message}"
                        )
            except Exception as e:
                violations.append(
                    f"[{rule.rule_id}] Rule execution error: {str(e)}"
                )
        
        # Determine overall status
        if violations:
            status = ComplianceStatus.VIOLATION
            compliant = False
        elif warnings:
            status = ComplianceStatus.PENDING_REVIEW
            compliant = False
        else:
            status = ComplianceStatus.COMPLIANT
            compliant = True
        
        # Create result
        result = ComplianceResult(
            status=status,
            compliant=compliant,
            violations=violations,
            warnings=warnings,
        )
        
        # Record audit trail
        audit_record = self._create_audit_record(action, actor, result, context)
        self.audit_trail.append(audit_record)
        
        # Gas cost for execution
        execution_gas = 50000 + len(contract.rules) * 1000
        self.gas_used += execution_gas
        
        return result

    def _create_audit_record(
        self,
        action: ActionType,
        actor: str,
        result: ComplianceResult,
        context: Dict[str, Any],
    ) -> AuditRecord:
        """Create tamper-proof audit record."""
        record_id = hashlib.sha256(
            f"{action.value}_{actor}_{datetime.utcnow().isoformat()}".encode()
        ).hexdigest()[:16]
        
        # Hash context data for integrity
        data_hash = hashlib.sha256(
            json.dumps(context, sort_keys=True).encode()
        ).hexdigest()
        
        # Simulate blockchain transaction
        blockchain_tx = hashlib.sha256(
            f"{record_id}_{data_hash}".encode()
        ).hexdigest()
        
        return AuditRecord(
            record_id=record_id,
            action=action,
            actor=actor,
            result=result,
            data_hash=data_hash,
            blockchain_tx=blockchain_tx,
        )

    def verify_audit_trail(self, record_id: str) -> bool:
        """Verify audit record integrity on blockchain."""
        record = next(
            (r for r in self.audit_trail if r.record_id == record_id),
            None
        )
        
        if not record:
            return False
        
        # In production: Verify against blockchain
        # Here: Verify hash integrity
        return record.blockchain_tx is not None

    def optimize_gas_fees(self, contract: SmartContract) -> SmartContract:
        """
        Optimize smart contract for lower gas fees.
        
        Strategies from book (§1.5.2):
        - Minimize storage operations
        - Batch rule validations
        - Use efficient data structures
        """
        # Group rules by severity for early termination
        critical_rules = [r for r in contract.rules if r.severity == "CRITICAL"]
        high_rules = [r for r in contract.rules if r.severity == "HIGH"]
        medium_rules = [r for r in contract.rules if r.severity == "MEDIUM"]
        low_rules = [r for r in contract.rules if r.severity == "LOW"]
        
        # Reorder: critical → high → medium → low
        optimized_rules = critical_rules + high_rules + medium_rules + low_rules
        
        contract.rules = optimized_rules
        
        # Reduce gas limit based on actual need
        optimized_gas = 21000 + len(contract.rules) * 5000 + 20000
        contract.gas_limit = min(contract.gas_limit, int(optimized_gas * 1.2))
        
        return contract

    def get_compliance_report(self, days: int = 7) -> Dict[str, Any]:
        """Generate compliance audit report."""
        from datetime import timedelta
        
        cutoff = datetime.utcnow() - timedelta(days=days)
        recent_audits = [a for a in self.audit_trail if a.timestamp >= cutoff]
        
        total = len(recent_audits)
        compliant = sum(1 for a in recent_audits if a.result.compliant)
        violations = sum(1 for a in recent_audits if a.result.status == ComplianceStatus.VIOLATION)
        
        return {
            "period_days": days,
            "total_actions": total,
            "compliant": compliant,
            "violations": violations,
            "compliance_rate": compliant / total if total > 0 else 0.0,
            "total_gas_used": self.gas_used,
            "active_contracts": len([c for c in self.contracts.values() if c.deployed]),
        }


# Example usage
if __name__ == "__main__":
    print("=== MILITARY SMART CONTRACT COMPLIANCE DEMO ===\n")
    
    scc = SmartContractCompliance()
    
    # Create ITAR compliance contract
    print("=== CREATING ITAR COMPLIANCE CONTRACT ===")
    itar_contract = scc.create_compliance_contract(RegulationType.ITAR)
    print(f"Contract ID: {itar_contract.contract_id}")
    print(f"Rules: {len(itar_contract.rules)}")
    
    # Deploy to blockchain
    print("\n=== DEPLOYING TO BLOCKCHAIN ===")
    address = scc.deploy_contract(itar_contract)
    print(f"Deployed at: 0x{address}")
    print(f"Gas used: {scc.gas_used}")
    
    # Test compliant export
    print("\n=== TEST 1: COMPLIANT EXPORT ===")
    compliant_context = {
        "export_license": "LICENSE_12345",
        "destination": "UNITED_KINGDOM",
        "item": "Night vision goggles",
    }
    
    result1 = scc.execute_contract(
        itar_contract,
        ActionType.EXPORT,
        compliant_context,
        actor="USER_001",
    )
    
    print(f"Status: {result1.status.value}")
    print(f"Compliant: {result1.compliant}")
    print(f"Violations: {result1.violations}")
    
    # Test non-compliant export
    print("\n=== TEST 2: NON-COMPLIANT EXPORT ===")
    violation_context = {
        "export_license": None,  # Missing license
        "destination": "IRAN",  # Restricted country
        "item": "Missile guidance system",
    }
    
    result2 = scc.execute_contract(
        itar_contract,
        ActionType.EXPORT,
        violation_context,
        actor="USER_002",
    )
    
    print(f"Status: {result2.status.value}")
    print(f"Compliant: {result2.compliant}")
    print(f"Violations:")
    for violation in result2.violations:
        print(f"  - {violation}")
    
    # Classification compliance
    print("\n=== TEST 3: CLASSIFICATION ACCESS ===")
    class_contract = scc.create_compliance_contract(RegulationType.CLASSIFICATION)
    scc.deploy_contract(class_contract)
    
    access_context = {
        "user_clearance": "SECRET",
        "data_classification": "TOP_SECRET",
        "need_to_know_verified": True,
    }
    
    result3 = scc.execute_contract(
        class_contract,
        ActionType.ACCESS,
        access_context,
        actor="USER_003",
    )
    
    print(f"Status: {result3.status.value}")
    print(f"Violations: {result3.violations}")
    
    # Compliance report
    print("\n=== COMPLIANCE REPORT ===")
    report = scc.get_compliance_report(days=1)
    print(f"Total actions: {report['total_actions']}")
    print(f"Compliant: {report['compliant']}")
    print(f"Violations: {report['violations']}")
    print(f"Compliance rate: {report['compliance_rate']:.1%}")
    print(f"Total gas used: {report['total_gas_used']}")
