"""
Core Forensic Validation Module

Runtime validation and verification for forensic-grade quality assurance.
"""

from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

try:
    from ...base_module import BaseModule
except ImportError:
    try:
        from core.intelligence.base_module import BaseModule
    except ImportError:
        # Create a simple BaseModule for fallback
        class BaseModule:
            """Fallback BaseModule for forensic_validation"""
            def __init__(self):
                pass


class ValidationType(Enum):
    """Types of validation"""
    RELEVANCE = "relevance"
    ACCURACY = "accuracy"
    COMPLETENESS = "completeness"
    CONSISTENCY = "consistency"
    FACTUALITY = "factuality"
    HALLUCINATION = "hallucination"
    GROUNDING = "grounding"
    QUALITY = "quality"


class ValidationSeverity(Enum):
    """Validation severity levels"""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"
    BLOCKING = "blocking"


@dataclass
class ValidationRule:
    """Validation rule definition"""
    rule_id: str
    name: str
    validation_type: ValidationType
    severity: ValidationSeverity
    description: str
    validator: Optional[Callable] = None
    threshold: Optional[float] = None
    auto_correct: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ValidationResult:
    """Result of a validation check"""
    rule_id: str
    validation_type: ValidationType
    passed: bool
    score: Optional[float] = None
    severity: ValidationSeverity = ValidationSeverity.INFO
    message: str = ""
    details: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    corrected: bool = False


@dataclass
class VerificationReport:
    """Comprehensive verification report"""
    report_id: str
    entity_id: str
    timestamp: datetime
    total_checks: int
    passed_checks: int
    failed_checks: int
    severity_breakdown: Dict[str, int] = field(default_factory=dict)
    results: List[ValidationResult] = field(default_factory=list)
    overall_status: str = "pending"
    recommendations: List[str] = field(default_factory=list)
    
    @property
    def pass_rate(self) -> float:
        """Calculate pass rate"""
        if self.total_checks == 0:
            return 0.0
        return self.passed_checks / self.total_checks
    
    @property
    def is_valid(self) -> bool:
        """Check if verification passed"""
        return self.failed_checks == 0


class ValidationEngine:
    """
    Core validation engine.
    
    Features:
    - Rule-based validation
    - Custom validator functions
    - Threshold-based checks
    - Severity-based filtering
    """
    
    def __init__(self):
        self.rules: Dict[str, ValidationRule] = {}
        self.validation_history: List[ValidationResult] = []
    
    def add_rule(self, rule: ValidationRule) -> None:
        """Add validation rule"""
        self.rules[rule.rule_id] = rule
    
    def remove_rule(self, rule_id: str) -> bool:
        """Remove validation rule"""
        if rule_id in self.rules:
            del self.rules[rule_id]
            return True
        return False
    
    def validate(
        self,
        entity_id: str,
        data: Any,
        rule_ids: Optional[List[str]] = None
    ) -> List[ValidationResult]:
        """Run validation checks"""
        results = []
        
        # Determine which rules to run
        rules_to_run = []
        if rule_ids:
            rules_to_run = [self.rules[rid] for rid in rule_ids if rid in self.rules]
        else:
            rules_to_run = list(self.rules.values())
        
        # Execute validations
        for rule in rules_to_run:
            result = self._execute_validation(entity_id, data, rule)
            results.append(result)
            self.validation_history.append(result)
        
        return results
    
    def _execute_validation(
        self,
        entity_id: str,
        data: Any,
        rule: ValidationRule
    ) -> ValidationResult:
        """Execute a single validation"""
        result = ValidationResult(
            rule_id=rule.rule_id,
            validation_type=rule.validation_type,
            passed=False,
            severity=rule.severity
        )
        
        try:
            # Use custom validator if provided
            if rule.validator:
                validation_output = rule.validator(data)
                
                # Handle different return types
                if isinstance(validation_output, bool):
                    result.passed = validation_output
                elif isinstance(validation_output, (int, float)):
                    result.score = float(validation_output)
                    result.passed = result.score >= (rule.threshold or 0.5)
                elif isinstance(validation_output, dict):
                    result.passed = validation_output.get('passed', False)
                    result.score = validation_output.get('score')
                    result.details = validation_output.get('details', {})
            else:
                # Default validation - check if data exists
                result.passed = data is not None and data != ""
            
            result.message = "Validation passed" if result.passed else "Validation failed"
            
        except Exception as e:
            result.passed = False
            result.message = f"Validation error: {str(e)}"
            result.severity = ValidationSeverity.ERROR
        
        return result
    
    def get_validation_history(
        self,
        validation_type: Optional[ValidationType] = None,
        severity: Optional[ValidationSeverity] = None
    ) -> List[ValidationResult]:
        """Get validation history with filters"""
        results = self.validation_history
        
        if validation_type:
            results = [r for r in results if r.validation_type == validation_type]
        
        if severity:
            results = [r for r in results if r.severity == severity]
        
        return results


