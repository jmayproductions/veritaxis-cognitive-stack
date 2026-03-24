# -*- coding: utf-8 -*-
"""
DOE Metrics Emitter - Veritaxis DOE Integration
Collects and emits metrics for DOE performance monitoring
"""

import json
import time
from typing import Dict, List, Any, Optional
from pathlib import Path
from datetime import datetime
from collections import defaultdict
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(asctime)s - %(name)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DOEMetricsEmitter:
    """
    DOE Metrics Emitter: Collects and emits performance metrics
    
    Metrics tracked:
    - DOE_latency: Total DOE execution time
    - DOE_agent_utilization: Agent CPU/memory usage
    - DOE_bias_score_mean: Average bias scores
    - DOE_contradiction_rate: Contradiction detection rate
    - DOE_module_execution_time: Per-module timing
    - DOE_cache_hit_rate: Cache effectiveness
    - DOE_failsafe_trigger_rate: Failsafe activation frequency
    """
    
    def __init__(self, metrics_path: Optional[str] = None):
        """
        Initialize metrics emitter
        
        Args:
            metrics_path: Path to store metrics
        """
        self.metrics_path = Path(metrics_path or "veritaxis/metrics/")
        self.metrics_path.mkdir(parents=True, exist_ok=True)
        
        self.metrics_file = self.metrics_path / "doe_metrics.jsonl"
        self.summary_file = self.metrics_path / "doe_summary.json"
        
        # In-memory metrics buffer
        self.metrics_buffer: List[Dict[str, Any]] = []
        self.summary_stats = {
            'total_analyses': 0,
            'total_execution_time': 0.0,
            'average_latency': 0.0,
            'cache_hits': 0,
            'cache_misses': 0,
            'failsafe_triggers': 0,
            'successful_analyses': 0,
            'failed_analyses': 0
        }
        
        logger.info("[OK] DOE Metrics Emitter initialized")
    
    def emit_analysis_metrics(self, doe_result: Dict[str, Any]):
        """
        Emit metrics for a completed DOE analysis
        
        Args:
            doe_result: Complete DOE analysis result
        """
        if doe_result.get('status') != 'success':
            self._emit_failure_metric(doe_result)
            return
        
        doe_output = doe_result.get('doe_output', {})
        exec_summary = doe_output.get('execution_summary', {})
        
        # Collect metrics
        metrics = {
            'timestamp': datetime.now().isoformat(),
            'metric_type': 'doe_analysis',
            
            # Latency metrics
            'DOE_latency': doe_result.get('total_analysis_time_sec', 0.0),
            'directive_latency': doe_result.get('directive_summary', {}).get('processing_time', 0.0),
            'orchestrative_latency': doe_result.get('orchestrative_summary', {}).get('build_time', 0.0),
            'executive_latency': exec_summary.get('total_execution_time_sec', 0.0),
            
            # Agent utilization
            'DOE_agent_utilization': self._calculate_agent_utilization(doe_output),
            'modules_executed': exec_summary.get('modules_executed', 0),
            'modules_failed': exec_summary.get('modules_failed', 0),
            
            # Bias metrics
            'DOE_bias_score_mean': doe_output.get('bias_profile', {}).get('overall_bias_score', 0.0),
            'bias_spread': doe_output.get('bias_profile', {}).get('bias_spread', 0.0),
            
            # Contradiction metrics
            'DOE_contradiction_rate': doe_output.get('contradiction_map', {}).get('contradiction_rate', 0.0),
            'contradictions_detected': len(doe_output.get('contradiction_map', {}).get('detected_contradictions', [])),
            
            # Cache metrics
            'cache_hits': exec_summary.get('cache_hits', 0),
            'DOE_cache_hit_rate': self._calculate_cache_hit_rate(exec_summary),
            
            # Failsafe metrics
            'DOE_failsafe_trigger_rate': 1.0 if exec_summary.get('failsafe_triggered') else 0.0,
            'fallback_used': exec_summary.get('fallback_used', False),
            
            # Quality metrics
            'final_score': doe_output.get('final_score', 0.0),
            'confidence_floor': doe_result.get('directive_summary', {}).get('confidence_floor', 0.0),
            'ambiguity_score': doe_result.get('directive_summary', {}).get('ambiguity_score', 0.0)
        }
        
        # Module-level metrics
        module_metrics = self._extract_module_metrics(doe_output)
        metrics['module_metrics'] = module_metrics
        
        # Emit to buffer and file
        self.metrics_buffer.append(metrics)
        self._write_metric(metrics)
        
        # Update summary stats
        self._update_summary_stats(metrics)
        
        logger.info(f"[OK] Metrics emitted for analysis (latency: {metrics['DOE_latency']:.3f}s)")
    
    def _emit_failure_metric(self, doe_result: Dict[str, Any]):
        """Emit metrics for a failed analysis"""
        metrics = {
            'timestamp': datetime.now().isoformat(),
            'metric_type': 'doe_analysis_failure',
            'error': doe_result.get('error', 'Unknown error'),
            'DOE_latency': 0.0,
            'success': False
        }
        
        self.metrics_buffer.append(metrics)
        self._write_metric(metrics)
        
        self.summary_stats['failed_analyses'] += 1
        self.summary_stats['total_analyses'] += 1
        
        logger.warning(f"[WARN] Failure metric emitted: {metrics['error']}")
    
    def _calculate_agent_utilization(self, doe_output: Dict[str, Any]) -> Dict[str, float]:
        """Calculate average agent utilization"""
        module_results = doe_output.get('module_results', [])
        
        if not module_results:
            return {'cpu': 0.0, 'memory_mb': 0}
        
        total_cpu = sum(r.get('cpu_usage', 0.0) for r in module_results)
        total_memory = sum(r.get('memory_usage_mb', 0) for r in module_results)
        
        return {
            'cpu': round(total_cpu / len(module_results), 2),
            'memory_mb': int(total_memory / len(module_results))
        }
    
    def _calculate_cache_hit_rate(self, exec_summary: Dict[str, Any]) -> float:
        """Calculate cache hit rate"""
        cache_hits = exec_summary.get('cache_hits', 0)
        total_modules = exec_summary.get('modules_executed', 0)
        
        if total_modules == 0:
            return 0.0
        
        return round(cache_hits / total_modules, 3)
    
    def _extract_module_metrics(self, doe_output: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract per-module metrics"""
        module_results = doe_output.get('module_results', [])
        
        module_metrics = []
        for result in module_results:
            if result.get('status') == 'success':
                module_metrics.append({
                    'module_name': result.get('module_name', 'Unknown'),
                    'execution_time_sec': result.get('execution_time_sec', 0.0),
                    'cpu_usage': result.get('cpu_usage', 0.0),
                    'memory_usage_mb': result.get('memory_usage_mb', 0),
                    'status': result.get('status', 'unknown')
                })
        
        return module_metrics
    
    def _write_metric(self, metric: Dict[str, Any]):
        """Write metric to JSONL file"""
        try:
            with open(self.metrics_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(metric) + '\n')
        except Exception as e:
            logger.error(f"[ERROR] Failed to write metric: {e}")
    
    def _update_summary_stats(self, metrics: Dict[str, Any]):
        """Update summary statistics"""
        self.summary_stats['total_analyses'] += 1
        self.summary_stats['successful_analyses'] += 1
        self.summary_stats['total_execution_time'] += metrics.get('DOE_latency', 0.0)
        
        if metrics.get('cache_hits', 0) > 0:
            self.summary_stats['cache_hits'] += metrics['cache_hits']
        else:
            self.summary_stats['cache_misses'] += 1
        
        if metrics.get('DOE_failsafe_trigger_rate', 0.0) > 0:
            self.summary_stats['failsafe_triggers'] += 1
        
        # Update average latency
        self.summary_stats['average_latency'] = (
            self.summary_stats['total_execution_time'] / 
            self.summary_stats['total_analyses']
        )
        
        # Write summary
        self._write_summary()
    
    def _write_summary(self):
        """Write summary statistics to file"""
        try:
            with open(self.summary_file, 'w', encoding='utf-8') as f:
                json.dump(self.summary_stats, f, indent=2)
        except Exception as e:
            logger.error(f"[ERROR] Failed to write summary: {e}")
    
    def get_summary(self) -> Dict[str, Any]:
        """Get current summary statistics"""
        return self.summary_stats.copy()
    
    def get_recent_metrics(self, count: int = 10) -> List[Dict[str, Any]]:
        """
        Get recent metrics from buffer
        
        Args:
            count: Number of recent metrics to return
            
        Returns:
            List of recent metrics
        """
        return self.metrics_buffer[-count:]
    
    def generate_report(self, time_window_hours: int = 24) -> str:
        """
        Generate metrics report
        
        Args:
            time_window_hours: Time window for report
            
        Returns:
            Formatted report string
        """
        summary = self.get_summary()
        
        report_lines = [
            "=" * 80,
            "VERITAXIS DOE METRICS REPORT",
            "=" * 80,
            "",
            f"Total Analyses: {summary['total_analyses']}",
            f"Successful: {summary['successful_analyses']}",
            f"Failed: {summary['failed_analyses']}",
            "",
            "PERFORMANCE:",
            f"  Average Latency: {summary['average_latency']:.3f}s",
            f"  Total Execution Time: {summary['total_execution_time']:.2f}s",
            "",
            "CACHE PERFORMANCE:",
            f"  Cache Hits: {summary['cache_hits']}",
            f"  Cache Misses: {summary['cache_misses']}",
            "",
            "FAILSAFE:",
            f"  Failsafe Triggers: {summary['failsafe_triggers']}",
            "",
            "=" * 80
        ]
        
        return "\n".join(report_lines)


# Global metrics emitter instance
_metrics_emitter = None


def get_metrics_emitter() -> DOEMetricsEmitter:
    """Get global metrics emitter instance"""
    global _metrics_emitter
    if _metrics_emitter is None:
        _metrics_emitter = DOEMetricsEmitter()
    return _metrics_emitter


def emit_metrics(doe_result: Dict[str, Any]):
    """Convenience function to emit metrics"""
    emitter = get_metrics_emitter()
    emitter.emit_analysis_metrics(doe_result)


if __name__ == "__main__":
    # Test metrics emitter
    print("=" * 80)
    print("VERITAXIS DOE - METRICS EMITTER TEST")
    print("=" * 80)
    
    emitter = DOEMetricsEmitter()
    
    # Simulate DOE result
    test_result = {
        'status': 'success',
        'total_analysis_time_sec': 5.234,
        'directive_summary': {
            'confidence_floor': 0.72,
            'ambiguity_score': 0.35
        },
        'orchestrative_summary': {},
        'doe_output': {
            'final_score': 0.82,
            'bias_profile': {
                'overall_bias_score': 0.35,
                'bias_spread': 0.18
            },
            'contradiction_map': {
                'contradiction_rate': 0.12,
                'detected_contradictions': []
            },
            'execution_summary': {
                'total_execution_time_sec': 4.8,
                'modules_executed': 5,
                'modules_failed': 0,
                'cache_hits': 2,
                'failsafe_triggered': False,
                'fallback_used': False
            },
            'module_results': [
                {'module_name': 'NPRS', 'execution_time_sec': 1.2, 'cpu_usage': 35.2, 'memory_usage_mb': 250, 'status': 'success'},
                {'module_name': 'ESA-100+', 'execution_time_sec': 1.0, 'cpu_usage': 32.1, 'memory_usage_mb': 220, 'status': 'success'}
            ]
        }
    }
    
    # Emit metrics
    emitter.emit_analysis_metrics(test_result)
    
    # Get summary
    print("\n[SUMMARY]")
    print(emitter.generate_report())
    
    print("\n[OK] Metrics emitter tests complete")
