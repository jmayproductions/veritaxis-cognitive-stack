"""
Adaptive Learning Module for Veritaxis Chain Mesh
Reinforcement Learning System for Dynamic Learning Adaptation

Provides adaptive learning mechanisms including curriculum learning, meta-learning,
and dynamic parameter adjustment for LLM optimization and continuous improvement
in changing environments.
"""

import json
from typing import Dict, List, Any, Optional, Tuple, Union, Callable
from ..base_module import BaseModule

try:
    import numpy as np
    import random
    from collections import deque, defaultdict
    import copy
    import math
except ImportError:
    np = None
    random = None
    deque = None
    defaultdict = None


class AdaptiveLearningModule(BaseModule):
    """
    Adaptive learning module for dynamic optimization and curriculum learning.
    
    Capabilities:
    - Curriculum learning with difficulty progression
    - Meta-learning for few-shot adaptation
    - Dynamic hyperparameter adjustment
    - Performance-based learning rate scheduling
    - Multi-task learning and transfer learning
    - Continual learning with catastrophic forgetting prevention
    """
    
    def __init__(self):
        super().__init__()
        self.name = "AdaptiveLearningModule"
        self.version = "1.0.0"
        self.description = "Adaptive learning mechanisms for dynamic optimization"
        
        # Curriculum learning
        self.curriculum_stages = []
        self.current_stage = 0
        self.stage_completion_criteria = {}
        self.difficulty_progression = []
        
        # Meta-learning
        self.meta_learning_history = []
        self.task_performance_tracker = defaultdict(list) if defaultdict else {}
        self.adaptation_strategies = {}
        
        # Dynamic parameter adjustment
        self.parameter_history = []
        self.performance_history = []
        self.adaptive_parameters = {
            'learning_rate': 0.01,
            'exploration_rate': 0.1,
            'batch_size': 32,
            'discount_factor': 0.99
        }
        
        # Continual learning
        self.task_memory = {}
        self.importance_weights = defaultdict(float) if defaultdict else {}
        self.forgetting_prevention_active = True
        
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute adaptive learning operations.
        
        Args:
            operation (str): 'adapt_curriculum', 'meta_learn', 'adjust_parameters', 'transfer_learn'
            performance_data (Dict): Current performance metrics
            task_data (Dict): Task-specific information
            learning_context (Dict): Current learning context
            adaptation_type (str): Type of adaptation to perform
            target_performance (float): Target performance threshold
            
        Returns:
            Dict containing adaptive learning results and recommendations
        """
        try:
            if np is None:
                return {
                    'success': False,
                    'error': 'NumPy not available for adaptive learning',
                    'module': self.name
                }
            
            operation = kwargs.get('operation', 'adapt_curriculum')
            
            if operation == 'adapt_curriculum':
                return self._adapt_curriculum(**kwargs)
            elif operation == 'meta_learn':
                return self._meta_learn(**kwargs)
            elif operation == 'adjust_parameters':
                return self._adjust_parameters(**kwargs)
            elif operation == 'transfer_learn':
                return self._transfer_learn(**kwargs)
            elif operation == 'continual_learn':
                return self._continual_learn(**kwargs)
            elif operation == 'evaluate_adaptation':
                return self._evaluate_adaptation(**kwargs)
            else:
                return {
                    'success': False,
                    'error': f'Unknown operation: {operation}',
                    'supported_operations': ['adapt_curriculum', 'meta_learn', 'adjust_parameters', 
                                           'transfer_learn', 'continual_learn', 'evaluate_adaptation'],
                    'module': self.name
                }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Adaptive learning operation failed: {str(e)}',
                'module': self.name
            }
    
    def _adapt_curriculum(self, **kwargs) -> Dict[str, Any]:
        """Adapt curriculum based on learning progress."""
        try:
            performance_data = kwargs.get('performance_data', {})
            curriculum_type = kwargs.get('curriculum_type', 'difficulty_based')
            target_performance = kwargs.get('target_performance', 0.8)
            progression_threshold = kwargs.get('progression_threshold', 0.7)
            
            current_performance = performance_data.get('current_performance', 0.0)
            consistency = performance_data.get('consistency', 0.0)
            learning_rate = performance_data.get('learning_rate', 0.0)
            
            # Initialize curriculum if not exists
            if not self.curriculum_stages:
                self._initialize_curriculum(curriculum_type)
            
            # Check if ready to progress to next stage
            progression_decision = self._assess_curriculum_progression(
                current_performance, consistency, progression_threshold)
            
            curriculum_update = {}
            
            if progression_decision['should_progress'] and self.current_stage < len(self.curriculum_stages) - 1:
                # Advance to next stage
                self.current_stage += 1
                curriculum_update = {
                    'action': 'advanced_stage',
                    'new_stage': self.current_stage,
                    'stage_description': self.curriculum_stages[self.current_stage],
                    'difficulty_increase': progression_decision['difficulty_increase']
                }
            
            elif progression_decision['should_regress'] and self.current_stage > 0:
                # Regress to easier stage
                self.current_stage -= 1
                curriculum_update = {
                    'action': 'regressed_stage',
                    'new_stage': self.current_stage,
                    'stage_description': self.curriculum_stages[self.current_stage],
                    'difficulty_decrease': True
                }
            
            else:
                # Stay at current stage with potential micro-adjustments
                micro_adjustments = self._make_micro_adjustments(performance_data)
                curriculum_update = {
                    'action': 'maintained_stage',
                    'current_stage': self.current_stage,
                    'micro_adjustments': micro_adjustments
                }
            
            # Update difficulty progression tracking
            self.difficulty_progression.append({
                'stage': self.current_stage,
                'performance': current_performance,
                'timestamp': len(self.difficulty_progression)
            })
            
            # Generate curriculum recommendations
            recommendations = self._generate_curriculum_recommendations(
                current_performance, target_performance)
            
            return {
                'success': True,
                'module': self.name,
                'curriculum_update': curriculum_update,
                'progression_assessment': progression_decision,
                'current_stage_info': {
                    'stage_number': self.current_stage,
                    'stage_description': self.curriculum_stages[self.current_stage] if self.curriculum_stages else None,
                    'completion_progress': self._calculate_stage_completion()
                },
                'recommendations': recommendations,
                'adaptation_metrics': self._calculate_adaptation_metrics()
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Curriculum adaptation failed: {str(e)}',
                'module': self.name
            }
    
    def _meta_learn(self, **kwargs) -> Dict[str, Any]:
        """Perform meta-learning for rapid adaptation to new tasks."""
        try:
            task_data = kwargs.get('task_data', {})
            few_shot_examples = kwargs.get('few_shot_examples', [])
            adaptation_steps = kwargs.get('adaptation_steps', 5)
            meta_learning_type = kwargs.get('meta_learning_type', 'maml_style')
            
            task_id = task_data.get('task_id', 'unknown_task')
            task_type = task_data.get('task_type', 'general')
            
            # Track task performance for meta-learning
            if task_id not in self.task_performance_tracker:
                if hasattr(self.task_performance_tracker, '__setitem__'):
                    self.task_performance_tracker[task_id] = []
            
            # Find similar tasks for transfer
            similar_tasks = self._find_similar_tasks(task_data)
            
            # Perform adaptation based on few-shot examples
            adaptation_result = self._adapt_to_task(
                task_data, few_shot_examples, adaptation_steps, similar_tasks)
            
            # Update meta-learning knowledge
            meta_update = self._update_meta_knowledge(task_data, adaptation_result)
            
            # Generate adaptation strategy
            adaptation_strategy = self._generate_adaptation_strategy(
                task_data, similar_tasks, adaptation_result)
            
            # Store meta-learning experience
            meta_experience = {
                'task_id': task_id,
                'task_type': task_type,
                'adaptation_result': adaptation_result,
                'similar_tasks': similar_tasks,
                'few_shot_performance': adaptation_result.get('final_performance', 0.0)
            }
            self.meta_learning_history.append(meta_experience)
            
            return {
                'success': True,
                'module': self.name,
                'task_id': task_id,
                'adaptation_result': adaptation_result,
                'meta_update': meta_update,
                'adaptation_strategy': adaptation_strategy,
                'similar_tasks_found': len(similar_tasks),
                'meta_learning_insights': self._extract_meta_insights(),
                'transfer_potential': self._assess_transfer_potential(task_data)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Meta-learning failed: {str(e)}',
                'module': self.name
            }
    
    def _adjust_parameters(self, **kwargs) -> Dict[str, Any]:
        """Dynamically adjust learning parameters based on performance."""
        try:
            performance_data = kwargs.get('performance_data', {})
            adjustment_strategy = kwargs.get('adjustment_strategy', 'performance_based')
            parameter_bounds = kwargs.get('parameter_bounds', {})
            
            current_performance = performance_data.get('current_performance', 0.0)
            performance_trend = performance_data.get('performance_trend', 'stable')
            learning_stability = performance_data.get('learning_stability', 0.5)
            
            # Store current performance
            self.performance_history.append({
                'performance': current_performance,
                'trend': performance_trend,
                'stability': learning_stability,
                'parameters': copy.deepcopy(self.adaptive_parameters) if copy else dict(self.adaptive_parameters)
            })
            
            # Determine parameter adjustments
            parameter_adjustments = {}
            
            if adjustment_strategy == 'performance_based':
                parameter_adjustments = self._performance_based_adjustments(
                    current_performance, performance_trend, learning_stability)
            
            elif adjustment_strategy == 'gradient_based':
                parameter_adjustments = self._gradient_based_adjustments(performance_data)
            
            elif adjustment_strategy == 'adaptive_schedule':
                parameter_adjustments = self._adaptive_schedule_adjustments()
            
            # Apply adjustments with bounds checking
            applied_adjustments = self._apply_parameter_adjustments(
                parameter_adjustments, parameter_bounds)
            
            # Calculate adjustment impact
            adjustment_impact = self._assess_adjustment_impact(applied_adjustments)
            
            # Update parameter history
            self.parameter_history.append({
                'adjustments': applied_adjustments,
                'impact_prediction': adjustment_impact,
                'performance_before': current_performance
            })
            
            return {
                'success': True,
                'module': self.name,
                'parameter_adjustments': applied_adjustments,
                'adjustment_strategy': adjustment_strategy,
                'current_parameters': dict(self.adaptive_parameters),
                'adjustment_impact': adjustment_impact,
                'parameter_trends': self._analyze_parameter_trends(),
                'optimization_recommendations': self._generate_parameter_recommendations()
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Parameter adjustment failed: {str(e)}',
                'module': self.name
            }
    
    def _transfer_learn(self, **kwargs) -> Dict[str, Any]:
        """Perform transfer learning from source to target task."""
        try:
            source_task = kwargs.get('source_task', {})
            target_task = kwargs.get('target_task', {})
            transfer_method = kwargs.get('transfer_method', 'feature_transfer')
            adaptation_data = kwargs.get('adaptation_data', [])
            
            # Assess transfer feasibility
            transfer_feasibility = self._assess_transfer_feasibility(source_task, target_task)
            
            if not transfer_feasibility['feasible']:
                return {
                    'success': False,
                    'error': 'Transfer learning not feasible between given tasks',
                    'feasibility_analysis': transfer_feasibility,
                    'module': self.name
                }
            
            # Perform transfer based on method
            if transfer_method == 'feature_transfer':
                transfer_result = self._feature_transfer(source_task, target_task, adaptation_data)
            elif transfer_method == 'parameter_transfer':
                transfer_result = self._parameter_transfer(source_task, target_task, adaptation_data)
            elif transfer_method == 'knowledge_distillation':
                transfer_result = self._knowledge_distillation(source_task, target_task, adaptation_data)
            else:
                transfer_result = self._general_transfer(source_task, target_task, adaptation_data)
            
            # Evaluate transfer effectiveness
            transfer_evaluation = self._evaluate_transfer_effectiveness(transfer_result, target_task)
            
            # Update transfer learning knowledge base
            self._update_transfer_knowledge(source_task, target_task, transfer_result)
            
            return {
                'success': True,
                'module': self.name,
                'transfer_method': transfer_method,
                'transfer_result': transfer_result,
                'transfer_evaluation': transfer_evaluation,
                'feasibility_analysis': transfer_feasibility,
                'transfer_insights': self._extract_transfer_insights(source_task, target_task)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Transfer learning failed: {str(e)}',
                'module': self.name
            }
    
    def _continual_learn(self, **kwargs) -> Dict[str, Any]:
        """Implement continual learning with catastrophic forgetting prevention."""
        try:
            new_task_data = kwargs.get('new_task_data', {})
            previous_tasks = kwargs.get('previous_tasks', [])
            forgetting_prevention_method = kwargs.get('forgetting_prevention_method', 'ewc')
            importance_estimation = kwargs.get('importance_estimation', 'fisher_information')
            
            task_id = new_task_data.get('task_id', f'task_{len(self.task_memory)}')
            
            # Store current task memory before learning new task
            if previous_tasks:
                self._consolidate_task_memory(previous_tasks)
            
            # Estimate parameter importance for forgetting prevention
            importance_weights = self._estimate_parameter_importance(
                previous_tasks, importance_estimation)
            
            # Learn new task with forgetting prevention
            continual_learning_result = self._learn_with_forgetting_prevention(
                new_task_data, importance_weights, forgetting_prevention_method)
            
            # Evaluate retention of previous tasks
            retention_evaluation = self._evaluate_task_retention(previous_tasks)
            
            # Update continual learning memory
            self.task_memory[task_id] = {
                'task_data': new_task_data,
                'learning_result': continual_learning_result,
                'importance_weights': importance_weights,
                'learning_timestamp': len(self.task_memory)
            }
            
            # Calculate continual learning metrics
            continual_metrics = self._calculate_continual_learning_metrics(
                new_task_data, previous_tasks, retention_evaluation)
            
            return {
                'success': True,
                'module': self.name,
                'task_id': task_id,
                'learning_result': continual_learning_result,
                'retention_evaluation': retention_evaluation,
                'importance_weights_updated': len(importance_weights),
                'continual_metrics': continual_metrics,
                'forgetting_prevention_effectiveness': self._assess_forgetting_prevention(retention_evaluation),
                'memory_consolidation_status': self._get_memory_consolidation_status()
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Continual learning failed: {str(e)}',
                'module': self.name
            }
    
    def _evaluate_adaptation(self, **kwargs) -> Dict[str, Any]:
        """Evaluate the effectiveness of adaptive learning mechanisms."""
        try:
            evaluation_period = kwargs.get('evaluation_period', 10)
            adaptation_types = kwargs.get('adaptation_types', ['curriculum', 'meta', 'parameter'])
            
            evaluation_results = {}
            
            # Evaluate curriculum adaptation
            if 'curriculum' in adaptation_types:
                evaluation_results['curriculum'] = self._evaluate_curriculum_adaptation(evaluation_period)
            
            # Evaluate meta-learning
            if 'meta' in adaptation_types:
                evaluation_results['meta_learning'] = self._evaluate_meta_learning_effectiveness(evaluation_period)
            
            # Evaluate parameter adaptation
            if 'parameter' in adaptation_types:
                evaluation_results['parameter_adaptation'] = self._evaluate_parameter_adaptation(evaluation_period)
            
            # Overall adaptation assessment
            overall_assessment = self._assess_overall_adaptation_effectiveness(evaluation_results)
            
            # Generate improvement recommendations
            improvement_recommendations = self._generate_adaptation_improvements(evaluation_results)
            
            return {
                'success': True,
                'module': self.name,
                'evaluation_results': evaluation_results,
                'overall_assessment': overall_assessment,
                'improvement_recommendations': improvement_recommendations,
                'adaptation_summary': self._generate_adaptation_summary()
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Adaptation evaluation failed: {str(e)}',
                'module': self.name
            }
    
    def _initialize_curriculum(self, curriculum_type):
        """Initialize curriculum stages based on type."""
        if curriculum_type == 'difficulty_based':
            self.curriculum_stages = [
                {'difficulty': 0.2, 'description': 'Basic concepts and simple patterns'},
                {'difficulty': 0.4, 'description': 'Intermediate complexity with multiple variables'},
                {'difficulty': 0.6, 'description': 'Advanced patterns with noise and ambiguity'},
                {'difficulty': 0.8, 'description': 'Complex multi-step reasoning'},
                {'difficulty': 1.0, 'description': 'Expert-level performance requirements'}
            ]
        elif curriculum_type == 'complexity_based':
            self.curriculum_stages = [
                {'complexity': 'low', 'description': 'Single-step decisions'},
                {'complexity': 'medium', 'description': 'Multi-step sequential decisions'},
                {'complexity': 'high', 'description': 'Hierarchical decision making'},
                {'complexity': 'expert', 'description': 'Meta-cognitive decision strategies'}
            ]
        else:
            # Default simple progression
            self.curriculum_stages = [
                {'level': 1, 'description': 'Beginner level'},
                {'level': 2, 'description': 'Intermediate level'},
                {'level': 3, 'description': 'Advanced level'},
                {'level': 4, 'description': 'Expert level'}
            ]
    
    def _assess_curriculum_progression(self, current_performance, consistency, threshold):
        """Assess whether to progress curriculum stage."""
        # Check progression criteria
        should_progress = (current_performance > threshold and 
                          consistency > 0.7 and 
                          self._stage_completion_stable())
        
        # Check regression criteria
        should_regress = (current_performance < threshold * 0.6 or 
                         consistency < 0.4)
        
        difficulty_increase = 0.1 if should_progress else 0.0
        
        return {
            'should_progress': should_progress,
            'should_regress': should_regress,
            'difficulty_increase': difficulty_increase,
            'progression_confidence': current_performance * consistency
        }
    
    def _stage_completion_stable(self):
        """Check if performance at current stage is stable."""
        if len(self.difficulty_progression) < 5:
            return False
        
        recent_performances = [dp['performance'] for dp in self.difficulty_progression[-5:]]
        performance_stability = 1.0 - np.std(recent_performances)
        
        return performance_stability > 0.8
    
    def _make_micro_adjustments(self, performance_data):
        """Make small adjustments within current curriculum stage."""
        adjustments = {}
        
        current_performance = performance_data.get('current_performance', 0.0)
        
        if current_performance > 0.9:
            adjustments['increase_challenge'] = 0.05
        elif current_performance < 0.5:
            adjustments['decrease_challenge'] = 0.05
        
        return adjustments
    
    def _calculate_stage_completion(self):
        """Calculate completion progress for current stage."""
        if not self.difficulty_progression:
            return 0.0
        
        current_stage_entries = [dp for dp in self.difficulty_progression 
                               if dp['stage'] == self.current_stage]
        
        if len(current_stage_entries) < 3:
            return len(current_stage_entries) / 3.0  # Need at least 3 entries for completion
        
        recent_performance = np.mean([dp['performance'] for dp in current_stage_entries[-3:]])
        return min(1.0, recent_performance)
    
    def _generate_curriculum_recommendations(self, current_performance, target_performance):
        """Generate recommendations for curriculum optimization."""
        recommendations = []
        
        performance_gap = target_performance - current_performance
        
        if performance_gap > 0.3:
            recommendations.append("Consider reducing curriculum difficulty temporarily")
        elif performance_gap < 0.1:
            recommendations.append("Ready for curriculum advancement")
        
        if len(self.difficulty_progression) > 10:
            recent_trend = self._analyze_performance_trend()
            if recent_trend == 'declining':
                recommendations.append("Performance declining - review curriculum pacing")
        
        return recommendations
    
    def _analyze_performance_trend(self):
        """Analyze recent performance trend."""
        if len(self.difficulty_progression) < 5:
            return 'insufficient_data'
        
        recent_performances = [dp['performance'] for dp in self.difficulty_progression[-5:]]
        
        if recent_performances[-1] > recent_performances[0]:
            return 'improving'
        elif recent_performances[-1] < recent_performances[0] * 0.9:
            return 'declining'
        else:
            return 'stable'
    
    def _calculate_adaptation_metrics(self):
        """Calculate comprehensive adaptation metrics."""
        if not self.difficulty_progression:
            return {'status': 'no_data'}
        
        # Curriculum progression rate
        stages_completed = self.current_stage
        total_stages = len(self.curriculum_stages)
        progression_rate = stages_completed / total_stages if total_stages > 0 else 0.0
        
        # Learning efficiency
        recent_performances = [dp['performance'] for dp in self.difficulty_progression[-10:]]
        learning_efficiency = np.mean(recent_performances) if recent_performances else 0.0
        
        # Adaptation stability
        performance_variance = np.var(recent_performances) if len(recent_performances) > 1 else 0.0
        adaptation_stability = 1.0 / (1.0 + performance_variance)
        
        return {
            'curriculum_progression_rate': float(progression_rate),
            'learning_efficiency': float(learning_efficiency),
            'adaptation_stability': float(adaptation_stability),
            'stages_completed': stages_completed,
            'total_adaptation_episodes': len(self.difficulty_progression)
        }
    
    def _find_similar_tasks(self, target_task):
        """Find similar tasks for transfer learning."""
        similar_tasks = []
        
        target_type = target_task.get('task_type', 'unknown')
        target_features = target_task.get('features', [])
        
        for task_id, task_memory in (self.task_memory.items() if hasattr(self.task_memory, 'items') else []):
            stored_task = task_memory['task_data']
            stored_type = stored_task.get('task_type', 'unknown')
            stored_features = stored_task.get('features', [])
            
            # Simple similarity based on task type and feature overlap
            type_similarity = 1.0 if target_type == stored_type else 0.5
            feature_similarity = len(set(target_features) & set(stored_features)) / len(set(target_features) | set(stored_features)) if target_features and stored_features else 0.0
            
            overall_similarity = (type_similarity + feature_similarity) / 2
            
            if overall_similarity > 0.3:  # Threshold for similarity
                similar_tasks.append({
                    'task_id': task_id,
                    'similarity': overall_similarity,
                    'task_data': stored_task
                })
        
        # Sort by similarity
        similar_tasks.sort(key=lambda x: x['similarity'], reverse=True)
        return similar_tasks[:5]  # Return top 5 similar tasks
    
    def _adapt_to_task(self, task_data, few_shot_examples, adaptation_steps, similar_tasks):
        """Adapt to new task using few-shot examples and similar task knowledge."""
        adaptation_result = {
            'initial_performance': 0.0,
            'final_performance': 0.0,
            'adaptation_trajectory': [],
            'knowledge_transfer_benefit': 0.0
        }
        
        # Simulate adaptation process
        base_performance = 0.2  # Starting performance
        
        # Benefit from similar tasks
        transfer_benefit = 0.0
        if similar_tasks:
            avg_similarity = np.mean([task['similarity'] for task in similar_tasks])
            transfer_benefit = avg_similarity * 0.3  # Max 30% boost from transfer
        
        # Improvement from few-shot examples
        few_shot_benefit = min(0.4, len(few_shot_examples) * 0.05)  # Max 40% from examples
        
        # Adaptation trajectory
        for step in range(adaptation_steps):
            step_improvement = (transfer_benefit + few_shot_benefit) / adaptation_steps
            current_performance = base_performance + (step + 1) * step_improvement
            
            adaptation_result['adaptation_trajectory'].append({
                'step': step,
                'performance': float(current_performance),
                'improvement': float(step_improvement)
            })
        
        adaptation_result['initial_performance'] = base_performance
        adaptation_result['final_performance'] = current_performance
        adaptation_result['knowledge_transfer_benefit'] = transfer_benefit
        
        return adaptation_result
    
    def _update_meta_knowledge(self, task_data, adaptation_result):
        """Update meta-learning knowledge base."""
        meta_update = {
            'knowledge_gained': 'task_adaptation_patterns',
            'adaptation_efficiency': adaptation_result.get('final_performance', 0.0) - adaptation_result.get('initial_performance', 0.0),
            'transfer_effectiveness': adaptation_result.get('knowledge_transfer_benefit', 0.0)
        }
        
        # Update adaptation strategies
        task_type = task_data.get('task_type', 'general')
        if task_type not in self.adaptation_strategies:
            self.adaptation_strategies[task_type] = {
                'effective_methods': [],
                'adaptation_patterns': [],
                'success_rate': 0.0
            }
        
        return meta_update
    
    def _generate_adaptation_strategy(self, task_data, similar_tasks, adaptation_result):
        """Generate adaptation strategy for task type."""
        strategy = {
            'recommended_approach': 'few_shot_with_transfer' if similar_tasks else 'few_shot_only',
            'expected_performance': adaptation_result.get('final_performance', 0.0),
            'adaptation_steps_needed': len(adaptation_result.get('adaptation_trajectory', [])),
            'confidence': 0.7 if similar_tasks else 0.5
        }
        
        if similar_tasks:
            strategy['transfer_sources'] = [task['task_id'] for task in similar_tasks[:3]]
        
        return strategy
    
    def _extract_meta_insights(self):
        """Extract insights from meta-learning history."""
        if not self.meta_learning_history:
            return {'insights': 'insufficient_data'}
        
        # Analyze task types and adaptation success
        task_types = [exp['task_type'] for exp in self.meta_learning_history]
        adaptation_successes = [exp['few_shot_performance'] > 0.6 for exp in self.meta_learning_history]
        
        insights = {
            'total_tasks_learned': len(self.meta_learning_history),
            'task_types_encountered': list(set(task_types)),
            'overall_success_rate': np.mean(adaptation_successes) if adaptation_successes else 0.0,
            'average_adaptation_performance': np.mean([exp['few_shot_performance'] for exp in self.meta_learning_history])
        }
        
        return insights
    
    def _assess_transfer_potential(self, task_data):
        """Assess potential for transfer learning with new task."""
        similar_tasks = self._find_similar_tasks(task_data)
        
        transfer_potential = {
            'high_similarity_tasks': len([t for t in similar_tasks if t['similarity'] > 0.7]),
            'medium_similarity_tasks': len([t for t in similar_tasks if 0.4 <= t['similarity'] <= 0.7]),
            'transfer_likelihood': 'high' if similar_tasks and similar_tasks[0]['similarity'] > 0.6 else 'medium' if similar_tasks else 'low'
        }
        
        return transfer_potential
    
    def _performance_based_adjustments(self, current_performance, performance_trend, learning_stability):
        """Calculate parameter adjustments based on performance."""
        adjustments = {}
        
        # Learning rate adjustments
        if performance_trend == 'declining':
            adjustments['learning_rate'] = -0.001  # Decrease learning rate
        elif performance_trend == 'improving' and learning_stability > 0.8:
            adjustments['learning_rate'] = 0.001   # Increase learning rate
        
        # Exploration rate adjustments
        if current_performance < 0.3:
            adjustments['exploration_rate'] = 0.05  # Increase exploration
        elif current_performance > 0.8:
            adjustments['exploration_rate'] = -0.02  # Decrease exploration
        
        # Batch size adjustments
        if learning_stability < 0.5:
            adjustments['batch_size'] = 8  # Smaller batches for stability
        
        return adjustments
    
    def _gradient_based_adjustments(self, performance_data):
        """Calculate gradient-based parameter adjustments."""
        # Simplified gradient estimation
        adjustments = {}
        
        if len(self.performance_history) >= 2:
            recent_performance = self.performance_history[-1]['performance']
            previous_performance = self.performance_history[-2]['performance']
            
            performance_gradient = recent_performance - previous_performance
            
            # Adjust learning rate based on gradient
            if performance_gradient > 0.1:
                adjustments['learning_rate'] = 0.001  # Increase if improving fast
            elif performance_gradient < -0.1:
                adjustments['learning_rate'] = -0.002  # Decrease if degrading
        
        return adjustments
    
    def _adaptive_schedule_adjustments(self):
        """Calculate scheduled parameter adjustments."""
        adjustments = {}
        
        # Time-based decay
        episodes_trained = len(self.performance_history)
        
        if episodes_trained > 100:
            # Decay exploration rate
            current_exploration = self.adaptive_parameters.get('exploration_rate', 0.1)
            decay_factor = 0.99
            new_exploration = max(0.01, current_exploration * decay_factor)
            adjustments['exploration_rate'] = new_exploration - current_exploration
        
        return adjustments
    
    def _apply_parameter_adjustments(self, adjustments, bounds):
        """Apply parameter adjustments with bounds checking."""
        applied = {}
        
        for param, adjustment in adjustments.items():
            if param in self.adaptive_parameters:
                old_value = self.adaptive_parameters[param]
                new_value = old_value + adjustment
                
                # Apply bounds if specified
                if param in bounds:
                    min_val, max_val = bounds[param]
                    new_value = max(min_val, min(max_val, new_value))
                
                self.adaptive_parameters[param] = new_value
                applied[param] = {
                    'old_value': old_value,
                    'new_value': new_value,
                    'adjustment': adjustment
                }
        
        return applied
    
    def _assess_adjustment_impact(self, adjustments):
        """Assess predicted impact of parameter adjustments."""
        impact_prediction = {}
        
        for param, adjustment_info in adjustments.items():
            adjustment_magnitude = abs(adjustment_info['adjustment'])
            
            if param == 'learning_rate':
                if adjustment_magnitude > 0.005:
                    impact_prediction[param] = 'significant_impact'
                else:
                    impact_prediction[param] = 'minor_impact'
            elif param == 'exploration_rate':
                if adjustment_magnitude > 0.03:
                    impact_prediction[param] = 'behavior_change'
                else:
                    impact_prediction[param] = 'fine_tuning'
            else:
                impact_prediction[param] = 'moderate_impact'
        
        return impact_prediction
    
    def _analyze_parameter_trends(self):
        """Analyze trends in parameter adjustments."""
        if len(self.parameter_history) < 3:
            return {'trend_analysis': 'insufficient_data'}
        
        trends = {}
        
        # Analyze each parameter
        for param in self.adaptive_parameters:
            param_values = []
            for history_entry in self.parameter_history[-10:]:  # Last 10 adjustments
                if param in history_entry.get('adjustments', {}):
                    param_values.append(history_entry['adjustments'][param]['new_value'])
            
            if len(param_values) >= 2:
                if param_values[-1] > param_values[0]:
                    trends[param] = 'increasing'
                elif param_values[-1] < param_values[0]:
                    trends[param] = 'decreasing'
                else:
                    trends[param] = 'stable'
        
        return {'parameter_trends': trends}
    
    def _generate_parameter_recommendations(self):
        """Generate recommendations for parameter optimization."""
        recommendations = []
        
        if len(self.performance_history) >= 5:
            recent_performances = [h['performance'] for h in self.performance_history[-5:]]
            performance_variance = np.var(recent_performances)
            
            if performance_variance > 0.1:
                recommendations.append("High performance variance - consider stabilizing learning rate")
            
            avg_performance = np.mean(recent_performances)
            if avg_performance < 0.5:
                recommendations.append("Low average performance - consider increasing exploration or decreasing learning rate")
        
        return recommendations
    
    def _assess_transfer_feasibility(self, source_task, target_task):
        """Assess feasibility of transfer learning between tasks."""
        source_type = source_task.get('task_type', 'unknown')
        target_type = target_task.get('task_type', 'unknown')
        
        source_complexity = source_task.get('complexity', 'medium')
        target_complexity = target_task.get('complexity', 'medium')
        
        # Simple feasibility rules
        type_compatible = source_type == target_type or 'general' in [source_type, target_type]
        complexity_reasonable = abs(self._complexity_to_number(source_complexity) - 
                                  self._complexity_to_number(target_complexity)) <= 2
        
        feasible = type_compatible and complexity_reasonable
        
        return {
            'feasible': feasible,
            'type_compatibility': type_compatible,
            'complexity_compatibility': complexity_reasonable,
            'confidence': 0.8 if feasible else 0.2
        }
    
    def _complexity_to_number(self, complexity):
        """Convert complexity description to number."""
        complexity_map = {'low': 1, 'medium': 2, 'high': 3, 'expert': 4}
        return complexity_map.get(complexity, 2)
    
    def _feature_transfer(self, source_task, target_task, adaptation_data):
        """Perform feature-based transfer learning."""
        return {
            'transfer_type': 'feature_transfer',
            'features_transferred': source_task.get('features', []),
            'adaptation_performance': 0.7,  # Simulated
            'transfer_success': True
        }
    
    def _parameter_transfer(self, source_task, target_task, adaptation_data):
        """Perform parameter-based transfer learning."""
        return {
            'transfer_type': 'parameter_transfer',
            'parameters_transferred': ['learned_weights', 'policy_parameters'],
            'adaptation_performance': 0.6,  # Simulated
            'transfer_success': True
        }
    
    def _knowledge_distillation(self, source_task, target_task, adaptation_data):
        """Perform knowledge distillation transfer."""
        return {
            'transfer_type': 'knowledge_distillation',
            'knowledge_compressed': True,
            'adaptation_performance': 0.65,  # Simulated
            'transfer_success': True
        }
    
    def _general_transfer(self, source_task, target_task, adaptation_data):
        """Perform general transfer learning."""
        return {
            'transfer_type': 'general_transfer',
            'transfer_method': 'mixed_approach',
            'adaptation_performance': 0.55,  # Simulated
            'transfer_success': True
        }
    
    def _evaluate_transfer_effectiveness(self, transfer_result, target_task):
        """Evaluate effectiveness of transfer learning."""
        adaptation_performance = transfer_result.get('adaptation_performance', 0.0)
        baseline_performance = 0.3  # Assumed baseline without transfer
        
        transfer_benefit = adaptation_performance - baseline_performance
        
        return {
            'transfer_benefit': float(transfer_benefit),
            'relative_improvement': float(transfer_benefit / baseline_performance) if baseline_performance > 0 else 0.0,
            'effectiveness_category': 'high' if transfer_benefit > 0.3 else 'medium' if transfer_benefit > 0.1 else 'low'
        }
    
    def _update_transfer_knowledge(self, source_task, target_task, transfer_result):
        """Update transfer learning knowledge base."""
        # Store successful transfer patterns
        transfer_pattern = {
            'source_type': source_task.get('task_type'),
            'target_type': target_task.get('task_type'),
            'transfer_success': transfer_result.get('transfer_success', False),
            'effectiveness': transfer_result.get('adaptation_performance', 0.0)
        }
        
        # This would be stored in a transfer knowledge base
        # For now, just return the pattern
        return transfer_pattern
    
    def _extract_transfer_insights(self, source_task, target_task):
        """Extract insights from transfer learning experience."""
        return {
            'domain_similarity': 'high' if source_task.get('task_type') == target_task.get('task_type') else 'medium',
            'transfer_recommendation': 'Feature transfer recommended for similar domains',
            'future_applicability': 'Pattern can be applied to similar task pairs'
        }
    
    def _consolidate_task_memory(self, previous_tasks):
        """Consolidate memory for previous tasks."""
        # Implement memory consolidation strategies
        for task in previous_tasks:
            task_id = task.get('task_id', 'unknown')
            if task_id in self.task_memory:
                # Update consolidation status
                self.task_memory[task_id]['consolidated'] = True
    
    def _estimate_parameter_importance(self, previous_tasks, estimation_method):
        """Estimate parameter importance for catastrophic forgetting prevention."""
        importance_weights = {}
        
        if estimation_method == 'fisher_information':
            # Simplified Fisher Information estimation
            for task in previous_tasks:
                task_id = task.get('task_id', 'unknown')
                # Simulate importance weights
                importance_weights[task_id] = {
                    'policy_params': 0.8,
                    'value_params': 0.6,
                    'feature_params': 0.4
                }
        
        return importance_weights
    
    def _learn_with_forgetting_prevention(self, new_task_data, importance_weights, prevention_method):
        """Learn new task while preventing catastrophic forgetting."""
        learning_result = {
            'task_performance': 0.7,  # Simulated
            'forgetting_prevented': True,
            'consolidation_loss': 0.1,  # Small loss in previous tasks
            'learning_efficiency': 0.8
        }
        
        if prevention_method == 'ewc':  # Elastic Weight Consolidation
            learning_result['method'] = 'Elastic Weight Consolidation'
            learning_result['regularization_strength'] = 0.4
        
        return learning_result
    
    def _evaluate_task_retention(self, previous_tasks):
        """Evaluate retention of previous task performance."""
        retention_results = {}
        
        for task in previous_tasks:
            task_id = task.get('task_id', 'unknown')
            # Simulate retention evaluation
            retention_results[task_id] = {
                'performance_retained': 0.85,  # 85% performance retention
                'critical_knowledge_preserved': True,
                'degradation_level': 'minimal'
            }
        
        return retention_results
    
    def _calculate_continual_learning_metrics(self, new_task, previous_tasks, retention_evaluation):
        """Calculate metrics for continual learning effectiveness."""
        # Average retention across previous tasks
        retention_scores = [result['performance_retained'] for result in retention_evaluation.values()]
        avg_retention = np.mean(retention_scores) if retention_scores else 0.0
        
        # Backward transfer (improvement in previous tasks)
        backward_transfer = 0.05  # Simulated small positive transfer
        
        # Forward transfer (benefit for new task from previous learning)
        forward_transfer = 0.1   # Simulated benefit
        
        return {
            'average_retention': float(avg_retention),
            'backward_transfer': float(backward_transfer),
            'forward_transfer': float(forward_transfer),
            'continual_learning_efficiency': float((avg_retention + forward_transfer) / 2),
            'tasks_in_memory': len(self.task_memory)
        }
    
    def _assess_forgetting_prevention(self, retention_evaluation):
        """Assess effectiveness of forgetting prevention mechanisms."""
        retention_scores = [result['performance_retained'] for result in retention_evaluation.values()]
        
        if not retention_scores:
            return {'effectiveness': 'no_data'}
        
        avg_retention = np.mean(retention_scores)
        
        if avg_retention > 0.8:
            effectiveness = 'high'
        elif avg_retention > 0.6:
            effectiveness = 'medium'
        else:
            effectiveness = 'low'
        
        return {
            'effectiveness': effectiveness,
            'average_retention': float(avg_retention),
            'retention_consistency': float(1.0 - np.std(retention_scores))
        }
    
    def _get_memory_consolidation_status(self):
        """Get status of memory consolidation process."""
        consolidated_tasks = len([task for task in self.task_memory.values() 
                                if task.get('consolidated', False)])
        
        return {
            'total_tasks_in_memory': len(self.task_memory),
            'consolidated_tasks': consolidated_tasks,
            'consolidation_rate': consolidated_tasks / len(self.task_memory) if self.task_memory else 0.0,
            'memory_efficiency': 'good' if consolidated_tasks > len(self.task_memory) * 0.7 else 'needs_improvement'
        }
    
    def _evaluate_curriculum_adaptation(self, evaluation_period):
        """Evaluate curriculum adaptation effectiveness."""
        if len(self.difficulty_progression) < evaluation_period:
            return {'evaluation': 'insufficient_data'}
        
        recent_progression = self.difficulty_progression[-evaluation_period:]
        
        # Calculate progression efficiency
        stage_changes = sum(1 for i in range(1, len(recent_progression)) 
                          if recent_progression[i]['stage'] != recent_progression[i-1]['stage'])
        
        avg_performance = np.mean([p['performance'] for p in recent_progression])
        
        return {
            'progression_efficiency': float(stage_changes / evaluation_period),
            'average_performance': float(avg_performance),
            'adaptation_effectiveness': 'high' if avg_performance > 0.7 else 'medium' if avg_performance > 0.5 else 'low'
        }
    
    def _evaluate_meta_learning_effectiveness(self, evaluation_period):
        """Evaluate meta-learning effectiveness."""
        if len(self.meta_learning_history) < 3:
            return {'evaluation': 'insufficient_data'}
        
        recent_meta_learning = self.meta_learning_history[-evaluation_period:]
        adaptation_speeds = [len(exp.get('adaptation_result', {}).get('adaptation_trajectory', []))
                           for exp in recent_meta_learning]
        
        avg_adaptation_speed = np.mean(adaptation_speeds) if adaptation_speeds else 0.0
        
        return {
            'average_adaptation_speed': float(avg_adaptation_speed),
            'meta_learning_tasks': len(recent_meta_learning),
            'effectiveness': 'high' if avg_adaptation_speed < 5 else 'medium' if avg_adaptation_speed < 10 else 'low'
        }
    
    def _evaluate_parameter_adaptation(self, evaluation_period):
        """Evaluate parameter adaptation effectiveness."""
        if len(self.parameter_history) < evaluation_period:
            return {'evaluation': 'insufficient_data'}
        
        recent_adjustments = self.parameter_history[-evaluation_period:]
        
        # Count successful adjustments (those that led to performance improvement)
        successful_adjustments = 0
        for i, adjustment in enumerate(recent_adjustments):
            if i < len(self.performance_history) - 1:
                before_perf = adjustment.get('performance_before', 0.0)
                after_perf = self.performance_history[i + 1]['performance']
                if after_perf > before_perf:
                    successful_adjustments += 1
        
        success_rate = successful_adjustments / len(recent_adjustments) if recent_adjustments else 0.0
        
        return {
            'adjustment_success_rate': float(success_rate),
            'total_adjustments': len(recent_adjustments),
            'effectiveness': 'high' if success_rate > 0.7 else 'medium' if success_rate > 0.4 else 'low'
        }
    
    def _assess_overall_adaptation_effectiveness(self, evaluation_results):
        """Assess overall effectiveness of all adaptation mechanisms."""
        effectiveness_scores = []
        
        for adaptation_type, results in evaluation_results.items():
            if 'effectiveness' in results:
                effectiveness_map = {'high': 1.0, 'medium': 0.6, 'low': 0.3}
                score = effectiveness_map.get(results['effectiveness'], 0.5)
                effectiveness_scores.append(score)
        
        overall_score = np.mean(effectiveness_scores) if effectiveness_scores else 0.5
        
        return {
            'overall_effectiveness_score': float(overall_score),
            'adaptation_mechanisms_evaluated': len(evaluation_results),
            'overall_category': 'excellent' if overall_score > 0.8 else 
                             'good' if overall_score > 0.6 else 
                             'needs_improvement'
        }
    
    def _generate_adaptation_improvements(self, evaluation_results):
        """Generate recommendations for improving adaptation mechanisms."""
        improvements = []
        
        for adaptation_type, results in evaluation_results.items():
            effectiveness = results.get('effectiveness', 'unknown')
            
            if effectiveness == 'low':
                if adaptation_type == 'curriculum':
                    improvements.append("Consider adjusting curriculum progression thresholds")
                elif adaptation_type == 'meta_learning':
                    improvements.append("Increase diversity of meta-learning tasks")
                elif adaptation_type == 'parameter_adaptation':
                    improvements.append("Refine parameter adjustment strategies")
        
        if not improvements:
            improvements.append("Adaptation mechanisms performing well - maintain current approach")
        
        return improvements
    
    def _generate_adaptation_summary(self):
        """Generate comprehensive summary of adaptive learning status."""
        return {
            'curriculum_status': {
                'current_stage': self.current_stage,
                'total_stages': len(self.curriculum_stages),
                'completion_rate': self.current_stage / len(self.curriculum_stages) if self.curriculum_stages else 0.0
            },
            'meta_learning_status': {
                'tasks_learned': len(self.meta_learning_history),
                'adaptation_strategies': len(self.adaptation_strategies)
            },
            'parameter_adaptation_status': {
                'total_adjustments': len(self.parameter_history),
                'current_parameters': dict(self.adaptive_parameters)
            },
            'continual_learning_status': {
                'tasks_in_memory': len(self.task_memory),
                'forgetting_prevention_active': self.forgetting_prevention_active
            }
        }