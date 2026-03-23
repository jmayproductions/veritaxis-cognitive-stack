"""
Neuro-Symbolic Adapter
=======================

Adapter for neuro-symbolic reasoning functionality from llm_logic.

This adapter implements the INeuroSymbolicReasoner protocol and provides lazy loading
of hybrid neural-symbolic reasoning capabilities.

Usage:
    from S_TIER_LLM_CORE.adapters import NeuroSymbolicAdapter
    
    adapter = NeuroSymbolicAdapter()
    if adapter.is_available():
        rules = adapter.extract_symbolic_rules(examples, target)
"""

from typing import Dict, List, Any, Optional
import logging

from .base import BaseAdapter, DependencyNotFoundError, InitializationError
from ..interfaces.reasoning import INeuroSymbolicReasoner, SymbolicRule

logger = logging.getLogger(__name__)


class NeuroSymbolicAdapter(BaseAdapter):
    """
    Adapter for neuro-symbolic reasoning from llm_logic.
    
    Implements INeuroSymbolicReasoner protocol with lazy loading.
    """
    
    def _get_module_name(self) -> str:
        """Return module name for error messages"""
        return "llm_logic.neuro_symbolic"
    
    def _load_implementation(self):
        """
        Load neuro-symbolic implementation from llm_logic.
        
        Returns:
            NeuroSymbolicReasoner instance
        
        Raises:
            DependencyNotFoundError: If llm_logic not installed
            InitializationError: If instantiation fails
        """
        try:
            from llm_logic.neuro_symbolic import NeuroSymbolicReasoner
        except ImportError as e:
            raise DependencyNotFoundError(
                message=str(e),
                module_name=self._get_module_name(),
                install_cmd="pip install llm_logic",
            )
        
        try:
            return NeuroSymbolicReasoner(**self.get_config())
        except Exception as e:
            raise InitializationError(
                message=f"Failed to initialize NeuroSymbolicReasoner",
                original_error=e,
            )
    
    # ═══════════════════════════════════════════════════════════════════════
    # INeuroSymbolicReasoner Protocol Implementation
    # ═══════════════════════════════════════════════════════════════════════
    
    def extract_symbolic_rules(
        self,
        examples: List[Dict[str, Any]],
        target_variable: str,
        max_rules: int = 10,
    ) -> List[SymbolicRule]:
        """
        Extract symbolic rules from examples using neural learning.
        
        Args:
            examples: Training examples
            target_variable: Variable to predict
            max_rules: Maximum number of rules to extract
        
        Returns:
            List of extracted symbolic rules
        
        Raises:
            DependencyNotFoundError: If llm_logic not installed
        """
        impl = self._get_implementation()
        
        result = impl.extract_symbolic_rules(
            examples=examples,
            target_variable=target_variable,
            max_rules=max_rules,
        )
        
        # Convert to S_TIER SymbolicRule structures
        rules = []
        for r in result:
            if isinstance(r, dict):
                rules.append(SymbolicRule(
                    rule_id=r.get("rule_id", f"rule_{len(rules)}"),
                    condition=r.get("condition", ""),
                    action=r.get("action", ""),
                    confidence=r.get("confidence", 0.0),
                    metadata=r.get("metadata", {}),
                ))
            else:
                # Already SymbolicRule object
                rules.append(r)
        
        return rules
    
    def apply_symbolic_reasoning(
        self,
        rules: List[SymbolicRule],
        input_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Apply symbolic rules to input data.
        
        Args:
            rules: Symbolic rules to apply
            input_data: Input data to reason over
        
        Returns:
            Reasoning result with inferred values
        
        Raises:
            DependencyNotFoundError: If llm_logic not installed
        """
        impl = self._get_implementation()
        
        # Convert SymbolicRule to dict for llm_logic
        rules_dict = [
            {
                "rule_id": r.rule_id,
                "condition": r.condition,
                "action": r.action,
                "confidence": r.confidence,
                "metadata": r.metadata,
            }
            for r in rules
        ]
        
        return impl.apply_symbolic_reasoning(
            rules=rules_dict,
            input_data=input_data,
        )
    
    def neural_pattern_matching(
        self,
        pattern: str,
        candidates: List[str],
        context: Optional[Dict[str, Any]] = None,
    ) -> List[tuple[str, float]]:
        """
        Match pattern against candidates using neural similarity.
        
        Args:
            pattern: Pattern to match
            candidates: Candidate strings to match against
            context: Optional context for matching
        
        Returns:
            List of (candidate, similarity_score) tuples, sorted by score
        
        Raises:
            DependencyNotFoundError: If llm_logic not installed
        """
        impl = self._get_implementation()
        
        return impl.neural_pattern_matching(
            pattern=pattern,
            candidates=candidates,
            context=context or {},
        )
    
    def verify_logical_consistency(
        self,
        rules: List[SymbolicRule],
        facts: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Verify logical consistency of rules with facts.
        
        Args:
            rules: Symbolic rules to verify
            facts: Known facts
        
        Returns:
            Verification result with conflicts and consistency score
        
        Raises:
            DependencyNotFoundError: If llm_logic not installed
        """
        impl = self._get_implementation()
        
        # Convert SymbolicRule to dict for llm_logic
        rules_dict = [
            {
                "rule_id": r.rule_id,
                "condition": r.condition,
                "action": r.action,
                "confidence": r.confidence,
                "metadata": r.metadata,
            }
            for r in rules
        ]
        
        return impl.verify_logical_consistency(
            rules=rules_dict,
            facts=facts,
        )