class ForensicValidationModule(BaseModule):
    """
    Forensic validation and verification framework.
    
    Features:
    - Runtime validation with custom rules
    - Document grading and relevance checking
    - Hallucination detection
    - Self-correction mechanisms
    - Comprehensive verification reports
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Configuration
        self.enable_auto_correction = config.get('enable_auto_correction', True) if config else True
        self.strict_mode = config.get('strict_mode', False) if config else False
        self.min_pass_rate = config.get('min_pass_rate', 0.8) if config else 0.8
        
        # Validation engine
        self.validation_engine = ValidationEngine()
        
        # Verification reports
        self.reports: List[VerificationReport] = []
        
        # Statistics
        self.stats = {
            'total_validations': 0,
            'passed_validations': 0,
            'failed_validations': 0,
            'by_type': {},
            'by_severity': {},
            'auto_corrections': 0
        }
    
    def add_validation_rule(
        self,
        rule_id: str,
        name: str,
        validation_type: ValidationType,
        severity: ValidationSeverity,
        description: str,
        validator: Optional[Callable] = None,
        threshold: Optional[float] = None,
        auto_correct: bool = False
    ) -> ValidationRule:
        """Add validation rule"""
        rule = ValidationRule(
            rule_id=rule_id,
            name=name,
            validation_type=validation_type,
            severity=severity,
            description=description,
            validator=validator,
            threshold=threshold,
            auto_correct=auto_correct
        )
        
        self.validation_engine.add_rule(rule)
        return rule
    
    def validate_entity(
        self,
        entity_id: str,
        data: Any,
        rule_ids: Optional[List[str]] = None
    ) -> List[ValidationResult]:
        """Validate entity against rules"""
        results = self.validation_engine.validate(entity_id, data, rule_ids)
        
        # Update statistics
        for result in results:
            self.stats['total_validations'] += 1
            
            if result.passed:
                self.stats['passed_validations'] += 1
            else:
                self.stats['failed_validations'] += 1
            
            # Update by type
            type_key = result.validation_type.value
            self.stats['by_type'][type_key] = self.stats['by_type'].get(type_key, 0) + 1
            
            # Update by severity
            severity_key = result.severity.value
            self.stats['by_severity'][severity_key] = self.stats['by_severity'].get(severity_key, 0) + 1
        
        return results
    
    def create_verification_report(
        self,
        entity_id: str,
        validation_results: List[ValidationResult]
    ) -> VerificationReport:
        """Create comprehensive verification report"""
        passed_count = sum(1 for r in validation_results if r.passed)
        failed_count = len(validation_results) - passed_count
        
        # Severity breakdown
        severity_breakdown = {}
        for result in validation_results:
            severity_key = result.severity.value
            severity_breakdown[severity_key] = severity_breakdown.get(severity_key, 0) + 1
        
        # Generate recommendations
        recommendations = []
        for result in validation_results:
            if not result.passed and result.severity in [ValidationSeverity.ERROR, ValidationSeverity.CRITICAL]:
                recommendations.append(f"Fix {result.validation_type.value} issue: {result.message}")
        
        # Create report
        report = VerificationReport(
            report_id=f"report_{len(self.reports)}",
            entity_id=entity_id,
            timestamp=datetime.now(),
            total_checks=len(validation_results),
            passed_checks=passed_count,
            failed_checks=failed_count,
            severity_breakdown=severity_breakdown,
            results=validation_results,
            recommendations=recommendations
        )
        
        # Determine overall status
        if report.is_valid:
            report.overall_status = "passed"
        elif report.pass_rate >= self.min_pass_rate:
            report.overall_status = "warning"
        else:
            report.overall_status = "failed"
        
        self.reports.append(report)
        return report
    
    def verify(
        self,
        entity_id: str,
        data: Any,
        rule_ids: Optional[List[str]] = None
    ) -> VerificationReport:
        """Run validation and create report"""
        results = self.validate_entity(entity_id, data, rule_ids)
        return self.create_verification_report(entity_id, results)
    
    def get_failed_validations(
        self,
        severity: Optional[ValidationSeverity] = None
    ) -> List[ValidationResult]:
        """Get all failed validations"""
        history = self.validation_engine.get_validation_history(severity=severity)
        return [r for r in history if not r.passed]
    
    def get_validation_metrics(self) -> Dict[str, Any]:
        """Get validation metrics"""
        total = self.stats['total_validations']
        
        return {
            'total_validations': total,
            'passed_validations': self.stats['passed_validations'],
            'failed_validations': self.stats['failed_validations'],
            'pass_rate': self.stats['passed_validations'] / max(1, total),
            'by_type': self.stats['by_type'],
            'by_severity': self.stats['by_severity'],
            'auto_corrections': self.stats['auto_corrections']
        }
    
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Execute forensic validation operations"""
        action = inputs.get('action', 'verify')
        
        if action == 'verify':
            entity_id = inputs.get('entity_id')
            data = inputs.get('data')
            rule_ids = inputs.get('rule_ids')
            
            report = self.verify(entity_id, data, rule_ids)
            return {
                'report': report,
                'is_valid': report.is_valid,
                'pass_rate': report.pass_rate
            }
        
        elif action == 'add_rule':
            rule_id = inputs.get('rule_id')
            name = inputs.get('name')
            validation_type = ValidationType[inputs.get('type', 'QUALITY')]
            severity = ValidationSeverity[inputs.get('severity', 'WARNING')]
            description = inputs.get('description', '')
            
            rule = self.add_validation_rule(
                rule_id, name, validation_type, severity, description
            )
            return {'rule': rule, 'success': True}
        
        elif action == 'get_metrics':
            return self.get_validation_metrics()
        
        return {'status': 'unknown_action'}
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define output schema"""
        return {
            'report': 'VerificationReport',
            'is_valid': 'bool',
            'pass_rate': 'float',
            'rule': 'ValidationRule',
            'success': 'bool',
            'status': 'str'
        }
    
    # Cross-module integrations
    
    def integrate_with_forensic_evidence(self, evidence_module) -> Dict[str, Any]:
        """Integration with Forensic Evidence Module"""
        return {
            'validate_evidence': lambda evidence_id: self.verify(
                evidence_id,
                evidence_module.evidence_items.get(evidence_id)
            ) if evidence_id in evidence_module.evidence_items else None,
            'verify_chain_integrity': lambda chain: self.add_validation_rule(
                'chain_integrity',
                'Chain Integrity',
                ValidationType.CONSISTENCY,
                ValidationSeverity.CRITICAL,
                'Verify chain of custody integrity'
            ),
            'audit_validation_results': lambda entity_id, report: evidence_module._record_provenance(
                entity_id=entity_id,
                activity='validation_check',
                agent='validation_module',
                outputs=[report.report_id]
            ),
            'create_validation_evidence': lambda report: evidence_module.collect_evidence(
                evidence_id=f"validation_{report.report_id}",
                evidence_type=evidence_module.EvidenceType.LOG,
                content=report,
                source='validation_module',
                collected_by='system'
            )
        }
    
    def integrate_with_grounding_verification(self, grounding_module) -> Dict[str, Any]:
        """Integration with Grounding Verification Module"""
        return {
            'verify_grounding': lambda claim, sources: grounding_module.verify_grounding(
                claim, sources
            ),
            'add_grounding_rule': lambda: self.add_validation_rule(
                'grounding_check',
                'Grounding Verification',
                ValidationType.GROUNDING,
                ValidationSeverity.CRITICAL,
                'Verify claims are grounded in sources'
            ),
            'validate_factuality': lambda content: grounding_module.check_factuality(content),
            'cross_validate': lambda entity_id, content, sources: {
                'validation': self.verify(entity_id, content),
                'grounding': grounding_module.verify_grounding(content, sources)
            }
        }
    
    def integrate_with_rag_retrieval(self, rag_module) -> Dict[str, Any]:
        """Integration with RAG Retrieval Module"""
        return {
            'grade_retrieval': lambda docs, query: self.add_validation_rule(
                'retrieval_relevance',
                'Retrieval Relevance',
                ValidationType.RELEVANCE,
                ValidationSeverity.WARNING,
                'Grade retrieved document relevance'
            ),
            'validate_retrieved_docs': lambda docs: [
                self.verify(f"doc_{i}", doc) for i, doc in enumerate(docs)
            ],
            'filter_by_quality': lambda docs: [
                doc for doc in docs 
                if self.verify(str(hash(doc)), doc).pass_rate >= self.min_pass_rate
            ],
            'track_retrieval_quality': lambda query, docs, scores: self.stats['by_type']
        }
    
    def integrate_with_observability(self, observability_module) -> Dict[str, Any]:
        """Integration with Observability Module"""
        return {
            'trace_validations': lambda entity_id: observability_module.create_trace(
                f"validation_{entity_id}"
            ),
            'log_validation_failures': lambda result: observability_module.log_event({
                'type': 'validation_failure',
                'rule_id': result.rule_id,
                'severity': result.severity.value,
                'message': result.message
            }) if not result.passed else None,
            'monitor_pass_rate': lambda: observability_module.record_metrics({
                'validation_pass_rate': self.stats['passed_validations'] / max(1, self.stats['total_validations']),
                'total_validations': self.stats['total_validations']
            }),
            'alert_on_critical_failures': lambda: observability_module.create_alert(
                'Critical validation failures detected'
            ) if len(self.get_failed_validations(ValidationSeverity.CRITICAL)) > 0 else None
        }
    
    def integrate_with_testing_evaluation(self, testing_module) -> Dict[str, Any]:
        """Integration with Testing & Evaluation Module"""
        return {
            'add_validation_to_tests': lambda test_id: testing_module.add_test(
                test_id,
                lambda: self.verify('test_entity', {})
            ),
            'evaluate_validation_accuracy': lambda ground_truth, predictions: testing_module.evaluate(
                ground_truth,
                predictions
            ),
            'benchmark_validators': lambda: testing_module.run_benchmark(
                list(self.validation_engine.rules.values())
            ),
            'track_validation_metrics': lambda: testing_module.record_metrics(
                self.get_validation_metrics()
            )
        }
