"""
Data Validation - Validate data quality and schema.
"""

from enum import Enum
from dataclasses import dataclass
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime
import logging


class ValidationType(Enum):
    """Validation types."""
    SCHEMA = "schema"
    TYPE = "type"
    RANGE = "range"
    FORMAT = "format"
    UNIQUENESS = "uniqueness"
    COMPLETENESS = "completeness"


@dataclass
class ValidationRule:
    """Validation rule."""
    rule_id: str
    validation_type: ValidationType
    field: str
    condition: Dict[str, Any]
    severity: str  # error, warning, info
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'rule_id': self.rule_id,
            'validation_type': self.validation_type.value,
            'field': self.field,
            'severity': self.severity
        }


@dataclass
class ValidationReport:
    """Validation report."""
    report_id: str
    timestamp: datetime
    total_records: int
    valid_records: int
    invalid_records: int
    violations: List[Dict[str, Any]]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'report_id': self.report_id,
            'timestamp': self.timestamp.isoformat(),
            'total_records': self.total_records,
            'valid_records': self.valid_records,
            'invalid_records': self.invalid_records,
            'validation_rate': self.valid_records / max(self.total_records, 1)
        }


class DataValidation:
    """Data validation engine."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.rules: List[ValidationRule] = []
        self.logger = logging.getLogger(__name__)
    
    def add_rule(self, rule: ValidationRule):
        """Add validation rule."""
        self.rules.append(rule)
    
    def validate(
        self,
        data: List[Dict[str, Any]]
    ) -> ValidationReport:
        """Validate data against rules."""
        report_id = f"report_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        valid = 0
        invalid = 0
        violations = []
        
        for record in data:
            is_valid = self._validate_record(record, violations)
            if is_valid:
                valid += 1
            else:
                invalid += 1
        
        return ValidationReport(
            report_id=report_id,
            timestamp=datetime.now(),
            total_records=len(data),
            valid_records=valid,
            invalid_records=invalid,
            violations=violations
        )
    
    def _validate_record(
        self,
        record: Dict[str, Any],
        violations: List[Dict[str, Any]]
    ) -> bool:
        """Validate a single record."""
        is_valid = True
        
        for rule in self.rules:
            if rule.field not in record:
                violations.append({
                    'rule_id': rule.rule_id,
                    'field': rule.field,
                    'violation': 'missing_field'
                })
                is_valid = False
        
        return is_valid
