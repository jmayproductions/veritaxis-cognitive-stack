"""
Meta-Learning Adapter
=====================

Adapter for meta-learning functionality from llm_logic.

This adapter implements the IMetaLearner protocol and provides lazy loading
of meta-learning capabilities including few-shot learning, task adaptation,
and knowledge transfer.

Usage:
    from S_TIER_LLM_CORE.adapters import MetaLearningAdapter
    
    adapter = MetaLearningAdapter()
    if adapter.is_available():
        adapter.learn_from_tasks(tasks)
"""

from typing import Dict, List, Any, Optional
import logging

from .base import BaseAdapter, DependencyNotFoundError, InitializationError
from ..interfaces.reasoning import IMetaLearner, LearningTask

logger = logging.getLogger(__name__)


class MetaLearningAdapter(BaseAdapter):
    """
    Adapter for meta-learning from llm_logic.
    
    Implements IMetaLearner protocol with lazy loading.
    """
    
    def _get_module_name(self) -> str:
        """Return module name for error messages"""
        return "llm_logic.meta_learning"
    
    def _load_implementation(self):
        """
        Load meta-learning implementation from llm_logic.
        
        Returns:
            MetaLearner instance
        
        Raises:
            DependencyNotFoundError: If llm_logic not installed
            InitializationError: If instantiation fails
        """
        try:
            from llm_logic.meta_learning import MetaLearner
        except ImportError as e:
            raise DependencyNotFoundError(
                message=str(e),
                module_name=self._get_module_name(),
                install_cmd="pip install llm_logic",
            )
        
        try:
            return MetaLearner(**self.get_config())
        except Exception as e:
            raise InitializationError(
                message=f"Failed to initialize MetaLearner",
                original_error=e,
            )
    
    # ═══════════════════════════════════════════════════════════════════════
    # IMetaLearner Protocol Implementation
    # ═══════════════════════════════════════════════════════════════════════
    
    def learn_from_tasks(
        self,
        tasks: List[LearningTask],
        meta_objective: str = "generalization",
    ) -> Dict[str, Any]:
        """
        Learn meta-knowledge from multiple tasks.
        
        Args:
            tasks: List of learning tasks
            meta_objective: Meta-learning objective ("generalization", "adaptation", "transfer")
        
        Returns:
            Meta-learning result with learned representations
        
        Raises:
            DependencyNotFoundError: If llm_logic not installed
        """
        impl = self._get_implementation()
        
        # Convert LearningTask to dict for llm_logic
        tasks_dict = [
            {
                "task_id": t.task_id,
                "description": t.description,
                "examples": t.examples,
                "task_type": t.task_type,
                "metadata": t.metadata,
            }
            for t in tasks
        ]
        
        return impl.learn_from_tasks(
            tasks=tasks_dict,
            meta_objective=meta_objective,
        )
    
    def adapt_to_new_task(
        self,
        task: LearningTask,
        num_shots: int = 5,
        adaptation_steps: int = 10,
    ) -> Dict[str, Any]:
        """
        Quickly adapt to a new task using meta-learned knowledge.
        
        Args:
            task: New task to adapt to
            num_shots: Number of examples for few-shot learning
            adaptation_steps: Number of adaptation iterations
        
        Returns:
            Adaptation result with performance metrics
        
        Raises:
            DependencyNotFoundError: If llm_logic not installed
        """
        impl = self._get_implementation()
        
        # Convert LearningTask to dict
        task_dict = {
            "task_id": task.task_id,
            "description": task.description,
            "examples": task.examples,
            "task_type": task.task_type,
            "metadata": task.metadata,
        }
        
        return impl.adapt_to_new_task(
            task=task_dict,
            num_shots=num_shots,
            adaptation_steps=adaptation_steps,
        )
    
    def transfer_knowledge(
        self,
        source_tasks: List[LearningTask],
        target_task: LearningTask,
        transfer_strategy: str = "feature-based",
    ) -> Dict[str, Any]:
        """
        Transfer knowledge from source tasks to target task.
        
        Args:
            source_tasks: Tasks to transfer knowledge from
            target_task: Task to transfer knowledge to
            transfer_strategy: Transfer strategy ("feature-based", "model-based", "instance-based")
        
        Returns:
            Transfer result with improvement metrics
        
        Raises:
            DependencyNotFoundError: If llm_logic not installed
        """
        impl = self._get_implementation()
        
        # Convert tasks to dict
        source_dict = [
            {
                "task_id": t.task_id,
                "description": t.description,
                "examples": t.examples,
                "task_type": t.task_type,
                "metadata": t.metadata,
            }
            for t in source_tasks
        ]
        
        target_dict = {
            "task_id": target_task.task_id,
            "description": target_task.description,
            "examples": target_task.examples,
            "task_type": target_task.task_type,
            "metadata": target_task.metadata,
        }
        
        return impl.transfer_knowledge(
            source_tasks=source_dict,
            target_task=target_dict,
            transfer_strategy=transfer_strategy,
        )
    
    def estimate_task_similarity(
        self,
        task1: LearningTask,
        task2: LearningTask,
    ) -> float:
        """
        Estimate similarity between two tasks.
        
        Args:
            task1: First task
            task2: Second task
        
        Returns:
            Similarity score (0.0 to 1.0)
        
        Raises:
            DependencyNotFoundError: If llm_logic not installed
        """
        impl = self._get_implementation()
        
        # Convert tasks to dict
        task1_dict = {
            "task_id": task1.task_id,
            "description": task1.description,
            "examples": task1.examples,
            "task_type": task1.task_type,
            "metadata": task1.metadata,
        }
        
        task2_dict = {
            "task_id": task2.task_id,
            "description": task2.description,
            "examples": task2.examples,
            "task_type": task2.task_type,
            "metadata": task2.metadata,
        }
        
        return impl.estimate_task_similarity(
            task1=task1_dict,
            task2=task2_dict,
        )
    
    def select_best_initialization(
        self,
        task: LearningTask,
        candidate_initializations: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        Select best initialization for a task from candidates.
        
        Args:
            task: Task to initialize for
            candidate_initializations: Candidate initialization strategies
        
        Returns:
            Best initialization with rationale
        
        Raises:
            DependencyNotFoundError: If llm_logic not installed
        """
        impl = self._get_implementation()
        
        # Convert task to dict
        task_dict = {
            "task_id": task.task_id,
            "description": task.description,
            "examples": task.examples,
            "task_type": task.task_type,
            "metadata": task.metadata,
        }
        
        return impl.select_best_initialization(
            task=task_dict,
            candidate_initializations=candidate_initializations,
        )
