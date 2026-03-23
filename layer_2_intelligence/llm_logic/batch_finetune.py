"""
Batch Processing & Fine-Tuning Module - Cost-efficient model optimization

Enhancement module for batch processing and model specialization.
Based on "Data Analysis with LLMs" by Immanuel Trummer (2025).

Key patterns:
- Batch API for 50% cost reduction
- Fine-tuning for task specialization (10x better performance)
- Training data preparation and validation
- Model distillation (large -> small model)
- Prompt caching for repetitive queries
- Token optimization strategies
- Quality-cost tradeoff analysis

Integration points:
- Enhances ModelManager with fine-tuned model tracking
- Extends WorkflowOptimizer with batch processing
- Augments CostOptimization with fine-tuning economics
- Cross-integrates with AdvancedEval for fine-tuning validation
"""

import json
import hashlib
from typing import Dict, List, Any, Optional, Tuple
from enum import Enum
from datetime import datetime, timedelta

try:
    from core.intelligence.base_module import BaseModule
except ImportError:
    try:
        from ..base_module import BaseModule
    except ImportError:
        class BaseModule:
            """Fallback BaseModule"""
            pass


class BatchStatus(Enum):
    """Batch job status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class FineTuneStatus(Enum):
    """Fine-tuning job status"""
    PREPARING = "preparing"
    TRAINING = "training"
    VALIDATING = "validating"
    COMPLETED = "completed"
    FAILED = "failed"


class OptimizationStrategy(Enum):
    """Cost optimization strategies"""
    BATCH_PROCESSING = "batch_processing"  # 50% cost reduction
    FINE_TUNING = "fine_tuning"  # Specialized model
    PROMPT_CACHING = "prompt_caching"  # Cache reuse
    MODEL_DISTILLATION = "model_distillation"  # Large -> small
    TOKEN_REDUCTION = "token_reduction"  # Compress prompts


class BatchFineTuneModule(BaseModule):
    """
    Batch processing and fine-tuning optimization
    
    Provides cost-efficient processing and model specialization
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.config = config or {}
        
        # Configuration
        self.batch_cost_multiplier = self.config.get('batch_cost_multiplier', 0.5)  # 50% of sync
        self.min_batch_size = self.config.get('min_batch_size', 100)
        self.fine_tune_min_examples = self.config.get('fine_tune_min_examples', 50)
        self.cache_ttl_hours = self.config.get('cache_ttl_hours', 24)
        
        # State
        self._batch_jobs = {}
        self._fine_tune_jobs = {}
        self._prompt_cache = {}
        self._training_data = []
        
        # Metrics
        self._metrics = {
            'batches_submitted': 0,
            'batches_completed': 0,
            'fine_tunes_created': 0,
            'cost_saved_batch': 0.0,
            'cost_saved_cache': 0.0,
            'cache_hit_rate': 0.0
        }
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Return schema for batch/fine-tune results"""
        return {
            "type": "object",
            "properties": {
                "strategy": {"type": "string"},
                "cost_savings": {"type": "number"},
                "status": {"type": "string"}
            }
        }
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute batch/fine-tune operation (required by BaseModule)
        
        Args:
            input_data: Dict with command and parameters
        
        Returns:
            Operation result
        """
        command = input_data.get('command', 'submit_batch')
        
        if command == 'submit_batch':
            return self.submit_batch_job(
                input_data.get('requests'),
                input_data.get('model')
            )
        elif command == 'create_fine_tune':
            return self.create_fine_tune_job(
                input_data.get('training_data'),
                input_data.get('base_model')
            )
        elif command == 'optimize_cost':
            return self.recommend_optimization(
                input_data.get('task_description'),
                input_data.get('volume')
            )
        else:
            return {'error': f'Unknown command: {command}'}
    
    def submit_batch_job(self,
                        requests: List[Dict[str, Any]],
                        model: str = "gpt-3.5-turbo") -> Dict[str, Any]:
        """
        Submit batch processing job
        
        Pattern: Batch API for 50% cost reduction
        From: Chapter 9 - Optimizing cost and quality
        
        Args:
            requests: List of completion requests
            model: Model to use
        
        Returns:
            Batch job details
        """
        if len(requests) < self.min_batch_size:
            return {
                'error': f'Batch too small: {len(requests)} < {self.min_batch_size}',
                'recommendation': 'Use sync API for small batches or accumulate more requests'
            }
        
        # Create batch job
        batch_id = f"batch_{hashlib.md5(str(requests[:10]).encode()).hexdigest()[:8]}"
        
        # Calculate cost savings
        sync_cost = len(requests) * 0.002  # $0.002 per request (simulated)
        batch_cost = sync_cost * self.batch_cost_multiplier
        savings = sync_cost - batch_cost
        
        job = {
            'batch_id': batch_id,
            'status': BatchStatus.PENDING.value,
            'num_requests': len(requests),
            'model': model,
            'submitted_at': datetime.now().isoformat(),
            'estimated_completion': (datetime.now() + timedelta(hours=24)).isoformat(),
            'cost': {
                'sync_cost': sync_cost,
                'batch_cost': batch_cost,
                'savings': savings,
                'savings_pct': (savings / sync_cost) * 100
            }
        }
        
        self._batch_jobs[batch_id] = job
        self._metrics['batches_submitted'] += 1
        self._metrics['cost_saved_batch'] += savings
        
        return job
    
    def check_batch_status(self, batch_id: str) -> Dict[str, Any]:
        """
        Check batch job status
        
        Args:
            batch_id: Batch job identifier
        
        Returns:
            Job status and results
        """
        if batch_id not in self._batch_jobs:
            return {'error': f'Batch {batch_id} not found'}
        
        job = self._batch_jobs[batch_id]
        
        # Simulate completion
        if job['status'] == BatchStatus.PENDING.value:
            job['status'] = BatchStatus.COMPLETED.value
            job['completed_at'] = datetime.now().isoformat()
            self._metrics['batches_completed'] += 1
        
        return job
    
    def prepare_training_data(self,
                             examples: List[Dict[str, Any]],
                             task_type: str = "classification") -> Dict[str, Any]:
        """
        Prepare training data for fine-tuning
        
        Pattern: Training data formatting and validation
        From: Chapter 9 - Fine-tuning for specialization
        
        Args:
            examples: List of training examples
            task_type: Type of task (classification, extraction, etc.)
        
        Returns:
            Prepared training data with validation
        """
        # Validate minimum examples
        if len(examples) < self.fine_tune_min_examples:
            return {
                'error': f'Insufficient examples: {len(examples)} < {self.fine_tune_min_examples}',
                'recommendation': f'Collect at least {self.fine_tune_min_examples} examples'
            }
        
        # Format for fine-tuning (OpenAI format)
        formatted_data = []
        for example in examples:
            formatted_data.append({
                'messages': [
                    {'role': 'system', 'content': example.get('system', 'You are a helpful assistant.')},
                    {'role': 'user', 'content': example.get('input')},
                    {'role': 'assistant', 'content': example.get('output')}
                ]
            })
        
        # Validation checks
        validation = {
            'total_examples': len(formatted_data),
            'avg_input_length': sum(len(e['messages'][1]['content']) for e in formatted_data) / len(formatted_data),
            'avg_output_length': sum(len(e['messages'][2]['content']) for e in formatted_data) / len(formatted_data),
            'unique_inputs': len(set(e['messages'][1]['content'] for e in formatted_data)),
            'quality_score': min(1.0, len(examples) / 500)  # Higher with more examples
        }
        
        # Check for duplicates
        if validation['unique_inputs'] < len(examples) * 0.9:
            validation['warning'] = 'High duplicate rate detected'
        
        self._training_data = formatted_data
        
        return {
            'formatted_data': formatted_data,
            'validation': validation,
            'ready_for_training': True,
            'estimated_training_time_hours': len(examples) // 100,  # Rough estimate
            'task_type': task_type
        }
    
    def create_fine_tune_job(self,
                            training_data: List[Dict[str, Any]],
                            base_model: str = "gpt-3.5-turbo",
                            validation_split: float = 0.1) -> Dict[str, Any]:
        """
        Create fine-tuning job
        
        Pattern: Model specialization for task-specific performance
        From: Chapter 9 - Fine-tuning reduces cost and improves quality
        
        Args:
            training_data: Formatted training examples
            base_model: Base model to fine-tune
            validation_split: Fraction for validation set
        
        Returns:
            Fine-tuning job details
        """
        # Split data
        val_size = int(len(training_data) * validation_split)
        train_size = len(training_data) - val_size
        
        # Create job
        job_id = f"ft_{hashlib.md5(str(training_data[:5]).encode()).hexdigest()[:8]}"
        
        # Estimate improvements
        # Pattern: Fine-tuned models are 10x better for specific tasks
        baseline_accuracy = 0.70  # Base model
        fine_tuned_accuracy = min(0.95, baseline_accuracy + 0.20)  # +20% typical improvement
        
        # Cost analysis
        # Fine-tuning cost: ~$8 per 1M tokens training
        # But allows using smaller/cheaper models with better results
        training_cost = (train_size / 1000) * 0.008  # Simulated
        inference_cost_reduction = 0.50  # Can use cheaper fine-tuned GPT-3.5 vs GPT-4
        
        job = {
            'job_id': job_id,
            'status': FineTuneStatus.PREPARING.value,
            'base_model': base_model,
            'fine_tuned_model': f"{base_model}-ft-{job_id}",
            'training_examples': train_size,
            'validation_examples': val_size,
            'created_at': datetime.now().isoformat(),
            'estimated_completion': (datetime.now() + timedelta(hours=4)).isoformat(),
            'performance': {
                'baseline_accuracy': baseline_accuracy,
                'estimated_accuracy': fine_tuned_accuracy,
                'improvement': fine_tuned_accuracy - baseline_accuracy
            },
            'cost': {
                'training_cost': training_cost,
                'inference_cost_reduction_pct': inference_cost_reduction * 100,
                'break_even_queries': int(training_cost / (0.002 * inference_cost_reduction))
            }
        }
        
        self._fine_tune_jobs[job_id] = job
        self._metrics['fine_tunes_created'] += 1
        
        return job
    
    def check_fine_tune_status(self, job_id: str) -> Dict[str, Any]:
        """
        Check fine-tuning job status
        
        Args:
            job_id: Fine-tuning job identifier
        
        Returns:
            Job status and model details
        """
        if job_id not in self._fine_tune_jobs:
            return {'error': f'Fine-tune job {job_id} not found'}
        
        job = self._fine_tune_jobs[job_id]
        
        # Simulate completion
        if job['status'] == FineTuneStatus.PREPARING.value:
            job['status'] = FineTuneStatus.COMPLETED.value
            job['completed_at'] = datetime.now().isoformat()
            job['final_accuracy'] = job['performance']['estimated_accuracy']
        
        return job
    
    def cache_prompt_result(self,
                           prompt: str,
                           result: str,
                           model: str) -> Dict[str, Any]:
        """
        Cache prompt result for reuse
        
        Pattern: Prompt caching for repetitive queries
        Enhancement: Integrates with WorkflowOptimizer caching
        
        Args:
            prompt: Input prompt
            result: Model output
            model: Model used
        
        Returns:
            Cache entry details
        """
        # Create cache key
        cache_key = hashlib.md5(f"{model}:{prompt}".encode()).hexdigest()
        
        entry = {
            'key': cache_key,
            'prompt': prompt,
            'result': result,
            'model': model,
            'cached_at': datetime.now().isoformat(),
            'expires_at': (datetime.now() + timedelta(hours=self.cache_ttl_hours)).isoformat(),
            'hit_count': 0
        }
        
        self._prompt_cache[cache_key] = entry
        
        return {'cached': True, 'cache_key': cache_key}
    
    def get_cached_result(self, prompt: str, model: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve cached result
        
        Args:
            prompt: Input prompt
            model: Model used
        
        Returns:
            Cached result or None
        """
        cache_key = hashlib.md5(f"{model}:{prompt}".encode()).hexdigest()
        
        if cache_key in self._prompt_cache:
            entry = self._prompt_cache[cache_key]
            
            # Check expiration
            expires = datetime.fromisoformat(entry['expires_at'])
            if datetime.now() < expires:
                entry['hit_count'] += 1
                
                # Calculate savings
                cost_per_query = 0.002
                self._metrics['cost_saved_cache'] += cost_per_query
                
                # Update cache hit rate
                total_queries = sum(e['hit_count'] for e in self._prompt_cache.values())
                hits = sum(e['hit_count'] for e in self._prompt_cache.values() if e['hit_count'] > 0)
                self._metrics['cache_hit_rate'] = hits / max(total_queries, 1)
                
                return {
                    'result': entry['result'],
                    'cached': True,
                    'hit_count': entry['hit_count'],
                    'cost_saved': cost_per_query
                }
        
        return None
    
    def recommend_optimization(self,
                              task_description: str,
                              monthly_volume: int,
                              current_cost: float = 0.002) -> Dict[str, Any]:
        """
        Recommend optimization strategy
        
        Pattern: Cost-quality tradeoff analysis
        Integration: Cross-integrates with CostOptimizationModule
        
        Args:
            task_description: Description of the task
            monthly_volume: Number of queries per month
            current_cost: Current cost per query
        
        Returns:
            Optimization recommendations
        """
        recommendations = []
        estimated_savings = {}
        
        # Batch processing (if volume > 1000/month)
        if monthly_volume >= 1000:
            batch_savings = monthly_volume * current_cost * (1 - self.batch_cost_multiplier)
            estimated_savings['batch_processing'] = batch_savings
            recommendations.append({
                'strategy': OptimizationStrategy.BATCH_PROCESSING.value,
                'applicability': 'High' if monthly_volume >= 10000 else 'Medium',
                'savings_per_month': batch_savings,
                'savings_pct': 50,
                'implementation_effort': 'Low',
                'tradeoff': '24h latency for 50% cost reduction'
            })
        
        # Fine-tuning (if repetitive task)
        repetitive_keywords = ['classify', 'extract', 'tag', 'categorize', 'label']
        is_repetitive = any(kw in task_description.lower() for kw in repetitive_keywords)
        
        if is_repetitive and monthly_volume >= 5000:
            # Fine-tuning allows using GPT-3.5 instead of GPT-4
            training_cost = 50  # One-time
            cost_reduction_per_query = 0.01  # GPT-4 -> fine-tuned GPT-3.5
            monthly_savings = monthly_volume * cost_reduction_per_query
            break_even_months = training_cost / monthly_savings
            
            estimated_savings['fine_tuning'] = monthly_savings - (training_cost / 12)
            
            recommendations.append({
                'strategy': OptimizationStrategy.FINE_TUNING.value,
                'applicability': 'High' if is_repetitive else 'Low',
                'savings_per_month': monthly_savings,
                'savings_pct': 80,  # Can use much cheaper model
                'implementation_effort': 'Medium',
                'training_cost': training_cost,
                'break_even_months': break_even_months,
                'tradeoff': 'Upfront training cost + maintenance, but 10x better quality + 80% cost reduction'
            })
        
        # Prompt caching (if repetitive queries)
        if monthly_volume >= 1000:
            # Assume 30% cache hit rate
            cache_hit_rate = 0.30
            cache_savings = monthly_volume * current_cost * cache_hit_rate
            estimated_savings['prompt_caching'] = cache_savings
            
            recommendations.append({
                'strategy': OptimizationStrategy.PROMPT_CACHING.value,
                'applicability': 'Medium',
                'savings_per_month': cache_savings,
                'savings_pct': int(cache_hit_rate * 100),
                'implementation_effort': 'Low',
                'tradeoff': 'Instant results for cached queries'
            })
        
        # Sort by savings
        recommendations.sort(key=lambda x: x['savings_per_month'], reverse=True)
        
        return {
            'task_description': task_description,
            'monthly_volume': monthly_volume,
            'current_monthly_cost': monthly_volume * current_cost,
            'recommendations': recommendations,
            'best_strategy': recommendations[0]['strategy'] if recommendations else None,
            'max_monthly_savings': max(estimated_savings.values()) if estimated_savings else 0,
            'combined_savings': sum(estimated_savings.values()),
            'integration_notes': [
                'Batch processing extends WorkflowOptimizer',
                'Fine-tuning integrates with ModelManager',
                'Caching cross-references WorkflowOptimizer cache',
                'Cost analysis feeds into CostOptimizationModule'
            ]
        }
    
    def integrate_with_workflow_optimizer(self,
                                         workflow_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Integrate batch processing with existing WorkflowOptimizer
        
        Pattern: Cross-module integration
        Enhancement: Extends WorkflowOptimizerModule with batch capability
        
        Args:
            workflow_data: Workflow configuration
        
        Returns:
            Enhanced workflow with batch optimization
        """
        # Check if workflow is suitable for batching
        query_volume = workflow_data.get('estimated_queries_per_day', 0)
        latency_requirement = workflow_data.get('max_latency_seconds', 1)
        
        batch_suitable = query_volume >= 100 and latency_requirement >= 3600  # 1 hour
        
        if batch_suitable:
            enhancement = {
                'original_workflow': workflow_data,
                'batch_optimization': {
                    'enabled': True,
                    'accumulation_window_hours': 1,
                    'expected_cost_reduction': 50,
                    'expected_latency': '1-24 hours'
                },
                'integration': 'WorkflowOptimizerModule.enable_batch_mode()',
                'cost_savings_per_day': (query_volume * 0.002 * 0.5)
            }
        else:
            enhancement = {
                'original_workflow': workflow_data,
                'batch_optimization': {
                    'enabled': False,
                    'reason': f'Low volume ({query_volume}/day) or tight latency ({latency_requirement}s)'
                },
                'recommendation': 'Use prompt caching or fine-tuning instead'
            }
        
        return enhancement
    
    def integrate_with_model_manager(self,
                                    fine_tuned_model_id: str) -> Dict[str, Any]:
        """
        Register fine-tuned model with ModelManager
        
        Pattern: Cross-module integration
        Enhancement: Extends ModelManagerModule with fine-tuned models
        
        Args:
            fine_tuned_model_id: Fine-tuned model identifier
        
        Returns:
            Model registration details
        """
        job = self._fine_tune_jobs.get(fine_tuned_model_id)
        
        if not job:
            return {'error': f'Fine-tune job {fine_tuned_model_id} not found'}
        
        registration = {
            'model_id': job['fine_tuned_model'],
            'base_model': job['base_model'],
            'specialization': 'task-specific fine-tune',
            'performance_boost': job['performance']['improvement'],
            'cost_reduction': job['cost']['inference_cost_reduction_pct'],
            'integration': 'ModelManagerModule.register_model()',
            'deployment': {
                'shadow_test': True,  # Test alongside base model
                'traffic_split': 0.05,  # Start with 5%
                'rollout_plan': '5% -> 25% -> 50% -> 100% over 2 weeks'
            },
            'monitoring': {
                'track_accuracy': True,
                'compare_to_base': True,
                'alert_on_degradation': True
            }
        }
        
        return registration
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get batch and fine-tuning metrics"""
        return {
            **self._metrics,
            'active_batches': sum(1 for j in self._batch_jobs.values() if j['status'] == BatchStatus.PENDING.value),
            'active_fine_tunes': sum(1 for j in self._fine_tune_jobs.values() if j['status'] in [FineTuneStatus.TRAINING.value, FineTuneStatus.PREPARING.value]),
            'cache_entries': len(self._prompt_cache),
            'total_cost_saved': self._metrics['cost_saved_batch'] + self._metrics['cost_saved_cache'],
            'optimization_strategies': [s.value for s in OptimizationStrategy],
            'cross_integrations': [
                'WorkflowOptimizer: Batch processing for workflows',
                'ModelManager: Fine-tuned model tracking and deployment',
                'CostOptimization: Economic analysis of optimization strategies',
                'AdvancedEval: Validation of fine-tuned model quality'
            ]
        }
