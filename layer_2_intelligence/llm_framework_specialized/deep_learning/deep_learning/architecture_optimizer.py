"""
Architecture Optimizer Module for Veritaxis Chain Mesh
From Chapter 10: Deep Learning with TensorFlow & Keras (Advanced)

Provides architecture optimization capabilities for hyperparameter tuning,
architecture search, and performance optimization for deep learning models
in LLM applications.
"""

import json
from typing import Dict, List, Any, Optional, Tuple, Callable
from ..base_module import BaseModule

try:
    import tensorflow as tf
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import Dense, Dropout, BatchNormalization
    from tensorflow.keras.optimizers import Adam, SGD, RMSprop
    from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
    import numpy as np
    import itertools
except ImportError:
    tf = None
    Sequential = None
    np = None


class ArchitectureOptimizerModule(BaseModule):
    """
    Architecture optimization module for deep learning model tuning in Veritaxis chain mesh.
    
    Capabilities:
    - Hyperparameter optimization and grid search
    - Architecture search and topology optimization
    - Performance benchmarking and comparison
    - Automated model selection
    - Resource-aware optimization
    - LLM-specific optimization strategies
    """
    
    def __init__(self):
        super().__init__()
        self.name = "ArchitectureOptimizerModule"
        self.version = "1.0.0"
        self.description = "Architecture optimization for deep learning model tuning"
        self.optimization_history = []
        self.best_models = {}
        self.optimization_strategies = self._initialize_strategies()
        
    def _initialize_strategies(self) -> Dict[str, Dict]:
        """Initialize optimization strategies for different use cases."""
        return {
            'grid_search': {
                'description': 'Exhaustive grid search over parameter space',
                'suitable_for': 'Small parameter spaces, thorough exploration',
                'time_complexity': 'O(n^k) where n=values per param, k=num params'
            },
            'random_search': {
                'description': 'Random sampling from parameter distributions',
                'suitable_for': 'Large parameter spaces, efficient exploration',
                'time_complexity': 'O(n) where n=number of trials'
            },
            'bayesian_optimization': {
                'description': 'Sequential model-based optimization',
                'suitable_for': 'Expensive evaluations, sample efficiency',
                'time_complexity': 'O(n*log(n)) where n=number of trials'
            },
            'evolutionary_search': {
                'description': 'Genetic algorithm-based architecture search',
                'suitable_for': 'Complex architectures, global optimization',
                'time_complexity': 'O(g*p) where g=generations, p=population'
            },
            'early_stopping_search': {
                'description': 'Early termination of poor performing models',
                'suitable_for': 'Resource-constrained optimization',
                'time_complexity': 'Variable, depends on early stopping criteria'
            }
        }
        
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute architecture optimization.
        
        Args:
            strategy (str): Optimization strategy ('grid_search', 'random_search', etc.)
            parameter_space (Dict): Parameter space to optimize
            evaluation_function (Callable): Function to evaluate model performance
            max_trials (int): Maximum number of trials (default: 50)
            max_time_minutes (int): Maximum optimization time in minutes
            objective (str): Optimization objective ('maximize' or 'minimize')
            metric_name (str): Name of metric to optimize
            resource_constraints (Dict): Resource constraints (memory, time, etc.)
            
        Returns:
            Dict containing optimization results and best configurations
        """
        try:
            strategy = kwargs.get('strategy', 'grid_search')
            parameter_space = kwargs.get('parameter_space', {})
            evaluation_function = kwargs.get('evaluation_function')
            max_trials = kwargs.get('max_trials', 50)
            max_time_minutes = kwargs.get('max_time_minutes', 60)
            objective = kwargs.get('objective', 'maximize')
            metric_name = kwargs.get('metric_name', 'accuracy')
            resource_constraints = kwargs.get('resource_constraints', {})
            
            if not parameter_space:
                return {
                    'success': False,
                    'error': 'parameter_space is required for optimization',
                    'module': self.name
                }
            
            if not evaluation_function:
                return {
                    'success': False,
                    'error': 'evaluation_function is required for optimization',
                    'module': self.name
                }
            
            if strategy not in self.optimization_strategies:
                return {
                    'success': False,
                    'error': f'Unknown strategy: {strategy}. Available: {list(self.optimization_strategies.keys())}',
                    'module': self.name
                }
            
            # Execute optimization based on strategy
            if strategy == 'grid_search':
                optimization_result = self._grid_search_optimization(
                    parameter_space, evaluation_function, max_trials, objective, metric_name
                )
            elif strategy == 'random_search':
                optimization_result = self._random_search_optimization(
                    parameter_space, evaluation_function, max_trials, objective, metric_name
                )
            elif strategy == 'early_stopping_search':
                optimization_result = self._early_stopping_optimization(
                    parameter_space, evaluation_function, max_trials, objective, metric_name, resource_constraints
                )
            else:
                optimization_result = {
                    'success': False,
                    'error': f'Strategy {strategy} not implemented yet'
                }
            
            if not optimization_result['success']:
                return optimization_result
            
            # Store optimization results
            self.optimization_history.append(optimization_result)
            
            # Update best models
            if metric_name not in self.best_models or self._is_better_result(
                optimization_result['best_result'], self.best_models[metric_name], objective
            ):
                self.best_models[metric_name] = optimization_result['best_result']
            
            return {
                'success': True,
                'module': self.name,
                'strategy': strategy,
                'strategy_info': self.optimization_strategies[strategy],
                'optimization_results': optimization_result,
                'best_configuration': optimization_result['best_result'],
                'optimization_summary': self._generate_optimization_summary(optimization_result),
                'recommendations': self._generate_recommendations(optimization_result, strategy)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Architecture optimization failed: {str(e)}',
                'module': self.name
            }
    
    def _grid_search_optimization(self, parameter_space: Dict, evaluation_function: Callable,
                                 max_trials: int, objective: str, metric_name: str) -> Dict[str, Any]:
        """Execute grid search optimization."""
        try:
            # Generate all parameter combinations
            param_names = list(parameter_space.keys())
            param_values = [parameter_space[name] for name in param_names]
            
            # Limit combinations to max_trials
            all_combinations = list(itertools.product(*param_values))
            if len(all_combinations) > max_trials:
                # Sample random combinations if too many
                import random
                all_combinations = random.sample(all_combinations, max_trials)
            
            results = []
            best_result = None
            
            for i, combination in enumerate(all_combinations):
                # Create parameter dictionary
                params = dict(zip(param_names, combination))
                
                try:
                    # Evaluate configuration
                    evaluation_result = evaluation_function(params)
                    
                    result = {
                        'trial_id': i,
                        'parameters': params,
                        'metrics': evaluation_result,
                        'target_metric': evaluation_result.get(metric_name, 0)
                    }
                    
                    results.append(result)
                    
                    # Update best result
                    if best_result is None or self._is_better_result(result, best_result, objective):
                        best_result = result
                        
                except Exception as e:
                    results.append({
                        'trial_id': i,
                        'parameters': params,
                        'error': str(e),
                        'target_metric': float('-inf') if objective == 'maximize' else float('inf')
                    })
            
            return {
                'success': True,
                'strategy': 'grid_search',
                'total_trials': len(results),
                'successful_trials': len([r for r in results if 'error' not in r]),
                'failed_trials': len([r for r in results if 'error' in r]),
                'all_results': results,
                'best_result': best_result,
                'parameter_space_coverage': len(results) / len(all_combinations) if all_combinations else 0
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Grid search failed: {str(e)}'
            }
    
    def _random_search_optimization(self, parameter_space: Dict, evaluation_function: Callable,
                                   max_trials: int, objective: str, metric_name: str) -> Dict[str, Any]:
        """Execute random search optimization."""
        try:
            import random
            
            results = []
            best_result = None
            
            for trial_id in range(max_trials):
                # Sample random parameters
                params = {}
                for param_name, param_values in parameter_space.items():
                    if isinstance(param_values, list):
                        params[param_name] = random.choice(param_values)
                    elif isinstance(param_values, dict) and 'type' in param_values:
                        # Handle different parameter types
                        if param_values['type'] == 'uniform':
                            params[param_name] = random.uniform(param_values['min'], param_values['max'])
                        elif param_values['type'] == 'choice':
                            params[param_name] = random.choice(param_values['values'])
                        elif param_values['type'] == 'log_uniform':
                            log_min = np.log10(param_values['min'])
                            log_max = np.log10(param_values['max'])
                            params[param_name] = 10 ** random.uniform(log_min, log_max)
                    else:
                        params[param_name] = random.choice(param_values)
                
                try:
                    # Evaluate configuration
                    evaluation_result = evaluation_function(params)
                    
                    result = {
                        'trial_id': trial_id,
                        'parameters': params,
                        'metrics': evaluation_result,
                        'target_metric': evaluation_result.get(metric_name, 0)
                    }
                    
                    results.append(result)
                    
                    # Update best result
                    if best_result is None or self._is_better_result(result, best_result, objective):
                        best_result = result
                        
                except Exception as e:
                    results.append({
                        'trial_id': trial_id,
                        'parameters': params,
                        'error': str(e),
                        'target_metric': float('-inf') if objective == 'maximize' else float('inf')
                    })
            
            return {
                'success': True,
                'strategy': 'random_search',
                'total_trials': len(results),
                'successful_trials': len([r for r in results if 'error' not in r]),
                'failed_trials': len([r for r in results if 'error' in r]),
                'all_results': results,
                'best_result': best_result,
                'convergence_analysis': self._analyze_convergence(results, objective)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Random search failed: {str(e)}'
            }
    
    def _early_stopping_optimization(self, parameter_space: Dict, evaluation_function: Callable,
                                    max_trials: int, objective: str, metric_name: str,
                                    resource_constraints: Dict) -> Dict[str, Any]:
        """Execute optimization with early stopping for resource efficiency."""
        try:
            import random
            import time
            
            start_time = time.time()
            max_time_seconds = resource_constraints.get('max_time_minutes', 30) * 60
            min_improvement = resource_constraints.get('min_improvement', 0.01)
            patience = resource_constraints.get('patience', 5)
            
            results = []
            best_result = None
            no_improvement_count = 0
            
            for trial_id in range(max_trials):
                # Check time constraint
                if time.time() - start_time > max_time_seconds:
                    break
                
                # Sample random parameters
                params = {}
                for param_name, param_values in parameter_space.items():
                    if isinstance(param_values, list):
                        params[param_name] = random.choice(param_values)
                    else:
                        params[param_name] = random.choice(param_values)
                
                try:
                    # Evaluate configuration
                    evaluation_result = evaluation_function(params)
                    
                    result = {
                        'trial_id': trial_id,
                        'parameters': params,
                        'metrics': evaluation_result,
                        'target_metric': evaluation_result.get(metric_name, 0),
                        'evaluation_time': time.time() - start_time
                    }
                    
                    results.append(result)
                    
                    # Check for improvement
                    improved = False
                    if best_result is None:
                        best_result = result
                        improved = True
                    elif self._is_better_result(result, best_result, objective):
                        improvement = abs(result['target_metric'] - best_result['target_metric'])
                        if improvement >= min_improvement:
                            best_result = result
                            improved = True
                    
                    # Update patience counter
                    if improved:
                        no_improvement_count = 0
                    else:
                        no_improvement_count += 1
                    
                    # Early stopping check
                    if no_improvement_count >= patience:
                        break
                        
                except Exception as e:
                    results.append({
                        'trial_id': trial_id,
                        'parameters': params,
                        'error': str(e),
                        'target_metric': float('-inf') if objective == 'maximize' else float('inf')
                    })
            
            return {
                'success': True,
                'strategy': 'early_stopping_search',
                'total_trials': len(results),
                'successful_trials': len([r for r in results if 'error' not in r]),
                'failed_trials': len([r for r in results if 'error' in r]),
                'all_results': results,
                'best_result': best_result,
                'early_stopping_info': {
                    'stopped_early': trial_id + 1 < max_trials,
                    'stopping_reason': 'time_limit' if time.time() - start_time > max_time_seconds else 'patience',
                    'no_improvement_count': no_improvement_count,
                    'total_time_minutes': (time.time() - start_time) / 60
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Early stopping optimization failed: {str(e)}'
            }
    
    def _is_better_result(self, result1: Dict, result2: Dict, objective: str) -> bool:
        """Check if result1 is better than result2 based on objective."""
        if 'error' in result1 or 'error' in result2:
            return 'error' not in result1  # Prefer non-error results
        
        metric1 = result1['target_metric']
        metric2 = result2['target_metric']
        
        if objective == 'maximize':
            return metric1 > metric2
        else:
            return metric1 < metric2
    
    def _analyze_convergence(self, results: List[Dict], objective: str) -> Dict[str, Any]:
        """Analyze convergence of optimization process."""
        try:
            if not results:
                return {'error': 'No results to analyze'}
            
            successful_results = [r for r in results if 'error' not in r]
            if not successful_results:
                return {'error': 'No successful trials to analyze'}
            
            metrics = [r['target_metric'] for r in successful_results]
            
            # Calculate convergence metrics
            convergence_analysis = {
                'best_metric': max(metrics) if objective == 'maximize' else min(metrics),
                'worst_metric': min(metrics) if objective == 'maximize' else max(metrics),
                'metric_range': max(metrics) - min(metrics),
                'metric_std': np.std(metrics) if np else 0,
                'improvement_over_trials': self._calculate_improvement_over_trials(successful_results, objective)
            }
            
            # Find convergence point
            best_so_far = []
            current_best = float('-inf') if objective == 'maximize' else float('inf')
            
            for result in successful_results:
                metric = result['target_metric']
                if (objective == 'maximize' and metric > current_best) or \
                   (objective == 'minimize' and metric < current_best):
                    current_best = metric
                best_so_far.append(current_best)
            
            convergence_analysis['best_so_far'] = best_so_far
            convergence_analysis['convergence_trial'] = self._find_convergence_trial(best_so_far)
            
            return convergence_analysis
            
        except Exception as e:
            return {'error': f'Convergence analysis failed: {str(e)}'}
    
    def _calculate_improvement_over_trials(self, results: List[Dict], objective: str) -> List[float]:
        """Calculate improvement over trials."""
        if len(results) < 2:
            return []
        
        improvements = []
        for i in range(1, len(results)):
            current = results[i]['target_metric']
            previous = results[i-1]['target_metric']
            
            if objective == 'maximize':
                improvement = current - previous
            else:
                improvement = previous - current
                
            improvements.append(improvement)
        
        return improvements
    
    def _find_convergence_trial(self, best_so_far: List[float]) -> int:
        """Find the trial where optimization converged."""
        if len(best_so_far) < 10:
            return len(best_so_far)
        
        # Look for plateau in last 10 trials
        for i in range(10, len(best_so_far)):
            recent_values = best_so_far[i-9:i+1]
            if len(set(recent_values)) == 1:  # All values are the same
                return i - 9
        
        return len(best_so_far)
    
    def _generate_optimization_summary(self, optimization_result: Dict) -> Dict[str, Any]:
        """Generate summary of optimization results."""
        try:
            summary = {
                'optimization_efficiency': 'unknown',
                'best_performance': 'unknown',
                'parameter_insights': {},
                'resource_utilization': 'unknown'
            }
            
            if optimization_result['success']:
                total_trials = optimization_result['total_trials']
                successful_trials = optimization_result['successful_trials']
                
                # Calculate efficiency
                success_rate = successful_trials / total_trials if total_trials > 0 else 0
                if success_rate > 0.9:
                    summary['optimization_efficiency'] = 'excellent'
                elif success_rate > 0.7:
                    summary['optimization_efficiency'] = 'good'
                elif success_rate > 0.5:
                    summary['optimization_efficiency'] = 'fair'
                else:
                    summary['optimization_efficiency'] = 'poor'
                
                # Analyze best performance
                if optimization_result['best_result']:
                    best_metric = optimization_result['best_result']['target_metric']
                    summary['best_performance'] = f"Best metric: {best_metric:.4f}"
                    summary['best_parameters'] = optimization_result['best_result']['parameters']
                
                # Resource utilization
                if 'early_stopping_info' in optimization_result:
                    time_used = optimization_result['early_stopping_info']['total_time_minutes']
                    summary['resource_utilization'] = f"Time used: {time_used:.2f} minutes"
                
            return summary
            
        except Exception as e:
            return {'error': f'Summary generation failed: {str(e)}'}
    
    def _generate_recommendations(self, optimization_result: Dict, strategy: str) -> List[str]:
        """Generate recommendations based on optimization results."""
        recommendations = []
        
        try:
            if not optimization_result['success']:
                recommendations.append("Fix errors in evaluation function or parameter space")
                return recommendations
            
            success_rate = optimization_result['successful_trials'] / optimization_result['total_trials']
            
            if success_rate < 0.5:
                recommendations.append("High failure rate - check parameter ranges and evaluation function")
            
            if strategy == 'grid_search' and optimization_result['total_trials'] > 100:
                recommendations.append("Consider random search for efficiency with large parameter spaces")
            
            if 'convergence_analysis' in optimization_result:
                convergence = optimization_result['convergence_analysis']
                if convergence.get('convergence_trial', 0) < optimization_result['total_trials'] * 0.3:
                    recommendations.append("Early convergence detected - consider expanding parameter ranges")
            
            if 'early_stopping_info' in optimization_result:
                stopping_info = optimization_result['early_stopping_info']
                if stopping_info['stopped_early'] and stopping_info['stopping_reason'] == 'patience':
                    recommendations.append("Consider reducing patience or minimum improvement threshold")
            
            # LLM-specific recommendations
            recommendations.extend([
                "Consider ensemble methods with top-performing configurations",
                "Validate results on LLM-specific tasks and metrics",
                "Monitor computational requirements for deployment"
            ])
            
        except Exception:
            recommendations.append("Unable to generate specific recommendations due to analysis error")
        
        return recommendations
    
    def compare_architectures(self, architecture_results: List[Dict]) -> Dict[str, Any]:
        """
        Compare multiple architecture optimization results.
        
        Args:
            architecture_results: List of optimization results to compare
            
        Returns:
            Dict with architecture comparison analysis
        """
        try:
            if not architecture_results:
                return {
                    'success': False,
                    'error': 'No architecture results provided for comparison',
                    'module': self.name
                }
            
            comparison = {
                'success': True,
                'module': self.name,
                'total_architectures': len(architecture_results),
                'architecture_rankings': [],
                'performance_analysis': {},
                'efficiency_analysis': {},
                'recommendations': []
            }
            
            # Rank architectures by performance
            valid_results = [r for r in architecture_results if r.get('best_result')]
            valid_results.sort(key=lambda x: x['best_result']['target_metric'], reverse=True)
            
            for rank, result in enumerate(valid_results, 1):
                comparison['architecture_rankings'].append({
                    'rank': rank,
                    'architecture': result.get('strategy', 'unknown'),
                    'best_metric': result['best_result']['target_metric'],
                    'best_parameters': result['best_result']['parameters'],
                    'total_trials': result['total_trials'],
                    'success_rate': result['successful_trials'] / result['total_trials']
                })
            
            # Performance analysis
            if valid_results:
                metrics = [r['best_result']['target_metric'] for r in valid_results]
                comparison['performance_analysis'] = {
                    'best_performance': max(metrics),
                    'worst_performance': min(metrics),
                    'performance_range': max(metrics) - min(metrics),
                    'average_performance': sum(metrics) / len(metrics),
                    'performance_std': np.std(metrics) if np else 0
                }
            
            # Efficiency analysis
            total_trials = [r['total_trials'] for r in architecture_results]
            success_rates = [r['successful_trials'] / r['total_trials'] for r in architecture_results if r['total_trials'] > 0]
            
            comparison['efficiency_analysis'] = {
                'total_trials_across_all': sum(total_trials),
                'average_trials_per_architecture': sum(total_trials) / len(total_trials) if total_trials else 0,
                'average_success_rate': sum(success_rates) / len(success_rates) if success_rates else 0,
                'most_efficient_architecture': min(valid_results, key=lambda x: x['total_trials'])['strategy'] if valid_results else None
            }
            
            # Generate recommendations
            if len(valid_results) > 1:
                best_arch = valid_results[0]
                comparison['recommendations'].extend([
                    f"Best performing architecture: {best_arch.get('strategy', 'unknown')}",
                    f"Best parameters: {best_arch['best_result']['parameters']}",
                    "Consider ensemble methods combining top architectures",
                    "Validate on diverse datasets before deployment"
                ])
            
            return comparison
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Architecture comparison failed: {str(e)}',
                'module': self.name
            }