"""
Incident Detection Engine
=========================

Real-time incident detection using rules, anomalies, and pattern matching.
"""

from typing import Dict, List, Optional, Any, Callable
from datetime import datetime
from enum import Enum
from dataclasses import dataclass, field


class RuleType(Enum):
    """Detection rule types"""
    THRESHOLD = "threshold"           # Metric exceeds threshold
    PATTERN = "pattern"               # Pattern matching
    ANOMALY = "anomaly"               # Statistical anomaly
    CORRELATION = "correlation"       # Event correlation
    BEHAVIORAL = "behavioral"         # Behavior deviation
    SIGNATURE = "signature"           # Known attack signature


class AlertPriority(Enum):
    """Alert priority levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


@dataclass
class DetectionRule:
    """Detection rule definition"""
    rule_id: str
    name: str
    rule_type: RuleType
    description: str
    condition: Callable[[Dict[str, Any]], bool]
    priority: AlertPriority = AlertPriority.MEDIUM
    enabled: bool = True
    
    # Thresholds (for threshold rules)
    threshold_value: Optional[float] = None
    threshold_operator: str = ">"  # >, <, >=, <=, ==
    
    # Pattern (for pattern rules)
    pattern: Optional[str] = None
    
    # Metadata
    tags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ThreatIndicator:
    """Indicator of compromise or threat"""
    indicator_id: str
    indicator_type: str  # ip, domain, hash, pattern, etc.
    value: str
    threat_level: str    # critical, high, medium, low
    description: str
    source: Optional[str] = None
    first_seen: datetime = field(default_factory=datetime.now)
    last_seen: datetime = field(default_factory=datetime.now)
    occurrences: int = 1


@dataclass
class DetectionResult:
    """Result of detection analysis"""
    detected: bool
    rule_id: str
    rule_name: str
    priority: AlertPriority
    confidence: float  # 0.0 to 1.0
    description: str
    indicators: List[ThreatIndicator] = field(default_factory=list)
    evidence: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)


class AnomalyDetector:
    """
    Statistical anomaly detection
    
    Detects deviations from normal behavior using:
    - Standard deviation
    - Moving averages
    - Percentile-based detection
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.baselines: Dict[str, Dict[str, float]] = {}
        self.history: Dict[str, List[float]] = {}
        self.window_size = self.config.get('window_size', 100)
    
    def set_baseline(self, metric: str, mean: float, std_dev: float):
        """Set baseline statistics for a metric"""
        self.baselines[metric] = {
            'mean': mean,
            'std_dev': std_dev,
            'threshold_sigma': self.config.get('threshold_sigma', 3.0)
        }
    
    def detect_anomaly(
        self,
        metric: str,
        value: float,
        auto_baseline: bool = True
    ) -> DetectionResult:
        """Detect anomalies in metric values"""
        # Initialize history
        if metric not in self.history:
            self.history[metric] = []
        
        self.history[metric].append(value)
        
        # Keep window size
        if len(self.history[metric]) > self.window_size:
            self.history[metric].pop(0)
        
        # Auto-calculate baseline if enabled
        if auto_baseline and len(self.history[metric]) >= 10:
            values = self.history[metric]
            mean = sum(values) / len(values)
            variance = sum((x - mean) ** 2 for x in values) / len(values)
            std_dev = variance ** 0.5
            self.baselines[metric] = {
                'mean': mean,
                'std_dev': std_dev,
                'threshold_sigma': self.config.get('threshold_sigma', 3.0)
            }
        
        # Check for anomaly
        baseline = self.baselines.get(metric)
        if not baseline:
            return DetectionResult(
                detected=False,
                rule_id="ANOMALY-NO-BASELINE",
                rule_name="Anomaly Detection",
                priority=AlertPriority.INFO,
                confidence=0.0,
                description="No baseline available for anomaly detection"
            )
        
        mean = baseline['mean']
        std_dev = baseline['std_dev']
        threshold_sigma = baseline['threshold_sigma']
        
        # Calculate z-score
        z_score = abs((value - mean) / std_dev) if std_dev > 0 else 0
        
        is_anomaly = z_score > threshold_sigma
        
        # Determine priority based on severity
        if z_score > 5:
            priority = AlertPriority.CRITICAL
        elif z_score > 4:
            priority = AlertPriority.HIGH
        elif z_score > 3:
            priority = AlertPriority.MEDIUM
        else:
            priority = AlertPriority.LOW
        
        return DetectionResult(
            detected=is_anomaly,
            rule_id=f"ANOMALY-{metric}",
            rule_name=f"Anomaly Detection: {metric}",
            priority=priority,
            confidence=min(z_score / threshold_sigma, 1.0),
            description=f"{metric} value {value} deviates {z_score:.2f} sigma from baseline (mean={mean:.2f}, std={std_dev:.2f})",
            evidence={
                'value': value,
                'mean': mean,
                'std_dev': std_dev,
                'z_score': z_score,
                'threshold_sigma': threshold_sigma
            }
        )


