"""
Causal Reasoning Adapter
=========================

Adapter for causal reasoning functionality from llm_logic.

This adapter implements the ICausalReasoner protocol and provides lazy loading
of the llm_logic.causal_reasoning module. If llm_logic is not installed,
operations will fail gracefully with helpful error messages.

Usage:
    from S_TIER_LLM_CORE.adapters import CausalReasonerAdapter
    
    adapter = CausalReasonerAdapter()
    if adapter.is_available():
        graph = adapter.discover_causal_graph(observations, variables)
"""

from typing import Dict, List, Any, Optional
import logging

from .base import BaseAdapter, DependencyNotFoundError, InitializationError
from ..interfaces.reasoning import ICausalReasoner, CausalGraph

logger = logging.getLogger(__name__)


class CausalReasonerAdapter(BaseAdapter):
    """
    Adapter for llm_logic causal reasoning.
    
    Implements ICausalReasoner protocol with lazy loading of llm_logic.
    """
    
    def _get_module_name(self) -> str:
        """Return module name for error messages"""
        return "llm_logic.causal_reasoning"
    
    def _load_implementation(self):
        """
        Load causal reasoning implementation from llm_logic.
        
        Returns:
            CausalReasoner instance
        
        Raises:
            DependencyNotFoundError: If llm_logic not installed
            InitializationError: If instantiation fails
        """
        try:
            from llm_logic.causal_reasoning import CausalReasoner
        except ImportError as e:
            raise DependencyNotFoundError(
                message=str(e),
                module_name=self._get_module_name(),
                install_cmd="pip install llm_logic",
            )
        
        try:
            return CausalReasoner(**self.get_config())
        except Exception as e:
            raise InitializationError(
                message=f"Failed to initialize CausalReasoner",
                original_error=e,
            )
    
    # ═══════════════════════════════════════════════════════════════════════
    # ICausalReasoner Protocol Implementation
    # ═══════════════════════════════════════════════════════════════════════
    
    def discover_causal_graph(
        self,
        observations: List[Dict[str, Any]],
        variables: List[str],
        constraints: Optional[Dict[str, Any]] = None,
    ) -> CausalGraph:
        """
        Discover causal relationships from observations.
        
        Args:
            observations: Historical data points
            variables: Variables to consider
            constraints: Known constraints or domain knowledge
        
        Returns:
            Inferred causal graph
        
        Raises:
            DependencyNotFoundError: If llm_logic not installed
        """
        impl = self._get_implementation()
        
        # Call llm_logic implementation
        result = impl.discover_causal_graph(
            observations=observations,
            variables=variables,
            constraints=constraints or {},
        )
        
        # Convert to S_TIER CausalGraph structure
        return CausalGraph(
            nodes=result.get("nodes", variables),
            edges=result.get("edges", []),
            edge_weights=result.get("edge_weights", {}),
            metadata=result.get("metadata", {}),
        )
    
    def estimate_intervention_effect(
        self,
        graph: CausalGraph,
        intervention: Dict[str, Any],
        outcome_variable: str,
    ) -> Dict[str, float]:
        """
        Estimate effect of intervention.
        
        Args:
            graph: Causal graph
            intervention: Variables to intervene on and their values
            outcome_variable: Variable to measure effect on
        
        Returns:
            Distribution of outcome variable after intervention
        
        Raises:
            DependencyNotFoundError: If llm_logic not installed
        """
        impl = self._get_implementation()
        
        # Convert CausalGraph to dict for llm_logic
        graph_dict = {
            "nodes": graph.nodes,
            "edges": graph.edges,
            "edge_weights": graph.edge_weights,
            "metadata": graph.metadata,
        }
        
        return impl.estimate_intervention_effect(
            graph=graph_dict,
            intervention=intervention,
            outcome_variable=outcome_variable,
        )
    
    def counterfactual_reasoning(
        self,
        graph: CausalGraph,
        observed_data: Dict[str, Any],
        counterfactual_condition: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Perform counterfactual reasoning.
        
        Args:
            graph: Causal graph
            observed_data: What actually happened
            counterfactual_condition: What if this had been different?
        
        Returns:
            Predicted outcome under counterfactual
        
        Raises:
            DependencyNotFoundError: If llm_logic not installed
        """
        impl = self._get_implementation()
        
        # Convert CausalGraph to dict for llm_logic
        graph_dict = {
            "nodes": graph.nodes,
            "edges": graph.edges,
            "edge_weights": graph.edge_weights,
            "metadata": graph.metadata,
        }
        
        return impl.counterfactual_reasoning(
            graph=graph_dict,
            observed_data=observed_data,
            counterfactual_condition=counterfactual_condition,
        )
    
    def identify_confounders(
        self,
        graph: CausalGraph,
        treatment: str,
        outcome: str,
    ) -> List[str]:
        """
        Identify confounding variables.
        
        Args:
            graph: Causal graph
            treatment: Treatment variable
            outcome: Outcome variable
        
        Returns:
            List of confounding variables
        
        Raises:
            DependencyNotFoundError: If llm_logic not installed
        """
        impl = self._get_implementation()
        
        # Convert CausalGraph to dict for llm_logic
        graph_dict = {
            "nodes": graph.nodes,
            "edges": graph.edges,
            "edge_weights": graph.edge_weights,
            "metadata": graph.metadata,
        }
        
        return impl.identify_confounders(
            graph=graph_dict,
            treatment=treatment,
            outcome=outcome,
        )
