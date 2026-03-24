# -*- coding: utf-8 -*-
"""
DOE Manager - Veritaxis DOE Integration
Coordinates Directive-Orchestrative-Executive workflow
"""

import json
import time
from typing import Dict, List, Any, Optional
from pathlib import Path
import logging

from .Directive import DirectiveLayer
from .Orchestrative import OrchestrativeLayer
from .Executive import ExecutiveLayer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(asctime)s - %(name)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DOEManager:
    """
    DOE Manager: Coordinates full Directive-Orchestrative-Executive workflow
    
    This is the main entry point for DOE analysis. It:
    - Initializes all three layers
    - Coordinates data flow between layers
    - Handles failsafe escalation
    - Provides simple API for consumers
    """
    
    def __init__(self,
                 rag_store_path: Optional[str] = None,
                 agent_pool_path: Optional[str] = None,
                 modules_path: Optional[str] = None,
                 cache_dir: Optional[str] = None,
                 results_path: Optional[str] = None,
                 logs_path: Optional[str] = None):
        """
        Initialize DOE Manager
        
        Args:
            rag_store_path: Path to RAG knowledge store
            agent_pool_path: Path to agent pool
            modules_path: Path to Veritaxis modules
            cache_dir: Cache directory
            results_path: Results storage path
            logs_path: Logs path
        """
        logger.info("=" * 80)
        logger.info("VERITAXIS DOE MANAGER - INITIALIZATION")
        logger.info("=" * 80)
        
        # Initialize layers
        self.directive = DirectiveLayer(
            rag_store_path=rag_store_path,
            cache_dir=cache_dir
        )
        
        self.orchestrative = OrchestrativeLayer(
            agent_pool_path=agent_pool_path,
            cache_dir=cache_dir
        )
        
        self.executive = ExecutiveLayer(
            modules_path=modules_path,
            results_path=results_path,
            logs_path=logs_path
        )
        
        self.failsafe_agent_path = "veritaxis/agents/FailsafeAgent.py"
        
        logger.info("[OK] DOE Manager initialized successfully")
        logger.info("=" * 80)
    
    def analyze(self,
                user_query: str,
                evidence_set: Optional[List[Dict[str, Any]]] = None,
                module_constraints: Optional[Dict[str, Any]] = None,
                time_bounds: Optional[Dict[str, str]] = None,
                risk_threshold: float = 0.15,
                resource_constraints: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Run full DOE analysis
        
        Args:
            user_query: User's investigation query
            evidence_set: Optional evidence documents
            module_constraints: Constraints on module selection
            time_bounds: Temporal bounds for analysis
            risk_threshold: Acceptable risk level
            resource_constraints: Resource constraints for execution
            
        Returns:
            Complete DOE analysis result
        """
        start_time = time.time()
        
        logger.info("=" * 80)
        logger.info("VERITAXIS DOE ANALYSIS - START")
        logger.info("=" * 80)
        logger.info(f"Query: {user_query[:100]}...")
        
        try:
            # PHASE 1: DIRECTIVE
            logger.info("\n[PHASE 1/3] DIRECTIVE LAYER")
            logger.info("-" * 80)
            
            directive_output = self.directive.process(
                user_query=user_query,
                evidence_set=evidence_set,
                module_constraints=module_constraints,
                time_bounds=time_bounds,
                risk_threshold=risk_threshold
            )
            
            logger.info(f"[OK] Directive complete: {len(directive_output['required_modules'])} modules selected")
            
            # PHASE 2: ORCHESTRATIVE
            logger.info("\n[PHASE 2/3] ORCHESTRATIVE LAYER")
            logger.info("-" * 80)
            
            orchestrative_plan = self.orchestrative.build_plan(
                directive_output=directive_output,
                resource_constraints=resource_constraints
            )
            
            logger.info(f"[OK] Orchestrative plan complete: {len(orchestrative_plan['execution_order'])} layers")
            
            # PHASE 3: EXECUTIVE
            logger.info("\n[PHASE 3/3] EXECUTIVE LAYER")
            logger.info("-" * 80)
            
            executive_output = self.executive.execute(
                orchestrative_plan=orchestrative_plan,
                directive_output=directive_output
            )
            
            logger.info(f"[OK] Executive complete: score={executive_output['final_score']:.3f}")
            
            # Check failsafe conditions
            failsafe_triggered = executive_output['execution_summary']['failsafe_triggered']
            
            if failsafe_triggered:
                logger.warning("\n[WARN] FAILSAFE TRIGGERED - Attempting recovery...")
                executive_output = self._handle_failsafe(
                    directive_output,
                    orchestrative_plan,
                    executive_output
                )
            
            # Build complete result
            total_time = time.time() - start_time
            
            result = {
                'status': 'success',
                'doe_output': executive_output,
                'directive_summary': {
                    'mission_intent': directive_output['mission_intent'],
                    'modules_selected': directive_output['required_modules'],
                    'confidence_floor': directive_output['confidence_floor'],
                    'ambiguity_score': directive_output['ambiguity_score']
                },
                'orchestrative_summary': {
                    'plan_id': orchestrative_plan['plan_id'],
                    'estimated_time': orchestrative_plan['estimated_total_time'],
                    'critical_path_length': len(orchestrative_plan['critical_path'])
                },
                'total_analysis_time_sec': round(total_time, 3),
                'timestamp': executive_output['timestamp']
            }
            
            logger.info("\n" + "=" * 80)
            logger.info("VERITAXIS DOE ANALYSIS - COMPLETE")
            logger.info("=" * 80)
            logger.info(f"Total time: {total_time:.3f}s")
            logger.info(f"Final score: {executive_output['final_score']:.3f}")
            logger.info(f"Audit ref: {executive_output['audit_trail_ref']}")
            logger.info("=" * 80 + "\n")
            
            return result
            
        except Exception as e:
            logger.error(f"[ERROR] DOE analysis failed: {e}")
            
            return {
                'status': 'error',
                'error': str(e),
                'timestamp': time.time()
            }
    
    def _handle_failsafe(self,
                        directive_output: Dict[str, Any],
                        orchestrative_plan: Dict[str, Any],
                        executive_output: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle failsafe escalation
        
        Args:
            directive_output: Directive output
            orchestrative_plan: Orchestrative plan
            executive_output: Executive output that triggered failsafe
            
        Returns:
            Updated executive output (potentially from fallback pipeline)
        """
        failsafe_rules = directive_output.get('failsafe_rules', {})
        fallback_mode = failsafe_rules.get('fallback_mode', 'minimal')
        
        logger.info(f"[INFO] Executing failsafe strategy: {fallback_mode}")
        
        if fallback_mode == 'minimal':
            # Retry with minimal pipeline (NPRS + Politigon only)
            logger.info("[INFO] Retrying with minimal pipeline...")
            
            minimal_directive = directive_output.copy()
            minimal_directive['required_modules'] = ['SecurityGateway', 'VeritaxisRAG', 'NPRS', 'Politigon']
            
            minimal_plan = self.orchestrative.build_plan(minimal_directive)
            minimal_output = self.executive.execute(minimal_plan, minimal_directive)
            
            # Mark as fallback
            minimal_output['execution_summary']['fallback_used'] = True
            minimal_output['fallback_reason'] = 'failsafe_triggered'
            
            logger.info("[OK] Minimal pipeline completed")
            
            return minimal_output
        
        elif fallback_mode == 'standard':
            # Retry with relaxed thresholds
            logger.info("[INFO] Retrying with relaxed thresholds...")
            
            relaxed_directive = directive_output.copy()
            relaxed_directive['failsafe_rules']['contradiction_threshold'] = 0.25
            relaxed_directive['failsafe_rules']['bias_spread_limit'] = 0.30
            
            relaxed_plan = orchestrative_plan  # Reuse plan
            relaxed_output = self.executive.execute(relaxed_plan, relaxed_directive)
            
            relaxed_output['execution_summary']['fallback_used'] = True
            relaxed_output['fallback_reason'] = 'relaxed_thresholds'
            
            logger.info("[OK] Standard pipeline with relaxed thresholds completed")
            
            return relaxed_output
        
        else:
            # Full mode - just log and continue
            logger.warning("[WARN] Failsafe triggered but continuing with full results")
            executive_output['failsafe_action'] = 'logged_only'
            return executive_output
    
    def validate_result(self, doe_output: Dict[str, Any]) -> bool:
        """
        Validate DOE result against success criteria
        
        Args:
            doe_output: DOE analysis output
            
        Returns:
            True if result is valid
        """
        exec_summary = doe_output.get('execution_summary', {})
        contradiction_map = doe_output.get('contradiction_map', {})
        bias_profile = doe_output.get('bias_profile', {})
        
        # Check execution time
        if exec_summary.get('total_execution_time_sec', 99) > 9.0:
            logger.warning("[WARN] Validation failed: execution time exceeded")
            return False
        
        # Check contradiction rate
        if contradiction_map.get('contradiction_rate', 1.0) > 0.20:
            logger.warning("[WARN] Validation failed: contradiction rate too high")
            return False
        
        # Check bias spread
        if bias_profile.get('bias_spread', 1.0) > 0.25:
            logger.warning("[WARN] Validation failed: bias spread too high")
            return False
        
        # Check confidence
        if doe_output.get('final_score', 0.0) < 0.72:
            logger.warning("[WARN] Validation failed: confidence below floor")
            return False
        
        # Check audit trail
        if not doe_output.get('audit_trail_ref'):
            logger.warning("[WARN] Validation failed: no audit trail")
            return False
        
        logger.info("[OK] DOE result validation passed")
        return True
    
    def get_summary(self, doe_output: Dict[str, Any]) -> str:
        """
        Generate human-readable summary of DOE analysis
        
        Args:
            doe_output: DOE analysis output
            
        Returns:
            Summary string
        """
        summary_lines = [
            "=" * 80,
            "VERITAXIS DOE ANALYSIS SUMMARY",
            "=" * 80,
            "",
            f"Final Score: {doe_output.get('final_score', 0.0):.3f}",
            f"Execution Time: {doe_output['execution_summary']['total_execution_time_sec']:.3f}s",
            f"Modules Executed: {doe_output['execution_summary']['modules_executed']}",
            f"Modules Failed: {doe_output['execution_summary']['modules_failed']}",
            "",
            "BIAS PROFILE:",
            f"  Overall Bias: {doe_output['bias_profile']['overall_bias_score']:.3f}",
            f"  Bias Spread: {doe_output['bias_profile']['bias_spread']:.3f}",
            "",
            "CONTRADICTION ANALYSIS:",
            f"  Contradiction Rate: {doe_output['contradiction_map']['contradiction_rate']:.3f}",
            f"  Contradictions Found: {len(doe_output['contradiction_map']['detected_contradictions'])}",
            "",
            f"Failsafe Triggered: {'Yes' if doe_output['execution_summary']['failsafe_triggered'] else 'No'}",
            f"Fallback Used: {'Yes' if doe_output['execution_summary']['fallback_used'] else 'No'}",
            "",
            f"Audit Trail: {doe_output.get('audit_trail_ref', 'N/A')}",
            "=" * 80
        ]
        
        return "\n".join(summary_lines)


# Convenience function
def run_doe_analysis(user_query: str, **kwargs) -> Dict[str, Any]:
    """
    Convenience function to run DOE analysis
    
    Args:
        user_query: User query
        **kwargs: Additional arguments
        
    Returns:
        DOE analysis result
    """
    manager = DOEManager()
    return manager.analyze(user_query, **kwargs)


if __name__ == "__main__":
    # Test DOE Manager
    print("\n" * 2)
    
    # Test Case 1: Simple query
    result1 = run_doe_analysis("Analyze this article for propaganda and bias")
    
    print("\n[RESULT 1 - Simple Query]")
    print(json.dumps(result1, indent=2))
    
    # Test Case 2: Complex query with constraints
    result2 = run_doe_analysis(
        "Compare narratives about climate policy from 2015-2023 for bias and contradictions",
        time_bounds={"start_date": "2015-01-01", "end_date": "2023-12-31"},
        risk_threshold=0.10,
        module_constraints={"max_modules": 10}
    )
    
    print("\n[RESULT 2 - Complex Query]")
    print(json.dumps(result2, indent=2))
    
    # Validate results
    manager = DOEManager()
    
    if result1['status'] == 'success':
        is_valid = manager.validate_result(result1['doe_output'])
        print(f"\n[VALIDATION] Result 1 valid: {is_valid}")
        
        print("\n[SUMMARY]")
        print(manager.get_summary(result1['doe_output']))
    
    print("\n[OK] DOE Manager tests complete\n")
