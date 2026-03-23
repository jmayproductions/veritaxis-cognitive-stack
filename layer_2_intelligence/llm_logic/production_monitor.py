"""
Production Monitoring Module - Observability for LLM applications

Based on production patterns from "What We Learned from a Year of Building with LLMs":
- Input/output logging for "genchi genbutsu" (real things, real places)
- Daily sample reviews ("vibe checks")
- Criteria drift detection (developer perceptions change over time)
- Failure mode tracking and assertion generation
- Performance metrics (latency, cost, throughput)
- Human evaluation loops and feedback collection
- Data flywheel: annotated data -> model improvement -> repeat

Key insights:
- LLMs are unpredictable - must examine production samples daily
- Criteria drift: "good" and "bad" definitions evolve with exposure to data
- Predefined criteria are always incomplete - iterative updates required
- Input-output pairs from production cannot be substituted
- Logging inputs and outputs is essential for debugging and improvement
- "Vibe checks" are signals; code/assertions operationalize them
- Add I/O review to on-call rotation

Integration: Unified with AuditTrail for compliance + monitoring
"""

import json
import hashlib
import re
from typing import Dict, List, Any, Optional, Callable, Tuple
from datetime import datetime, timedelta
from collections import defaultdict, deque

try:
    from core.intelligence.base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config: Optional[Dict[str, Any]] = None):
            self.config = config or {}

try:
    from .audit_trail import AuditTrail, EventType
except ImportError:
    class AuditTrail:
        pass
    class EventType:
        pass


