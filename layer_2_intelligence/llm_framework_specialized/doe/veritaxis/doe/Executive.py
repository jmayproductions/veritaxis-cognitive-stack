# -*- coding: utf-8 -*-
"""
Executive Layer - Veritaxis DOE Integration
Executes modules deterministically, applies corrections, and generates final analysis packets
"""

import json
import time
import uuid
import psutil
import threading
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(asctime)s - %(name)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ModuleExecutionResult:
    """Represents the result of a module execution"""
    
    def __init__(self, node_id: str, module_name: str):
        self.node_id = node_id
        self.module_name = module_name
        self.status = 'pending'
        self.execution_time_sec = 0.0
        self.cpu_usage = 0.0
        self.memory_usage_mb = 0
        self.output = {}
        self.error = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'node_id': self.node_id,
            'module_name': self.module_name,
            'status': self.status,
            'execution_time_sec': self.execution_time_sec,
            'cpu_usage': self.cpu_usage,
            'memory_usage_mb': self.memory_usage_mb,
            'output': self.output,
            'error': self.error
        }


class ExecutiveLayer:
    """
    Executive Layer: Executes orchestrated plans and produces final analysis
    
    Responsibilities:
    - Execute modules according to orchestrative plan
    - Monitor resource usage (CPU, memory, time)
    - Apply ESA-100+ bias corrections
    - Apply Politigon axis weighting
    - Perform temporal normalization
    - Detect and penalize contradictions using NPRS
    - Generate explainability traces
    - Persist audit trails
    - Enforce failsafe rules
    """
    
    def __init__(self,
                 modules_path: Optional[str] = None,
                 results_path: Optional[str] = None,
                 logs_path: Optional[str] = None):
        """
        Initialize Executive Layer
        
        Args:
            modules_path: Path to Veritaxis modules
            results_path: Path for storing execution results
            logs_path: Path for DOE trace logs
        """
        self.modules_path = modules_path or "veritaxis/modules/"
        self.results_path = Path(results_path or "veritaxis/db/doe_results/")
        self.logs_path = Path(logs_path or "veritaxis/logs/")
        
        self.results_path.mkdir(parents=True, exist_ok=True)
        self.logs_path.mkdir(parents=True, exist_ok=True)
        
        self.execution_results: List[ModuleExecutionResult] = []
        self.explainability_trace: List[Dict[str, Any]] = []
        
        logger.info("[OK] Executive Layer initialized")
    
    def execute(self,
                orchestrative_plan: Dict[str, Any],
                directive_output: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the orchestrative plan
        
        Args:
            orchestrative_plan: Plan from Orchestrative layer
            directive_output: Output from Directive layer
            
        Returns:
            Executive output matching executive_schema.json
        """
        start_time = time.time()
        audit_trail_ref = str(uuid.uuid4())
        
        logger.info(f"[INFO] Starting DOE execution (audit: {audit_trail_ref[:16]}...)")
        
        # Extract failsafe rules
        failsafe_rules = directive_output.get('failsafe_rules', {})
        
        # Reset execution state
        self.execution_results = []
        self.explainability_trace = []
        
        # Execute DAG layers
        execution_order = orchestrative_plan.get('execution_order', [])
        dag_nodes_dict = {node['node_id']: node for node in orchestrative_plan.get('dag_nodes', [])}
        
        failsafe_triggered = False
        fallback_used = False
        cache_hits = 0
        
        for layer_idx, layer in enumerate(execution_order):
            logger.info(f"[INFO] Executing layer {layer_idx + 1}/{len(execution_order)}: {len(layer)} nodes")
            
            # Execute layer in parallel (simulated)
            layer_results = self._execute_layer(layer, dag_nodes_dict, failsafe_rules)
            self.execution_results.extend(layer_results)
            
            # Check for failures
            failures = [r for r in layer_results if r.status == 'failure']
            if failures:
                logger.warning(f"[WARN] {len(failures)} module(s) failed in layer {layer_idx + 1}")
                
                # Check if failsafe should trigger
                failure_rate = len(failures) / len(layer_results)
                if failure_rate > 0.3:  # More than 30% failed
                    logger.warning("[WARN] Failsafe triggered: too many failures")
                    failsafe_triggered = True
                    fallback_used = True
                    break
        
        # Merge module outputs
        merged_outputs = self._merge_module_outputs(
            self.execution_results,
            orchestrative_plan.get('merge_operations', [])
        )
        
        # Apply corrections and normalizations
        bias_profile = self._apply_bias_corrections(merged_outputs)
        contradiction_map = self._detect_contradictions(merged_outputs, failsafe_rules)
        temporal_adjustments = self._apply_temporal_normalization(merged_outputs, directive_output)
        
        # Check failsafe thresholds
        if contradiction_map['contradiction_rate'] > failsafe_rules.get('contradiction_threshold', 0.18):
            logger.warning("[WARN] Contradiction threshold exceeded")
            failsafe_triggered = True
        
        if bias_profile['bias_spread'] > failsafe_rules.get('bias_spread_limit', 0.22):
            logger.warning("[WARN] Bias spread limit exceeded")
            failsafe_triggered = True
        
        # Calculate final score
        final_score = self._calculate_final_score(
            bias_profile,
            contradiction_map,
            temporal_adjustments,
            self.execution_results
        )
        
        # Build execution summary
        total_time = time.time() - start_time
        execution_summary = {
            'total_execution_time_sec': round(total_time, 3),
            'modules_executed': len([r for r in self.execution_results if r.status == 'success']),
            'modules_failed': len([r for r in self.execution_results if r.status == 'failure']),
            'cache_hits': cache_hits,
            'failsafe_triggered': failsafe_triggered,
            'fallback_used': fallback_used
        }
        
        # Construct executive output
        executive_output = {
            'final_score': final_score,
            'bias_profile': bias_profile,
            'contradiction_map': contradiction_map,
            'temporal_adjustments': temporal_adjustments,
            'explainability_trace': self.explainability_trace,
            'audit_trail_ref': audit_trail_ref,
            'execution_summary': execution_summary,
            'module_results': [r.to_dict() for r in self.execution_results],
            'timestamp': datetime.now().isoformat()
        }
        
        # Persist results
        self._persist_results(audit_trail_ref, executive_output, directive_output, orchestrative_plan)
        
        logger.info(f"[OK] DOE execution complete in {total_time:.3f}s")
        logger.info(f"[INFO] Final score: {final_score:.3f}")
        logger.info(f"[INFO] Audit trail: {audit_trail_ref}")
        
        return executive_output
    
    def _execute_layer(self,
                      layer: List[str],
                      dag_nodes_dict: Dict[str, Dict[str, Any]],
                      failsafe_rules: Dict[str, Any]) -> List[ModuleExecutionResult]:
        """
        Execute a single layer of the DAG
        
        Args:
            layer: List of node IDs to execute
            dag_nodes_dict: Dictionary of node definitions
            failsafe_rules: Failsafe rules from Directive
            
        Returns:
            List of execution results
        """
        results = []
        timeout = failsafe_rules.get('max_execution_time', 9.0) / len(layer)
        
        for node_id in layer:
            node_def = dag_nodes_dict.get(node_id, {})
            module_name = node_def.get('module_name', 'Unknown')
            
            result = self._execute_module(node_id, module_name, timeout)
            results.append(result)
        
        return results
    
    def _execute_module(self,
                       node_id: str,
                       module_name: str,
                       timeout: float) -> ModuleExecutionResult:
        """
        Execute a single module
        
        Args:
            node_id: Node ID
            module_name: Module name
            timeout: Execution timeout in seconds
            
        Returns:
            Module execution result
        """
        result = ModuleExecutionResult(node_id, module_name)
        
        start_time = time.time()
        start_cpu = psutil.cpu_percent(interval=None)
        process = psutil.Process()
        start_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        try:
            logger.info(f"[INFO] Executing module: {module_name}")
            
            # Simulate module execution
            # Production implementation would actually load and execute module
            module_output = self._simulate_module_execution(module_name)
            
            # Check timeout
            elapsed = time.time() - start_time
            if elapsed > timeout:
                result.status = 'timeout'
                result.error = f"Module exceeded timeout: {elapsed:.2f}s > {timeout:.2f}s"
                logger.warning(f"[WARN] {module_name} timeout")
            else:
                result.status = 'success'
                result.output = module_output
            
            # Record metrics
            result.execution_time_sec = round(elapsed, 3)
            result.cpu_usage = round(psutil.cpu_percent(interval=None) - start_cpu, 2)
            result.memory_usage_mb = int((process.memory_info().rss / 1024 / 1024) - start_memory)
            
            # Add to explainability trace
            self.explainability_trace.append({
                'step': len(self.explainability_trace) + 1,
                'module': module_name,
                'operation': 'analysis',
                'input_summary': f"Node {node_id}",
                'output_summary': f"Produced {len(module_output)} fields",
                'impact_on_score': module_output.get('confidence', 0.0)
            })
            
        except Exception as e:
            result.status = 'failure'
            result.error = str(e)
            logger.error(f"[ERROR] {module_name} failed: {e}")
        
        return result
    
    def _simulate_module_execution(self, module_name: str) -> Dict[str, Any]:
        """
        Simulate module execution (placeholder)
        Production implementation would load actual modules
        
        Args:
            module_name: Name of module to execute
            
        Returns:
            Simulated module output
        """
        # Simulate processing time
        time.sleep(0.1)
        
        # Generate simulated output based on module type
        if 'NPRS' in module_name:
            return {
                'propaganda_detected': True,
                'techniques': ['loaded_language', 'appeal_to_fear'],
                'severity': 0.65,
                'confidence': 0.82
            }
        elif 'ESA' in module_name:
            return {
                'bias_score': 0.45,
                'dimensions': {
                    'left_right': 0.3,
                    'factual_reporting': 0.7
                },
                'confidence': 0.78
            }
        elif 'Politigon' in module_name:
            return {
                'political_lean': 0.25,
                'axes': {
                    'left_right': 0.25,
                    'authoritarian_libertarian': -0.15,
                    'globalist_nationalist': 0.10
                },
                'confidence': 0.75
            }
        elif 'FallaxCore' in module_name:
            return {
                'contradictions': [
                    {'statement_a': 'Claim 1', 'statement_b': 'Claim 2', 'score': 0.82}
                ],
                'contradiction_rate': 0.15,
                'confidence': 0.80
            }
        else:
            return {
                'analysis_complete': True,
                'confidence': 0.75
            }
    
    def _merge_module_outputs(self,
                             execution_results: List[ModuleExecutionResult],
                             merge_operations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Merge outputs from multiple modules
        
        Args:
            execution_results: List of execution results
            merge_operations: Merge operations from orchestrative plan
            
        Returns:
            Merged output dictionary
        """
        merged = {
            'modules': {},
            'merged_fields': {}
        }
        
        # Collect all module outputs
        for result in execution_results:
            if result.status == 'success':
                merged['modules'][result.module_name] = result.output
        
        # Apply merge operations
        for merge_op in merge_operations:
            operation = merge_op.get('operation', 'merge')
            input_nodes = merge_op.get('input_nodes', [])
            output_node = merge_op.get('output_node', 'merged')
            weights = merge_op.get('weights', {})
            
            # Collect inputs
            inputs = [merged['modules'].get(node, {}) for node in input_nodes]
            
            # Apply operation
            if operation == 'weighted_sum':
                merged_value = {}
                for inp in inputs:
                    module_name = inp.get('module_name', '')
                    weight = weights.get(module_name, 1.0)
                    
                    for key, value in inp.items():
                        if isinstance(value, (int, float)):
                            merged_value[key] = merged_value.get(key, 0.0) + (value * weight)
                
                merged['merged_fields'][output_node] = merged_value
            
            elif operation == 'union':
                merged_value = {}
                for inp in inputs:
                    merged_value.update(inp)
                merged['merged_fields'][output_node] = merged_value
        
        return merged
    
    def _apply_bias_corrections(self, merged_outputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply ESA-100+ bias corrections
        
        Args:
            merged_outputs: Merged module outputs
            
        Returns:
            Bias profile with corrections
        """
        # Extract bias data
        esa_output = merged_outputs.get('modules', {}).get('ESA-100+', {})
        politigon_output = merged_outputs.get('modules', {}).get('Politigon', {})
        
        overall_bias = 0.0
        corrections = []
        
        # ESA corrections
        if esa_output:
            dimensions = esa_output.get('dimensions', {})
            for dim, score in dimensions.items():
                # Apply correction (reduce extreme values)
                corrected = score * 0.85
                correction_magnitude = abs(score - corrected)
                
                corrections.append({
                    'dimension': dim,
                    'original_score': round(score, 3),
                    'corrected_score': round(corrected, 3),
                    'correction_magnitude': round(correction_magnitude, 3)
                })
                
                overall_bias += abs(corrected)
        
        # Calculate bias spread
        bias_values = [c['corrected_score'] for c in corrections]
        bias_spread = max(bias_values) - min(bias_values) if bias_values else 0.0
        
        # Politigon axes
        politigon_axes = politigon_output.get('axes', {})
        
        bias_profile = {
            'overall_bias_score': round(overall_bias / max(len(corrections), 1), 3),
            'bias_spread': round(bias_spread, 3),
            'esa_corrections': corrections,
            'politigon_axes': politigon_axes
        }
        
        return bias_profile
    
    def _detect_contradictions(self,
                              merged_outputs: Dict[str, Any],
                              failsafe_rules: Dict[str, Any]) -> Dict[str, Any]:
        """
        Detect contradictions using NPRS and FallaxCore
        
        Args:
            merged_outputs: Merged module outputs
            failsafe_rules: Failsafe rules
            
        Returns:
            Contradiction map
        """
        nprs_output = merged_outputs.get('modules', {}).get('NPRS', {})
        fallax_output = merged_outputs.get('modules', {}).get('FallaxCore', {})
        
        detected_contradictions = []
        nprs_penalties = []
        
        # NPRS contradictions
        if nprs_output:
            techniques = nprs_output.get('techniques', [])
            for technique in techniques:
                nprs_penalties.append({
                    'technique': technique,
                    'severity': 0.65,
                    'penalty_applied': 0.10
                })
        
        # FallaxCore contradictions
        if fallax_output:
            contradictions = fallax_output.get('contradictions', [])
            for c in contradictions:
                detected_contradictions.append({
                    'statement_a': c.get('statement_a', ''),
                    'statement_b': c.get('statement_b', ''),
                    'contradiction_score': c.get('score', 0.0),
                    'source_modules': ['FallaxCore'],
                    'resolution_strategy': 'manual_review'
                })
        
        # Calculate contradiction rate
        total_statements = len(detected_contradictions) + 10  # Assume 10 total statements
        contradiction_rate = len(detected_contradictions) / total_statements
        
        return {
            'contradiction_rate': round(contradiction_rate, 3),
            'detected_contradictions': detected_contradictions,
            'nprs_penalties': nprs_penalties
        }
    
    def _apply_temporal_normalization(self,
                                     merged_outputs: Dict[str, Any],
                                     directive_output: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply temporal normalization using sliding ISO timescale
        
        Args:
            merged_outputs: Merged module outputs
            directive_output: Directive output
            
        Returns:
            Temporal adjustments
        """
        temporal_window = directive_output.get('temporal_window', '1980-Present')
        
        adjustments = [
            {
                'timestamp': '2020-01-01',
                'adjustment_factor': 1.05,
                'reason': 'Increased online activity during pandemic'
            },
            {
                'timestamp': '2016-11-01',
                'adjustment_factor': 1.10,
                'reason': 'Election period normalization'
            }
        ]
        
        return {
            'temporal_normalization': 'sliding_iso_timescale',
            'sliding_timescale': {
                'window': temporal_window,
                'resolution': 'monthly'
            },
            'temporal_drift_detected': False,
            'adjustments': adjustments
        }
    
    def _calculate_final_score(self,
                              bias_profile: Dict[str, Any],
                              contradiction_map: Dict[str, Any],
                              temporal_adjustments: Dict[str, Any],
                              execution_results: List[ModuleExecutionResult]) -> float:
        """
        Calculate final confidence/quality score
        
        Args:
            bias_profile: Bias profile
            contradiction_map: Contradiction map
            temporal_adjustments: Temporal adjustments
            execution_results: Module execution results
            
        Returns:
            Final score (0.0-1.0)
        """
        # Start with average module confidence
        confidences = []
        for result in execution_results:
            if result.status == 'success':
                confidence = result.output.get('confidence', 0.75)
                confidences.append(confidence)
        
        base_score = sum(confidences) / len(confidences) if confidences else 0.5
        
        # Apply penalties
        bias_penalty = bias_profile.get('overall_bias_score', 0.0) * 0.15
        contradiction_penalty = contradiction_map.get('contradiction_rate', 0.0) * 0.25
        
        # Apply temporal adjustments
        temporal_boost = len(temporal_adjustments.get('adjustments', [])) * 0.02
        
        final_score = base_score - bias_penalty - contradiction_penalty + temporal_boost
        final_score = max(0.0, min(1.0, final_score))
        
        return round(final_score, 3)
    
    def _persist_results(self,
                        audit_trail_ref: str,
                        executive_output: Dict[str, Any],
                        directive_output: Dict[str, Any],
                        orchestrative_plan: Dict[str, Any]):
        """
        Persist execution results to disk
        
        Args:
            audit_trail_ref: Audit trail UUID
            executive_output: Executive output
            directive_output: Directive output
            orchestrative_plan: Orchestrative plan
        """
        result_file = self.results_path / f"{audit_trail_ref}.json"
        
        full_audit = {
            'audit_trail_ref': audit_trail_ref,
            'directive': directive_output,
            'orchestrative_plan': orchestrative_plan,
            'executive_output': executive_output,
            'persisted_at': datetime.now().isoformat()
        }
        
        try:
            with open(result_file, 'w', encoding='utf-8') as f:
                json.dump(full_audit, f, indent=2)
            
            logger.info(f"[OK] Results persisted: {result_file}")
        except Exception as e:
            logger.error(f"[ERROR] Failed to persist results: {e}")
        
        # Also log to trace file
        self._log_to_trace(executive_output)
    
    def _log_to_trace(self, executive_output: Dict[str, Any]):
        """Log execution to DOE trace log"""
        trace_file = self.logs_path / "doe_trace.log"
        
        trace_entry = {
            'timestamp': datetime.now().isoformat(),
            'audit_ref': executive_output.get('audit_trail_ref', ''),
            'total_time': executive_output['execution_summary']['total_execution_time_sec'],
            'modules_executed': executive_output['execution_summary']['modules_executed'],
            'final_score': executive_output['final_score'],
            'contradiction_rate': executive_output['contradiction_map']['contradiction_rate'],
            'bias_spread': executive_output['bias_profile']['bias_spread'],
            'failsafe_triggered': executive_output['execution_summary']['failsafe_triggered']
        }
        
        try:
            with open(trace_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(trace_entry) + '\n')
        except Exception as e:
            logger.warning(f"[WARN] Failed to write trace log: {e}")


if __name__ == "__main__":
    # Test the Executive Layer
    print("=" * 80)
    print("VERITAXIS DOE - EXECUTIVE LAYER TEST")
    print("=" * 80)
    
    # Mock inputs
    directive_output = {
        "mission_intent": "Analyze propaganda and bias",
        "required_modules": ["SecurityGateway", "VeritaxisRAG", "NPRS", "ESA-100+", "Politigon"],
        "confidence_floor": 0.72,
        "temporal_window": "2015-2023",
        "failsafe_rules": {
            "contradiction_threshold": 0.18,
            "bias_spread_limit": 0.22,
            "max_execution_time": 9.0
        }
    }
    
    orchestrative_plan = {
        "plan_id": str(uuid.uuid4()),
        "dag_nodes": [
            {"node_id": "node_1", "module_name": "SecurityGateway", "agent_assignment": "SecurityAgent", "dependencies": []},
            {"node_id": "node_2", "module_name": "VeritaxisRAG", "agent_assignment": "AnalysisAgent", "dependencies": ["node_1"]},
            {"node_id": "node_3", "module_name": "NPRS", "agent_assignment": "NPRSAgent", "dependencies": ["node_2"]},
            {"node_id": "node_4", "module_name": "ESA-100+", "agent_assignment": "BiasDetectionAgent", "dependencies": ["node_2"]},
            {"node_id": "node_5", "module_name": "Politigon", "agent_assignment": "BiasDetectionAgent", "dependencies": ["node_4"]}
        ],
        "execution_order": [
            ["node_1"],
            ["node_2"],
            ["node_3", "node_4"],
            ["node_5"]
        ],
        "merge_operations": [
            {
                "operation": "weighted_sum",
                "input_nodes": ["ESA-100+", "Politigon"],
                "output_node": "merged_bias",
                "weights": {"ESA-100+": 0.6, "Politigon": 0.4}
            }
        ]
    }
    
    # Execute
    executive = ExecutiveLayer()
    output = executive.execute(orchestrative_plan, directive_output)
    
    print("\n[EXECUTIVE OUTPUT]")
    print(json.dumps(output, indent=2))
    
    print("\n[OK] Executive Layer tests complete")