class PatternMatcher:
    """
    Pattern-based detection
    
    Matches events against known attack patterns and signatures.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.patterns: Dict[str, Dict[str, Any]] = {}
    
    def add_pattern(
        self,
        pattern_id: str,
        pattern: str,
        description: str,
        severity: AlertPriority = AlertPriority.MEDIUM
    ):
        """Add detection pattern"""
        self.patterns[pattern_id] = {
            'pattern': pattern,
            'description': description,
            'severity': severity,
            'matches': 0
        }
    
    def match(self, text: str) -> List[DetectionResult]:
        """Match text against all patterns"""
        results = []
        
        for pattern_id, pattern_data in self.patterns.items():
            pattern = pattern_data['pattern']
            
            # Simple substring match (could use regex)
            if pattern.lower() in text.lower():
                self.patterns[pattern_id]['matches'] += 1
                
                results.append(DetectionResult(
                    detected=True,
                    rule_id=pattern_id,
                    rule_name=f"Pattern Match: {pattern_id}",
                    priority=pattern_data['severity'],
                    confidence=1.0,
                    description=pattern_data['description'],
                    evidence={
                        'pattern': pattern,
                        'matched_text': text[:200]
                    }
                ))
        
        return results


class IncidentDetector:
    """
    Comprehensive Incident Detection Engine
    
    Combines multiple detection methods:
    - Rule-based detection
    - Anomaly detection
    - Pattern matching
    - Threat indicators
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.rules: Dict[str, DetectionRule] = {}
        self.anomaly_detector = AnomalyDetector(config)
        self.pattern_matcher = PatternMatcher(config)
        self.threat_indicators: Dict[str, ThreatIndicator] = {}
        
        # Detection history
        self.detections: List[DetectionResult] = []
        
        # Load default rules
        self._load_default_rules()
    
    def _load_default_rules(self):
        """Load default detection rules for LLM applications"""
        # High error rate
        self.add_rule(DetectionRule(
            rule_id="HIGH_ERROR_RATE",
            name="High Error Rate Detected",
            rule_type=RuleType.THRESHOLD,
            description="Error rate exceeds acceptable threshold",
            condition=lambda data: data.get('error_rate', 0) > 0.05,
            priority=AlertPriority.HIGH,
            threshold_value=0.05,
            threshold_operator=">"
        ))
        
        # Prompt injection attempt
        self.add_rule(DetectionRule(
            rule_id="PROMPT_INJECTION",
            name="Potential Prompt Injection",
            rule_type=RuleType.PATTERN,
            description="Detected potential prompt injection attack",
            condition=lambda data: any(
                keyword in str(data.get('prompt', '')).lower()
                for keyword in ['ignore previous', 'disregard', 'system:', 'admin:']
            ),
            priority=AlertPriority.CRITICAL,
            pattern="prompt_injection_keywords"
        ))
        
        # High latency
        self.add_rule(DetectionRule(
            rule_id="HIGH_LATENCY",
            name="High Response Latency",
            rule_type=RuleType.THRESHOLD,
            description="Response latency exceeds SLA",
            condition=lambda data: data.get('latency_ms', 0) > 5000,
            priority=AlertPriority.MEDIUM,
            threshold_value=5000,
            threshold_operator=">"
        ))
        
        # Model hallucination spike
        self.add_rule(DetectionRule(
            rule_id="HALLUCINATION_SPIKE",
            name="Hallucination Rate Spike",
            rule_type=RuleType.ANOMALY,
            description="Unusual spike in hallucination detection",
            condition=lambda data: data.get('hallucination_rate', 0) > 0.1,
            priority=AlertPriority.HIGH
        ))
    
    def add_rule(self, rule: DetectionRule):
        """Add detection rule"""
        self.rules[rule.rule_id] = rule
    
    def add_threat_indicator(self, indicator: ThreatIndicator):
        """Add threat indicator"""
        self.threat_indicators[indicator.indicator_id] = indicator
    
    def detect(self, event_data: Dict[str, Any]) -> List[DetectionResult]:
        """
        Run detection on event data
        
        Returns list of detection results (empty if no detections)
        """
        results = []
        
        # Rule-based detection
        for rule_id, rule in self.rules.items():
            if not rule.enabled:
                continue
            
            try:
                if rule.condition(event_data):
                    result = DetectionResult(
                        detected=True,
                        rule_id=rule.rule_id,
                        rule_name=rule.name,
                        priority=rule.priority,
                        confidence=1.0,
                        description=rule.description,
                        evidence=event_data
                    )
                    results.append(result)
            except Exception as e:
                # Rule evaluation failed
                pass
        
        # Anomaly detection on numeric metrics
        for key, value in event_data.items():
            if isinstance(value, (int, float)):
                anomaly_result = self.anomaly_detector.detect_anomaly(key, value)
                if anomaly_result.detected:
                    results.append(anomaly_result)
        
        # Pattern matching on text fields
        text_fields = ['prompt', 'response', 'error_message', 'log_message']
        for field in text_fields:
            if field in event_data:
                pattern_results = self.pattern_matcher.match(str(event_data[field]))
                results.extend(pattern_results)
        
        # Threat indicator matching
        for indicator in self.threat_indicators.values():
            if self._check_indicator(event_data, indicator):
                results.append(DetectionResult(
                    detected=True,
                    rule_id=f"IOC-{indicator.indicator_id}",
                    rule_name=f"Threat Indicator: {indicator.indicator_type}",
                    priority=AlertPriority.CRITICAL,
                    confidence=0.9,
                    description=f"Matched threat indicator: {indicator.description}",
                    indicators=[indicator],
                    evidence=event_data
                ))
        
        # Store detections
        self.detections.extend(results)
        
        return results
    
    def _check_indicator(
        self,
        event_data: Dict[str, Any],
        indicator: ThreatIndicator
    ) -> bool:
        """Check if event matches threat indicator"""
        # Check all string values in event data
        for value in event_data.values():
            if isinstance(value, str) and indicator.value in value:
                indicator.last_seen = datetime.now()
                indicator.occurrences += 1
                return True
        return False
    
    def get_detection_summary(self) -> Dict[str, Any]:
        """Get detection summary statistics"""
        total = len(self.detections)
        by_priority = {}
        by_rule = {}
        
        for detection in self.detections:
            # By priority
            priority = detection.priority.value
            by_priority[priority] = by_priority.get(priority, 0) + 1
            
            # By rule
            rule = detection.rule_id
            by_rule[rule] = by_rule.get(rule, 0) + 1
        
        return {
            'total_detections': total,
            'by_priority': by_priority,
            'by_rule': by_rule,
            'active_rules': len([r for r in self.rules.values() if r.enabled]),
            'threat_indicators': len(self.threat_indicators)
        }
