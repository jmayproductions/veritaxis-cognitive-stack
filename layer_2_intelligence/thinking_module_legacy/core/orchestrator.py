"""
Thinking Mesh Orchestrator - Central Hub for 22 Thinking Modules

Coordinates module execution, performs Bayesian fusion, arbitrates contradictions,
and generates unified forensic analysis.
"""

import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
import time

from .. import (
    # Set 1: Foundational
    QuantumThinkingModule, CriticalThinkingModule, LateralThinkingModule,
    SystemsThinkingModule, ProbabilisticThinkingModule,
    # Set 2: Advanced
    BinaryThinkingModule, RecursiveThinkingModule, DialecticalThinkingModule,
    AbductiveThinkingModule, AnalogicalThinkingModule,
    # Set 3: Forensic & Social
    SpectrumThinkingModule, NodalThinkingModule, TemporalThinkingModule,
    EthicalThinkingModule, HiveMindThinkingModule, RelationalThinkingModule,
    TributaryThinkingModule, ModularThinkingModule, InterdisciplinaryThinkingModule,
    CausalThinkingModule, AdversarialThinkingModule, ReflexiveThinkingModule
)


@dataclass
class FusionResult:
    """Result of Bayesian fusion across modules"""
    fused_beliefs: Dict[str, float]
    module_weights: Dict[str, float]
    coherence_score: float
    manipulation_score: float
    contradictions: List[Any]
    insights: List[str]
    metadata: Dict[str, Any]
    processing_time: float


