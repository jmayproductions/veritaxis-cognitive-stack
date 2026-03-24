"""
Contract Ledger (PROMPT 6).
Storage and versioning for system contracts.
"""

import json
from pathlib import Path
from typing import List, Optional, Dict
from datetime import datetime

from contract import SystemContract, ContractMetadata


class ContractLedger:
    """
    Persistent storage for system contracts with versioning.
    
    Contracts are immutable once compiled.
    New compilations create new versions.
    """
    
    def __init__(self, ledger_path: Path = Path("contract_ledger.json")):
        """
        Initialize ledger.
        
        Args:
            ledger_path: Path to ledger file
        """
        self.ledger_path = ledger_path
        self.contracts: List[SystemContract] = []
        
        if self.ledger_path.exists():
            self.load()
    
    def add_contract(self, contract: SystemContract):
        """
        Add contract to ledger.
        
        Args:
            contract: Contract to add
        """
        self.contracts.append(contract)
        self.save()
    
    def get_contract(self, contract_id: str) -> Optional[SystemContract]:
        """
        Retrieve contract by ID.
        
        Args:
            contract_id: Contract ID
        
        Returns:
            Contract or None if not found
        """
        for contract in self.contracts:
            if contract.contract_id == contract_id:
                return contract
        return None
    
    def get_latest(self) -> Optional[SystemContract]:
        """
        Get most recently compiled contract.
        
        Returns:
            Latest contract or None if ledger empty
        """
        if not self.contracts:
            return None
        
        # Sort by compilation date
        sorted_contracts = sorted(
            self.contracts,
            key=lambda c: c.metadata.last_compiled_date,
            reverse=True
        )
        return sorted_contracts[0]
    
    def get_by_version(self, version: str) -> Optional[SystemContract]:
        """
        Get contract by system version.
        
        Args:
            version: Version string (e.g., "1.0.0")
        
        Returns:
            Contract or None if not found
        """
        for contract in self.contracts:
            if contract.metadata.version == version:
                return contract
        return None
    
    def list_versions(self) -> List[Dict]:
        """
        List all contract versions in ledger.
        
        Returns:
            List of dicts with version metadata
        """
        return [
            {
                'contract_id': c.contract_id,
                'version': c.metadata.version,
                'system_name': c.metadata.system_name,
                'compiled_date': c.metadata.last_compiled_date,
                'assumptions': len(c.assumptions),
                'logic_blocks': len(c.logic_blocks),
                'failures': len(c.failure_policies),
                'degraded_modes': len(c.degraded_modes)
            }
            for c in self.contracts
        ]
    
    def save(self):
        """Save ledger to disk."""
        data = {
            'contracts': [c.to_dict() for c in self.contracts]
        }
        
        self.ledger_path.parent.mkdir(parents=True, exist_ok=True)
        self.ledger_path.write_text(json.dumps(data, indent=2))
    
    def load(self):
        """Load ledger from disk."""
        if not self.ledger_path.exists():
            return
        
        data = json.loads(self.ledger_path.read_text())
        self.contracts = []
        
        for contract_dict in data.get('contracts', []):
            # Reconstruct contract from dict
            contract = self._dict_to_contract(contract_dict)
            self.contracts.append(contract)
    
    def _dict_to_contract(self, data: Dict) -> SystemContract:
        """Convert dictionary to SystemContract object."""
        from contract import (
            ContractAssumption,
            ContractInput,
            ContractLogicBlock,
            ContractFailurePolicy,
            ContractDegradedMode,
            ContractTelemetrySignal,
            ContractTelemetryEvent,
            ContractTelemetryMetric
        )
        
        # Reconstruct metadata
        metadata = ContractMetadata(
            system_name=data['metadata']['system_name'],
            version=data['metadata']['version'],
            purpose=data['metadata']['purpose'],
            owner=data['metadata']['owner'],
            last_compiled_date=data['metadata']['last_compiled_date']
        )
        
        # Reconstruct assumptions
        assumptions = [
            ContractAssumption(**a)
            for a in data.get('assumptions', [])
        ]
        
        # Reconstruct inputs
        inputs = [
            ContractInput(**i)
            for i in data.get('inputs', [])
        ]
        
        # Reconstruct logic blocks
        logic_blocks = [
            ContractLogicBlock(**lb)
            for lb in data.get('logic_blocks', [])
        ]
        
        # Reconstruct failure policies
        failure_policies = [
            ContractFailurePolicy(**fp)
            for fp in data.get('failure_policies', [])
        ]
        
        # Reconstruct degraded modes
        degraded_modes = [
            ContractDegradedMode(**dm)
            for dm in data.get('degraded_modes', [])
        ]
        
        # Reconstruct telemetry
        telemetry_signals = [
            ContractTelemetrySignal(**ts)
            for ts in data.get('telemetry_signals', [])
        ]
        
        telemetry_events = [
            ContractTelemetryEvent(**te)
            for te in data.get('telemetry_events', [])
        ]
        
        telemetry_metrics = [
            ContractTelemetryMetric(**tm)
            for tm in data.get('telemetry_metrics', [])
        ]
        
        return SystemContract(
            contract_id=data['contract_id'],
            metadata=metadata,
            assumptions=assumptions,
            inputs=inputs,
            logic_blocks=logic_blocks,
            failure_policies=failure_policies,
            degraded_modes=degraded_modes,
            telemetry_signals=telemetry_signals,
            telemetry_events=telemetry_events,
            telemetry_metrics=telemetry_metrics
        )
    
    def compare_versions(self, version1: str, version2: str) -> Dict:
        """
        Compare two contract versions.
        
        Args:
            version1: First version
            version2: Second version
        
        Returns:
            Dict with differences
        """
        c1 = self.get_by_version(version1)
        c2 = self.get_by_version(version2)
        
        if not c1 or not c2:
            return {'error': 'One or both versions not found'}
        
        return {
            'assumptions_added': len(c2.assumptions) - len(c1.assumptions),
            'logic_blocks_added': len(c2.logic_blocks) - len(c1.logic_blocks),
            'failures_added': len(c2.failure_policies) - len(c1.failure_policies),
            'degraded_modes_added': len(c2.degraded_modes) - len(c1.degraded_modes),
            'telemetry_signals_added': len(c2.telemetry_signals) - len(c1.telemetry_signals)
        }