class ProductionMonitorModule(BaseModule):
    """
    Monitor LLM applications in production with comprehensive observability
    
    Tracks inputs, outputs, failures, performance, and human feedback
    """
    
    def __init__(
        self,
        config: Optional[Dict[str, Any]] = None,
        audit_trail: Optional[Any] = None
    ):
        super().__init__(config)
        self.config = config or {}
        
        # Audit integration
        self.audit_trail = audit_trail or (AuditTrail() if AuditTrail else None)
        
        # Logging configuration
        self.log_enabled = self.config.get('log_enabled', True)
        self.log_inputs = self.config.get('log_inputs', True)
        self.log_outputs = self.config.get('log_outputs', True)
        self.max_log_size = self.config.get('max_log_size', 10000)
        
        # Storage (in-memory for demo, would be DB in production)
        self._logs = deque(maxlen=self.max_log_size)
        self._failure_modes = defaultdict(int)  # failure_type -> count
        self._performance_metrics = []
        self._human_feedback = []
        self._criteria_history = []  # Track how evaluation criteria evolve
        
        # Monitoring thresholds
        self.latency_threshold_ms = self.config.get('latency_threshold_ms', 2000)
        self.cost_threshold_per_call = self.config.get('cost_threshold_per_call', 0.10)
        self.daily_sample_size = self.config.get('daily_sample_size', 100)
        
        # Alerts
        self.alert_callbacks = []
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Return schema for monitoring results"""
        return {
            "type": "object",
            "properties": {
                "log_entry_id": {"type": "string"},
                "timestamp": {"type": "string"},
                "input_hash": {"type": "string"},
                "output_hash": {"type": "string"},
                "latency_ms": {"type": "number"},
                "cost": {"type": "number"},
                "success": {"type": "boolean"},
                "failure_mode": {"type": "string"},
                "human_feedback": {"type": "object"}
            }
        }
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute monitoring (required by BaseModule)
        
        Args:
            input_data: Dict with monitoring command and parameters
        
        Returns:
            Monitoring result
        """
        command = input_data.get('command', 'log')
        
        if command == 'log':
            return self.log_interaction(
                input_data.get('input', ''),
                input_data.get('output', ''),
                input_data.get('metadata', {})
            )
        elif command == 'get_daily_sample':
            return {'sample': self.get_daily_sample()}
        elif command == 'get_metrics':
            return self.get_performance_metrics()
        elif command == 'detect_drift':
            return self.detect_criteria_drift()
        else:
            return {'error': f'Unknown command: {command}'}
    
    def log_interaction(self, 
                       llm_input: str, 
                       llm_output: str, 
                       metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Log LLM input-output pair (genchi genbutsu - real things, real places)
        
        Critical for:
        - Understanding actual usage patterns
        - Detecting new failure modes
        - Criteria drift detection
        - Building training data (data flywheel)
        
        Args:
            llm_input: User prompt or input to LLM
            llm_output: LLM response
            metadata: Additional context (model, latency, cost, etc.)
        
        Returns:
            Log entry with ID
        """
        if not self.log_enabled:
            return {'logged': False, 'reason': 'logging disabled'}
        
        metadata = metadata or {}
        
        # Generate unique log entry ID
        timestamp = datetime.now().isoformat()
        log_id = hashlib.md5(f"{timestamp}{llm_input[:50]}".encode()).hexdigest()[:16]
        
        # Hash inputs/outputs for deduplication and privacy
        input_hash = hashlib.md5(llm_input.encode()).hexdigest() if self.log_inputs else None
        output_hash = hashlib.md5(llm_output.encode()).hexdigest() if self.log_outputs else None
        
        # Create log entry
        log_entry = {
            'log_id': log_id,
            'timestamp': timestamp,
            'input': llm_input if self.log_inputs else None,
            'output': llm_output if self.log_outputs else None,
            'input_hash': input_hash,
            'output_hash': output_hash,
            'input_length': len(llm_input),
            'output_length': len(llm_output),
            'metadata': metadata
        }
        
        # Extract performance metrics
        latency_ms = metadata.get('latency_ms', 0)
        cost = metadata.get('cost', 0)
        success = metadata.get('success', True)
        failure_mode = metadata.get('failure_mode', None)
        
        log_entry['latency_ms'] = latency_ms
        log_entry['cost'] = cost
        log_entry['success'] = success
        log_entry['failure_mode'] = failure_mode
        
        # Store log
        self._logs.append(log_entry)
        
        # Track failure modes
        if not success and failure_mode:
            self._failure_modes[failure_mode] += 1
        
        # Track performance metrics
        self._performance_metrics.append({
            'timestamp': timestamp,
            'latency_ms': latency_ms,
            'cost': cost,
            'success': success
        })
        
        # NEW: Sync to audit trail for compliance
        if self.audit_trail and AuditTrail:
            try:
                event_type = EventType.ERROR if not success else EventType.LLM_CALL
                self.audit_trail.log_event(
                    event_type=event_type,
                    component="production_monitor",
                    user_id=metadata.get('user_id'),
                    details={
                        "log_id": log_id,
                        "latency_ms": latency_ms,
                        "cost": cost,
                        "success": success,
                        "failure_mode": failure_mode,
                        "input_length": len(llm_input),
                        "output_length": len(llm_output),
                        "model": metadata.get('model')
                    }
                )
            except Exception as e:
                # Don't fail if audit logging fails
                pass
        
        # Check for alerts
        self._check_alerts(log_entry)
        
        return {
            'logged': True,
            'log_id': log_id,
            'timestamp': timestamp
        }
    
    def get_daily_sample(self, date: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get random sample of logs for daily review ("vibe check")
        
        Pattern: Examine production samples DAILY to:
        - Develop intuition for LLM behavior
        - Spot new failure modes
        - Update evaluation criteria
        - Identify criteria drift
        
        Args:
            date: Date to sample (ISO format), defaults to today
        
        Returns:
            Random sample of log entries
        """
        target_date = date or datetime.now().date().isoformat()
        
        # Filter logs from target date
        date_logs = [
            log for log in self._logs 
            if log['timestamp'].startswith(target_date)
        ]
        
        # Random sample (up to daily_sample_size)
        import random
        sample_size = min(self.daily_sample_size, len(date_logs))
        sample = random.sample(date_logs, sample_size) if date_logs else []
        
        return sample
    
    def add_human_feedback(self, 
                          log_id: str, 
                          rating: int, 
                          feedback_type: str,
                          annotations: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Add human evaluation feedback (data flywheel component)
        
        Pattern: Human evaluation -> Annotated data -> Model improvement -> Repeat
        
        Feedback types:
        - factual_inconsistency: Hallucination detection
        - irrelevance: Response doesn't address query
        - poor_style: Writing quality issues
        - safety_violation: Toxic/harmful content
        - excellent: Exceptionally good response
        
        Args:
            log_id: Log entry to annotate
            rating: 1-5 score
            feedback_type: Type of feedback
            annotations: Fine-grained annotations (sentence-level, etc.)
        
        Returns:
            Feedback entry
        """
        feedback_entry = {
            'log_id': log_id,
            'timestamp': datetime.now().isoformat(),
            'rating': rating,
            'feedback_type': feedback_type,
            'annotations': annotations or {}
        }
        
        self._human_feedback.append(feedback_entry)
        
        # Update criteria if we see new patterns
        self._update_criteria(feedback_type, annotations)
        
        return feedback_entry
    
    def _update_criteria(self, feedback_type: str, annotations: Dict[str, Any]):
        """
        Track evolving evaluation criteria (criteria drift)
        
        Pattern: Developer perceptions of "good" and "bad" shift with data exposure
        Predefined criteria are incomplete - must iterate
        """
        self._criteria_history.append({
            'timestamp': datetime.now().isoformat(),
            'feedback_type': feedback_type,
            'annotations': annotations
        })
    
    def detect_criteria_drift(self, window_days: int = 7) -> Dict[str, Any]:
        """
        Detect if evaluation criteria are drifting over time
        
        Pattern: What developers consider "good" changes as they see more data
        
        Args:
            window_days: Compare recent vs older feedback
        
        Returns:
            Drift analysis
        """
        if len(self._criteria_history) < 10:
            return {'drift_detected': False, 'reason': 'insufficient data'}
        
        # Split into recent and older
        cutoff = datetime.now() - timedelta(days=window_days)
        recent = [c for c in self._criteria_history if datetime.fromisoformat(c['timestamp']) > cutoff]
        older = [c for c in self._criteria_history if datetime.fromisoformat(c['timestamp']) <= cutoff]
        
        if not recent or not older:
            return {'drift_detected': False, 'reason': 'need data from both periods'}
        
        # Compare feedback type distributions
        recent_types = defaultdict(int)
        for r in recent:
            recent_types[r['feedback_type']] += 1
        
        older_types = defaultdict(int)
        for o in older:
            older_types[o['feedback_type']] += 1
        
        # Normalize to percentages
        recent_total = sum(recent_types.values())
        older_total = sum(older_types.values())
        
        recent_pct = {k: v/recent_total for k, v in recent_types.items()}
        older_pct = {k: v/older_total for k, v in older_types.items()}
        
        # Calculate drift (total variation distance)
        all_types = set(recent_pct.keys()) | set(older_pct.keys())
        drift = sum(abs(recent_pct.get(t, 0) - older_pct.get(t, 0)) for t in all_types) / 2
        
        return {
            'drift_detected': drift > 0.2,  # 20% threshold
            'drift_score': round(drift, 3),
            'recent_distribution': dict(recent_pct),
            'older_distribution': dict(older_pct),
            'interpretation': 'Criteria are evolving - update evals!' if drift > 0.2 else 'Criteria stable'
        }
    
    def get_performance_metrics(self, hours: int = 24) -> Dict[str, Any]:
        """
        Get performance metrics (latency, cost, throughput, success rate)
        
        Args:
            hours: Time window for metrics
        
        Returns:
            Performance summary
        """
        cutoff = datetime.now() - timedelta(hours=hours)
        recent_metrics = [
            m for m in self._performance_metrics 
            if datetime.fromisoformat(m['timestamp']) > cutoff
        ]
        
        if not recent_metrics:
            return {'error': 'no metrics in time window'}
        
        # Calculate statistics
        latencies = [m['latency_ms'] for m in recent_metrics]
        costs = [m['cost'] for m in recent_metrics]
        successes = [m['success'] for m in recent_metrics]
        
        return {
            'time_window_hours': hours,
            'total_requests': len(recent_metrics),
            'success_rate': sum(successes) / len(successes),
            'latency': {
                'avg_ms': sum(latencies) / len(latencies),
                'p50_ms': self._percentile(latencies, 0.5),
                'p95_ms': self._percentile(latencies, 0.95),
                'p99_ms': self._percentile(latencies, 0.99),
                'max_ms': max(latencies)
            },
            'cost': {
                'total': sum(costs),
                'avg_per_request': sum(costs) / len(costs),
                'max_per_request': max(costs)
            },
            'throughput_per_hour': len(recent_metrics) / hours
        }
    
    def _percentile(self, values: List[float], p: float) -> float:
        """Calculate percentile"""
        if not values:
            return 0.0
        sorted_values = sorted(values)
        index = int(len(sorted_values) * p)
        return sorted_values[min(index, len(sorted_values) - 1)]
    
    def get_failure_modes(self, top_n: int = 10) -> List[Tuple[str, int]]:
        """
        Get most common failure modes
        
        Returns:
            List of (failure_mode, count) tuples
        """
        sorted_failures = sorted(
            self._failure_modes.items(), 
            key=lambda x: x[1], 
            reverse=True
        )
        return sorted_failures[:top_n]
    
    def generate_assertions_from_failures(self) -> List[Dict[str, Any]]:
        """
        Generate code assertions from observed failure modes
        
        Pattern: "Vibe checks" are signals; code/assertions operationalize them
        
        Returns:
            List of assertion definitions
        """
        assertions = []
        
        for failure_mode, count in self.get_failure_modes():
            # Generate assertion based on failure pattern
            if 'empty_output' in failure_mode:
                assertions.append({
                    'name': 'assert_non_empty_output',
                    'code': 'assert len(output.strip()) > 0, "Output is empty"',
                    'failure_mode': failure_mode,
                    'occurrences': count
                })
            
            elif 'hallucination' in failure_mode or 'factual' in failure_mode:
                assertions.append({
                    'name': 'assert_factual_consistency',
                    'code': 'assert check_factual_consistency(output, sources), "Hallucination detected"',
                    'failure_mode': failure_mode,
                    'occurrences': count
                })
            
            elif 'timeout' in failure_mode or 'latency' in failure_mode:
                assertions.append({
                    'name': 'assert_latency_within_threshold',
                    'code': f'assert latency_ms < {self.latency_threshold_ms}, "Latency exceeded threshold"',
                    'failure_mode': failure_mode,
                    'occurrences': count
                })
            
            elif 'format' in failure_mode or 'json' in failure_mode:
                assertions.append({
                    'name': 'assert_valid_json',
                    'code': 'assert is_valid_json(output), "Invalid JSON format"',
                    'failure_mode': failure_mode,
                    'occurrences': count
                })
            
            elif 'safety' in failure_mode or 'toxic' in failure_mode:
                assertions.append({
                    'name': 'assert_content_safety',
                    'code': 'assert check_content_safety(output), "Safety violation detected"',
                    'failure_mode': failure_mode,
                    'occurrences': count
                })
        
        return assertions
    
    def register_alert(self, callback: Callable[[Dict[str, Any]], None]):
        """
        Register alert callback for real-time monitoring
        
        Args:
            callback: Function to call when alert conditions met
        """
        self.alert_callbacks.append(callback)
    
    def _check_alerts(self, log_entry: Dict[str, Any]):
        """Check if log entry triggers any alerts"""
        alerts = []
        
        # High latency alert
        if log_entry['latency_ms'] > self.latency_threshold_ms:
            alerts.append({
                'type': 'high_latency',
                'severity': 'warning',
                'message': f"Latency {log_entry['latency_ms']}ms exceeds threshold {self.latency_threshold_ms}ms",
                'log_id': log_entry['log_id']
            })
        
        # High cost alert
        if log_entry['cost'] > self.cost_threshold_per_call:
            alerts.append({
                'type': 'high_cost',
                'severity': 'warning',
                'message': f"Cost ${log_entry['cost']:.4f} exceeds threshold ${self.cost_threshold_per_call}",
                'log_id': log_entry['log_id']
            })
        
        # Failure alert
        if not log_entry['success']:
            alerts.append({
                'type': 'failure',
                'severity': 'error',
                'message': f"Request failed: {log_entry['failure_mode']}",
                'log_id': log_entry['log_id']
            })
        
        # Trigger callbacks
        for alert in alerts:
            for callback in self.alert_callbacks:
                try:
                    callback(alert)
                except Exception as e:
                    print(f"Alert callback error: {e}")
    
    def build_data_flywheel_report(self) -> Dict[str, Any]:
        """
        Generate data flywheel report
        
        Pattern: Human evaluation -> Annotated data -> Model improvement -> Repeat
        
        Returns:
            Report on data flywheel progress
        """
        # Count annotations by type
        annotation_counts = defaultdict(int)
        for feedback in self._human_feedback:
            annotation_counts[feedback['feedback_type']] += 1
        
        # Calculate annotation rate (% of logs with human feedback)
        total_logs = len(self._logs)
        annotated_logs = len(set(f['log_id'] for f in self._human_feedback))
        annotation_rate = annotated_logs / total_logs if total_logs > 0 else 0
        
        return {
            'total_logs': total_logs,
            'annotated_logs': annotated_logs,
            'annotation_rate': round(annotation_rate, 3),
            'annotation_counts': dict(annotation_counts),
            'flywheel_velocity': len(self._human_feedback) / max(1, len(self._logs)),
            'recommendations': [
                'Increase annotation rate to build training data' if annotation_rate < 0.1 else 'Good annotation coverage',
                f'Focus on annotating {max(annotation_counts, key=annotation_counts.get)} failures' if annotation_counts else 'Start collecting annotations'
            ]
        }