class ThinkingMeshOrchestrator:
    """
    Central orchestrator for the Thinking Mesh Engine.
    
    Responsibilities:
    - Route inputs to appropriate modules
    - Perform Bayesian fusion of module outputs
    - Arbitrate contradictions
    - Dynamically adjust module weights
    - Detect cross-module manipulation
    - Generate unified forensic analysis
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        
        # Initialize all 22 modules
        self.modules = {
            # Foundational
            'quantum': QuantumThinkingModule(),
            'critical': CriticalThinkingModule(),
            'lateral': LateralThinkingModule(),
            'systems': SystemsThinkingModule(),
            'probabilistic': ProbabilisticThinkingModule(),
            # Advanced
            'binary': BinaryThinkingModule(),
            'recursive': RecursiveThinkingModule(),
            'dialectical': DialecticalThinkingModule(),
            'abductive': AbductiveThinkingModule(),
            'analogical': AnalogicalThinkingModule(),
            # Forensic & Social
            'spectrum': SpectrumThinkingModule(),
            'nodal': NodalThinkingModule(),
            'temporal': TemporalThinkingModule(),
            'ethical': EthicalThinkingModule(),
            'hive_mind': HiveMindThinkingModule(),
            'relational': RelationalThinkingModule(),
            'tributary': TributaryThinkingModule(),
            'modular': ModularThinkingModule(),
            'interdisciplinary': InterdisciplinaryThinkingModule(),
            'causal': CausalThinkingModule(),
            'adversarial': AdversarialThinkingModule(),
            'reflexive': ReflexiveThinkingModule()
        }
        
        # Initialize module weights (Bayesian fusion)
        self.module_weights = {name: 1.0 / len(self.modules) for name in self.modules}
        
        # Fusion parameters
        self.fusion_alpha = self.config.get('fusion_alpha', 0.7)  # Weight adjustment rate
        self.coherence_threshold = self.config.get('coherence_threshold', 0.85)
        self.manipulation_threshold = self.config.get('manipulation_threshold', 0.2)
        
        # History tracking
        self.execution_history = []
        
    def route_input(self, input_data: Any, context: Optional[Dict] = None, 
                   modules_to_use: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Route input to appropriate modules based on input type and context.
        
        Args:
            input_data: Raw input (text, structured data, etc.)
            context: Additional context for routing decisions
            modules_to_use: Explicit list of modules to use (optional)
            
        Returns:
            Dictionary mapping module names to their outputs
        """
        context = context or {}
        
        # If explicit modules specified, use those
        if modules_to_use:
            active_modules = {name: self.modules[name] for name in modules_to_use 
                            if name in self.modules}
        else:
            # Auto-route based on input type
            active_modules = self._auto_route(input_data, context)
        
        # Execute modules
        module_outputs = {}
        for name, module in active_modules.items():
            try:
                module.ingest(input_data, context)
                output = module.reason()
                module_outputs[name] = output
            except Exception as e:
                print(f"Warning: Module '{name}' failed: {e}")
                module_outputs[name] = None
                
        return module_outputs
    
    def _auto_route(self, input_data: Any, context: Dict) -> Dict[str, Any]:
        """
        Automatically determine which modules to activate based on input.
        
        Logic:
        - Always use: critical, probabilistic (foundational reasoning)
        - Network data → nodal, relational, hive_mind
        - Time series → temporal, causal
        - Ethical concerns → ethical, reflexive
        - Adversarial analysis → adversarial, binary
        - Creative tasks → lateral, quantum
        - Complex systems → systems, modular, interdisciplinary
        """
        active = {}
        
        # Always activate foundational modules
        active['critical'] = self.modules['critical']
        active['probabilistic'] = self.modules['probabilistic']
        
        # Check for specific data patterns
        if isinstance(input_data, dict):
            if 'nodes' in input_data or 'edges' in input_data:
                active['nodal'] = self.modules['nodal']
                active['relational'] = self.modules['relational']
            if 'agents' in input_data or 'topics' in input_data:
                active['hive_mind'] = self.modules['hive_mind']
            if 'time_series' in input_data or 'events' in input_data:
                active['temporal'] = self.modules['temporal']
                active['causal'] = self.modules['causal']
            if 'principles' in input_data or context.get('ethical_analysis'):
                active['ethical'] = self.modules['ethical']
                active['reflexive'] = self.modules['reflexive']
                
        # Context-based activation
        if context.get('adversarial_mode'):
            active['adversarial'] = self.modules['adversarial']
            active['binary'] = self.modules['binary']
        if context.get('creative_mode'):
            active['lateral'] = self.modules['lateral']
            active['quantum'] = self.modules['quantum']
        if context.get('systems_analysis'):
            active['systems'] = self.modules['systems']
            active['modular'] = self.modules['modular']
            
        return active
    
    def bayesian_fusion(self, module_outputs: Dict[str, Any]) -> FusionResult:
        """
        Perform Bayesian fusion of module outputs.
        
        Formula: c_fused,x = Σ(α_m · c_m,x)
        where α_m are adjusted based on coherence and manipulation scores.
        """
        start_time = time.time()
        
        # Extract beliefs from all modules
        all_beliefs = {}
        module_coherences = {}
        module_manipulations = {}
        all_contradictions = []
        all_insights = []
        
        for module_name, output in module_outputs.items():
            if output is None:
                continue
                
            # Extract beliefs
            beliefs = output.belief_updates if hasattr(output, 'belief_updates') else {}
            for key, value in beliefs.items():
                if key not in all_beliefs:
                    all_beliefs[key] = []
                all_beliefs[key].append((module_name, value))
            
            # Track module quality metrics
            if hasattr(output, 'metadata'):
                module_coherences[module_name] = output.metadata.get('coherence', 1.0)
                module_manipulations[module_name] = output.metadata.get('manipulation_score', 0.0)
            
            # Collect contradictions and insights
            if hasattr(output, 'contradictions'):
                all_contradictions.extend(output.contradictions)
            if hasattr(output, 'insights'):
                all_insights.extend(output.insights)
        
        # Update module weights based on performance
        self._update_weights(module_coherences, module_manipulations)
        
        # Fuse beliefs using weighted averaging
        fused_beliefs = {}
        for key, module_values in all_beliefs.items():
            weighted_sum = 0.0
            weight_total = 0.0
            
            for module_name, value in module_values:
                weight = self.module_weights.get(module_name, 0.0)
                weighted_sum += weight * value
                weight_total += weight
            
            fused_beliefs[key] = weighted_sum / weight_total if weight_total > 0 else 0.5
        
        # Calculate overall coherence
        coherence = self._calculate_coherence(all_beliefs, fused_beliefs)
        
        # Calculate overall manipulation score
        manipulation = np.mean(list(module_manipulations.values())) if module_manipulations else 0.0
        
        processing_time = time.time() - start_time
        
        result = FusionResult(
            fused_beliefs=fused_beliefs,
            module_weights=self.module_weights.copy(),
            coherence_score=coherence,
            manipulation_score=manipulation,
            contradictions=all_contradictions,
            insights=all_insights,
            metadata={
                'active_modules': list(module_outputs.keys()),
                'module_coherences': module_coherences,
                'module_manipulations': module_manipulations
            },
            processing_time=processing_time
        )
        
        self.execution_history.append(result)
        return result
    
    def _update_weights(self, coherences: Dict[str, float], 
                       manipulations: Dict[str, float]) -> None:
        """
        Dynamically adjust module weights based on performance.
        
        Formula: α_m^(t+1) = α_m^(t) · (1 - H_m) / (1 + Σ H_m)
        where H_m is entropy/manipulation score
        """
        # Calculate adjustment factors
        adjustments = {}
        total_adjustment = 0.0
        
        for module_name in self.module_weights:
            coherence = coherences.get(module_name, 1.0)
            manipulation = manipulations.get(module_name, 0.0)
            
            # Higher coherence = higher weight, higher manipulation = lower weight
            adjustment = coherence * (1.0 - manipulation)
            adjustments[module_name] = adjustment
            total_adjustment += adjustment
        
        # Normalize adjustments
        if total_adjustment > 0:
            for module_name in self.module_weights:
                current_weight = self.module_weights[module_name]
                new_adjustment = adjustments[module_name] / total_adjustment
                
                # Smoothly update weight
                self.module_weights[module_name] = (
                    (1 - self.fusion_alpha) * current_weight +
                    self.fusion_alpha * new_adjustment
                )
    
    def _calculate_coherence(self, all_beliefs: Dict[str, List[Tuple[str, float]]],
                            fused_beliefs: Dict[str, float]) -> float:
        """
        Calculate coherence as consistency across module outputs.
        
        Formula: C = 1 - (1/N) · Σ Var(c_m,x)
        """
        if not all_beliefs:
            return 1.0
        
        variances = []
        for key, module_values in all_beliefs.items():
            values = [v for _, v in module_values]
            if len(values) > 1:
                variances.append(np.var(values))
        
        avg_variance = np.mean(variances) if variances else 0.0
        coherence = 1.0 - min(avg_variance, 1.0)
        
        return coherence
    
    def arbitrate_contradictions(self, fusion_result: FusionResult) -> Dict[str, Any]:
        """
        Arbitrate contradictions using module confidence and coherence.
        
        Returns resolutions and recommendations.
        """
        if not fusion_result.contradictions:
            return {'resolutions': [], 'recommendations': []}
        
        resolutions = []
        recommendations = []
        
        for contradiction in fusion_result.contradictions:
            # Extract contradiction details
            claim1 = contradiction.claim1 if hasattr(contradiction, 'claim1') else None
            claim2 = contradiction.claim2 if hasattr(contradiction, 'claim2') else None
            severity = contradiction.severity if hasattr(contradiction, 'severity') else 0.5
            
            if severity > 0.7:
                recommendations.append(
                    f"High-severity contradiction detected: {claim1} vs {claim2}. "
                    "Manual review recommended."
                )
            
            # Use module weights to resolve
            resolution = {
                'contradiction': f"{claim1} vs {claim2}",
                'severity': severity,
                'recommended_belief': self._resolve_contradiction(
                    fusion_result.fused_beliefs, claim1, claim2
                ),
                'confidence': fusion_result.coherence_score
            }
            resolutions.append(resolution)
        
        return {
            'resolutions': resolutions,
            'recommendations': recommendations
        }
    
    def _resolve_contradiction(self, fused_beliefs: Dict[str, float],
                              claim1: str, claim2: str) -> str:
        """Resolve contradiction by selecting higher-confidence claim"""
        conf1 = fused_beliefs.get(claim1, 0.5)
        conf2 = fused_beliefs.get(claim2, 0.5)
        
        return claim1 if conf1 >= conf2 else claim2
    
    def generate_forensic_report(self, fusion_result: FusionResult) -> str:
        """
        Generate comprehensive forensic analysis report.
        """
        report = []
        report.append("=" * 80)
        report.append("FORENSIC ANALYSIS REPORT")
        report.append("=" * 80)
        report.append(f"Processing Time: {fusion_result.processing_time:.4f}s")
        report.append(f"Active Modules: {len(fusion_result.metadata['active_modules'])}")
        report.append(f"Overall Coherence: {fusion_result.coherence_score:.3f}")
        report.append(f"Manipulation Score: {fusion_result.manipulation_score:.3f}")
        report.append("")
        
        # Fused beliefs
        report.append("FUSED BELIEFS:")
        report.append("-" * 80)
        for key, value in sorted(fusion_result.fused_beliefs.items(), 
                                key=lambda x: x[1], reverse=True):
            report.append(f"  {key}: {value:.3f}")
        report.append("")
        
        # Module weights
        report.append("MODULE WEIGHTS:")
        report.append("-" * 80)
        for module, weight in sorted(fusion_result.module_weights.items(),
                                    key=lambda x: x[1], reverse=True):
            report.append(f"  {module}: {weight:.3f}")
        report.append("")
        
        # Insights
        if fusion_result.insights:
            report.append("KEY INSIGHTS:")
            report.append("-" * 80)
            for insight in fusion_result.insights[:10]:  # Top 10
                report.append(f"  • {insight}")
            report.append("")
        
        # Contradictions
        if fusion_result.contradictions:
            report.append(f"CONTRADICTIONS DETECTED: {len(fusion_result.contradictions)}")
            report.append("-" * 80)
            arbitration = self.arbitrate_contradictions(fusion_result)
            for resolution in arbitration['resolutions'][:5]:  # Top 5
                report.append(f"  • {resolution['contradiction']}")
                report.append(f"    Severity: {resolution['severity']:.2f}")
                report.append(f"    Recommended: {resolution['recommended_belief']}")
            report.append("")
        
        # Alerts
        report.append("ALERTS:")
        report.append("-" * 80)
        if fusion_result.coherence_score < self.coherence_threshold:
            report.append(f"  ⚠ LOW COHERENCE: {fusion_result.coherence_score:.3f}")
        if fusion_result.manipulation_score > self.manipulation_threshold:
            report.append(f"  ⚠ HIGH MANIPULATION: {fusion_result.manipulation_score:.3f}")
        if not fusion_result.contradictions and fusion_result.coherence_score >= self.coherence_threshold:
            report.append("  ✓ No critical issues detected")
        
        report.append("=" * 80)
        
        return "\n".join(report)
    
    def run_forensic_analysis(self, input_data: Any, context: Optional[Dict] = None,
                             modules_to_use: Optional[List[str]] = None) -> FusionResult:
        """
        Complete end-to-end forensic analysis pipeline.
        
        1. Route input to modules
        2. Execute modules
        3. Perform Bayesian fusion
        4. Arbitrate contradictions
        5. Generate report
        """
        # Route and execute
        module_outputs = self.route_input(input_data, context, modules_to_use)
        
        # Fuse results
        fusion_result = self.bayesian_fusion(module_outputs)
        
        # Generate report
        report = self.generate_forensic_report(fusion_result)
        fusion_result.metadata['report'] = report
        
        return fusion_result
