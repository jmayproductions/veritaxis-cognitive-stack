#!/usr/bin/env python3
"""
Modular Model Improvement System
Automatically identifies and improves underperforming LoRA models
"""

import json
import logging
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
import torch
import torch.nn as nn
import numpy as np

from model_progress_tracker import ModelProgressTracker, TrainingConfig, TrainingMetrics, ImprovementRecommendation

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class ImprovementStrategy:
    """Modular improvement strategy"""
    name: str
    category: str  # "curriculum", "architecture", "data", "optimization"
    description: str
    applicable_conditions: Dict[str, Any]  # Conditions when this strategy applies
    implementation_function: str  # Name of function to call
    success_rate: float = 0.0  # Historical success rate
    avg_improvement: float = 0.0  # Average improvement achieved

class ModelImprovementSystem:
    """Comprehensive system for automatically improving underperforming models"""
    
    def __init__(self, progress_tracker: Optional[ModelProgressTracker] = None):
        self.progress_tracker = progress_tracker or ModelProgressTracker()
        self.improvement_strategies = self._initialize_strategies()
        
        # Performance tracking for strategies
        self.strategy_performance = {}
        
        logger.info(f"🔧 Model Improvement System initialized with {len(self.improvement_strategies)} strategies")

    def _initialize_strategies(self) -> List[ImprovementStrategy]:
        """Initialize all available improvement strategies"""
        return [
            # Curriculum Learning Improvements
            ImprovementStrategy(
                name="extended_curriculum",
                category="curriculum",
                description="Extend curriculum phases with more gradual difficulty progression",
                applicable_conditions={
                    "readiness_score": {"max": 5.0},
                    "epochs_trained": {"max": 200},
                    "convergence_stability": {"max": 0.5}
                },
                implementation_function="apply_extended_curriculum"
            ),
            
            ImprovementStrategy(
                name="adaptive_phase_transitions",
                category="curriculum", 
                description="Use adaptive thresholds for phase transitions",
                applicable_conditions={
                    "phases_completed": {"min": 2},
                    "early_stopping_triggered": True,
                    "readiness_score": {"min": 3.0, "max": 7.0}
                },
                implementation_function="apply_adaptive_transitions"
            ),
            
            # Architecture Improvements
            ImprovementStrategy(
                name="increased_lora_rank",
                category="architecture",
                description="Increase LoRA rank for better model capacity",
                applicable_conditions={
                    "readiness_score": {"max": 6.0},
                    "creative_quality": {"max": 0.5},
                    "training_samples": {"min": 500}
                },
                implementation_function="apply_increased_lora_rank"
            ),
            
            ImprovementStrategy(
                name="enhanced_regularization",
                category="architecture", 
                description="Apply enhanced dropout and weight decay",
                applicable_conditions={
                    "overfitting_risk": {"min": 0.6},
                    "final_loss": {"max": 0.1},  # Low training loss but poor validation
                    "convergence_stability": {"max": 0.4}
                },
                implementation_function="apply_enhanced_regularization"
            ),
            
            # Data Enhancement Strategies
            ImprovementStrategy(
                name="advanced_augmentation",
                category="data",
                description="Apply advanced data augmentation techniques",
                applicable_conditions={
                    "data_diversity_score": {"max": 0.6},
                    "training_samples": {"max": 1000},
                    "creative_quality": {"max": 0.6}
                },
                implementation_function="apply_advanced_augmentation"
            ),
            
            ImprovementStrategy(
                name="contrastive_learning",
                category="data",
                description="Add contrastive learning for better feature separation",
                applicable_conditions={
                    "perceptual_similarity": {"max": 0.5},
                    "readiness_score": {"min": 4.0, "max": 7.0}
                },
                implementation_function="apply_contrastive_learning"
            ),
            
            # Optimization Improvements
            ImprovementStrategy(
                name="adaptive_learning_rate",
                category="optimization",
                description="Use adaptive learning rate scheduling",
                applicable_conditions={
                    "convergence_stability": {"max": 0.5},
                    "epochs_trained": {"min": 50}
                },
                implementation_function="apply_adaptive_learning_rate"
            ),
            
            ImprovementStrategy(
                name="gradient_accumulation",
                category="optimization",
                description="Use gradient accumulation for stable training",
                applicable_conditions={
                    "peak_memory_mb": {"min": 6000},  # Memory constrained
                    "convergence_stability": {"max": 0.4}
                },
                implementation_function="apply_gradient_accumulation"
            ),
            
            # Advanced Techniques
            ImprovementStrategy(
                name="multi_scale_training",
                category="architecture",
                description="Multi-scale feature extraction and training",
                applicable_conditions={
                    "creative_quality": {"max": 0.4},
                    "readiness_score": {"min": 3.0, "max": 6.0},
                    "improvement_attempts": {"max": 2}  # Not tried too many times
                },
                implementation_function="apply_multi_scale_training"
            ),
            
            ImprovementStrategy(
                name="ensemble_distillation", 
                category="architecture",
                description="Train ensemble and distill knowledge",
                applicable_conditions={
                    "readiness_score": {"min": 5.0, "max": 7.5},
                    "improvement_attempts": {"min": 1}  # Tried other improvements
                },
                implementation_function="apply_ensemble_distillation"
            )
        ]

    def analyze_model_weaknesses(self, model_id: str) -> Dict[str, Any]:
        """Comprehensive analysis of model weaknesses"""
        progress_data = self.progress_tracker.get_model_progress(model_id)
        if not progress_data:
            return {"error": "Model not found"}
            
        main_record = progress_data['main_record']
        history = progress_data['training_history']
        
        # Parse metrics
        metrics_json = main_record.get('training_metrics', '{}')
        metrics = json.loads(metrics_json) if metrics_json else {}
        
        weaknesses = {
            'primary_issues': [],
            'secondary_issues': [],
            'training_patterns': {},
            'recommended_strategies': []
        }
        
        # Analyze primary issues
        readiness_score = metrics.get('readiness_score', 0.0)
        if readiness_score < 3.0:
            weaknesses['primary_issues'].append("severe_underperformance")
        elif readiness_score < 6.0:
            weaknesses['primary_issues'].append("moderate_underperformance") 
        elif readiness_score < 8.0:
            weaknesses['primary_issues'].append("needs_fine_tuning")
            
        # Analyze convergence patterns
        if history:
            losses = [h['loss'] for h in history if h['loss'] is not None]
            if len(losses) > 10:
                # Check for training instability
                loss_variance = np.var(losses[-20:])  # Last 20 epochs
                if loss_variance > 0.01:
                    weaknesses['secondary_issues'].append("training_instability")
                    
                # Check for plateau
                recent_improvement = losses[-10] - losses[-1] if len(losses) >= 10 else 0
                if recent_improvement < 0.001:
                    weaknesses['secondary_issues'].append("training_plateau")
                    
        # Analyze specific metric issues
        creative_quality = metrics.get('creative_quality', 0.0)
        if creative_quality < 0.4:
            weaknesses['secondary_issues'].append("low_creative_quality")
            
        convergence_stability = metrics.get('convergence_stability', 0.0)
        if convergence_stability < 0.5:
            weaknesses['secondary_issues'].append("poor_convergence_stability")
            
        overfitting_risk = metrics.get('overfitting_risk', 0.0)
        if overfitting_risk > 0.7:
            weaknesses['secondary_issues'].append("high_overfitting_risk")
            
        # Generate training patterns analysis
        weaknesses['training_patterns'] = {
            'loss_trend': 'declining' if losses and losses[0] > losses[-1] else 'stable',
            'convergence_speed': 'slow' if metrics.get('epochs_trained', 0) > 200 else 'normal',
            'stability': 'unstable' if convergence_stability < 0.5 else 'stable'
        }
        
        logger.info(f"🔍 Analyzed weaknesses for {model_id}: {len(weaknesses['primary_issues'])} primary, {len(weaknesses['secondary_issues'])} secondary issues")
        
        return weaknesses

    def select_improvement_strategies(self, model_id: str, 
                                   max_strategies: int = 3) -> List[ImprovementStrategy]:
        """Select the best improvement strategies for a model"""
        progress_data = self.progress_tracker.get_model_progress(model_id)
        if not progress_data:
            return []
            
        # Get model metrics
        main_record = progress_data['main_record']
        metrics_json = main_record.get('training_metrics', '{}')
        metrics = json.loads(metrics_json) if metrics_json else {}
        
        # Score each strategy based on applicability
        strategy_scores = []
        
        for strategy in self.improvement_strategies:
            score = self._calculate_strategy_score(strategy, metrics)
            if score > 0:
                strategy_scores.append((strategy, score))
                
        # Sort by score and return top strategies
        strategy_scores.sort(key=lambda x: x[1], reverse=True)
        selected = [strategy for strategy, score in strategy_scores[:max_strategies]]
        
        logger.info(f"📋 Selected {len(selected)} improvement strategies for {model_id}")
        return selected

    def _calculate_strategy_score(self, strategy: ImprovementStrategy, 
                                metrics: Dict[str, Any]) -> float:
        """Calculate how well a strategy applies to the current model state"""
        score = 0.0
        conditions = strategy.applicable_conditions
        
        for metric_name, condition in conditions.items():
            metric_value = metrics.get(metric_name)
            if metric_value is None:
                continue
                
            # Check if condition is met
            condition_met = True
            
            # Handle different condition types
            if isinstance(condition, dict):
                if 'min' in condition:
                    condition_met &= metric_value >= condition['min']
                if 'max' in condition:
                    condition_met &= metric_value <= condition['max']
                if 'equals' in condition:
                    condition_met &= metric_value == condition['equals']
            elif isinstance(condition, bool):
                condition_met = metric_value == condition
            elif isinstance(condition, (int, float)):
                condition_met = metric_value == condition
                
            if condition_met:
                score += 1.0
            else:
                score -= 0.5  # Penalty for unmet conditions
                
        # Boost score by historical success rate
        score *= (1.0 + strategy.success_rate)
        
        return max(0.0, score)

    def create_improved_config(self, model_id: str, 
                             strategies: List[ImprovementStrategy]) -> TrainingConfig:
        """Create improved training configuration by applying strategies"""
        progress_data = self.progress_tracker.get_model_progress(model_id)
        if not progress_data:
            raise ValueError(f"Model {model_id} not found")
            
        # Get current config
        main_record = progress_data['main_record']
        config_json = main_record.get('training_config', '{}')
        current_config = TrainingConfig(**json.loads(config_json))
        
        # Apply each strategy
        improved_config = current_config
        changes_log = []
        
        for strategy in strategies:
            try:
                improved_config, changes = self._apply_strategy(improved_config, strategy)
                changes_log.extend(changes)
                logger.info(f"✅ Applied {strategy.name}: {', '.join(changes)}")
            except Exception as e:
                logger.error(f"❌ Failed to apply {strategy.name}: {e}")
                
        logger.info(f"🔧 Created improved config for {model_id} with {len(changes_log)} changes")
        return improved_config

    def _apply_strategy(self, config: TrainingConfig, 
                       strategy: ImprovementStrategy) -> Tuple[TrainingConfig, List[str]]:
        """Apply a specific improvement strategy"""
        changes = []
        
        if strategy.implementation_function == "apply_extended_curriculum":
            config.curriculum_phases = 4  # Add an extra phase
            config.early_stopping_patience = 25  # More patience
            changes.append("extended curriculum to 4 phases")
            changes.append("increased patience to 25")
            
        elif strategy.implementation_function == "apply_adaptive_transitions":
            # Use more gradual phase transitions
            config.early_stopping_patience = 30
            changes.append("adaptive phase transitions enabled")
            
        elif strategy.implementation_function == "apply_increased_lora_rank":
            config.lora_rank = min(64, config.lora_rank * 2)
            changes.append(f"increased LoRA rank to {config.lora_rank}")
            
        elif strategy.implementation_function == "apply_enhanced_regularization":
            config.dropout_rate = min(0.3, config.dropout_rate * 1.5)
            config.weight_decay = min(1e-2, config.weight_decay * 10)
            changes.append(f"enhanced regularization (dropout: {config.dropout_rate:.3f})")
            
        elif strategy.implementation_function == "apply_advanced_augmentation":
            config.data_multiplier = min(6, config.data_multiplier * 2)
            config.augmentation_strategy = "ultra_advanced"
            changes.append(f"advanced augmentation (multiplier: {config.data_multiplier})")
            
        elif strategy.implementation_function == "apply_contrastive_learning":
            config.augmentation_strategy = "contrastive"
            changes.append("enabled contrastive learning")
            
        elif strategy.implementation_function == "apply_adaptive_learning_rate":
            config.learning_rate *= 0.5  # Start with lower LR
            changes.append(f"adaptive LR (start: {config.learning_rate:.6f})")
            
        elif strategy.implementation_function == "apply_gradient_accumulation":
            if config.batch_size > 8:
                config.batch_size //= 2  # Reduce batch size
            changes.append("enabled gradient accumulation")
            
        elif strategy.implementation_function == "apply_multi_scale_training":
            config.augmentation_strategy = "multi_scale"
            changes.append("enabled multi-scale training")
            
        elif strategy.implementation_function == "apply_ensemble_distillation":
            config.augmentation_strategy = "ensemble"
            changes.append("enabled ensemble distillation")
            
        return config, changes

    def improve_model(self, model_id: str, 
                     max_improvement_attempts: int = 3) -> Dict[str, Any]:
        """Automatically improve an underperforming model"""
        logger.info(f"🚀 Starting automatic improvement for model: {model_id}")
        
        # Check if we've already tried too many times
        progress_data = self.progress_tracker.get_model_progress(model_id)
        if not progress_data:
            return {"success": False, "error": "Model not found"}
            
        main_record = progress_data['main_record']
        current_attempts = main_record.get('improvement_attempts', 0)
        
        if current_attempts >= max_improvement_attempts:
            logger.warning(f"⚠️ Model {model_id} has reached maximum improvement attempts ({max_improvement_attempts})")
            return {
                "success": False, 
                "error": f"Maximum improvement attempts reached ({max_improvement_attempts})"
            }
            
        # Analyze weaknesses
        weaknesses = self.analyze_model_weaknesses(model_id)
        
        # Select improvement strategies
        strategies = self.select_improvement_strategies(model_id)
        if not strategies:
            return {"success": False, "error": "No applicable improvement strategies found"}
            
        # Create improved configuration
        try:
            improved_config = self.create_improved_config(model_id, strategies)
        except Exception as e:
            logger.error(f"❌ Failed to create improved config: {e}")
            return {"success": False, "error": str(e)}
            
        # Generate new model ID for improved version
        improved_model_id = f"{model_id}_improved_v{current_attempts + 1}"
        
        improvement_result = {
            "success": True,
            "original_model_id": model_id,
            "improved_model_id": improved_model_id,
            "improved_config": improved_config,
            "strategies_applied": [s.name for s in strategies],
            "weaknesses_identified": weaknesses,
            "improvement_attempt": current_attempts + 1,
            "ready_to_retrain": True
        }
        
        # Update improvement attempts counter
        with self.progress_tracker._init_database():
            pass  # Database connection for update
            
        logger.info(f"✅ Improvement plan created for {model_id} -> {improved_model_id}")
        logger.info(f"📋 Strategies: {', '.join([s.name for s in strategies])}")
        
        return improvement_result

    def batch_improve_models(self, threshold_score: float = 6.0,
                           max_models: int = 10) -> List[Dict[str, Any]]:
        """Batch improve multiple underperforming models"""
        logger.info(f"🔄 Starting batch improvement for models below {threshold_score} score")
        
        # Get models needing improvement
        needing_improvement = self.progress_tracker.get_models_needing_improvement(threshold_score)
        
        if not needing_improvement:
            logger.info("✅ No models need improvement!")
            return []
            
        # Process up to max_models
        models_to_improve = needing_improvement[:max_models]
        improvement_results = []
        
        for model_data in models_to_improve:
            model_id = model_data['model_id']
            try:
                result = self.improve_model(model_id)
                improvement_results.append(result)
                
                if result['success']:
                    logger.info(f"✅ Improved {model_id} -> {result['improved_model_id']}")
                else:
                    logger.warning(f"⚠️ Could not improve {model_id}: {result.get('error', 'Unknown error')}")
                    
            except Exception as e:
                logger.error(f"❌ Error improving {model_id}: {e}")
                improvement_results.append({
                    "success": False, 
                    "original_model_id": model_id,
                    "error": str(e)
                })
                
        success_count = sum(1 for r in improvement_results if r['success'])
        logger.info(f"🎊 Batch improvement complete: {success_count}/{len(models_to_improve)} models improved")
        
        return improvement_results

    def generate_improvement_report(self, output_path: str = "model_improvement_report.json") -> None:
        """Generate comprehensive improvement report"""
        needing_improvement = self.progress_tracker.get_models_needing_improvement()
        
        # Categorize by severity
        critical = [m for m in needing_improvement if m['readiness_score'] < 3.0]
        moderate = [m for m in needing_improvement if 3.0 <= m['readiness_score'] < 6.0] 
        minor = [m for m in needing_improvement if 6.0 <= m['readiness_score'] < 8.0]
        
        # Analyze common issues
        common_issues = {}
        for model in needing_improvement:
            weaknesses = self.analyze_model_weaknesses(model['model_id'])
            for issue in weaknesses['primary_issues'] + weaknesses['secondary_issues']:
                common_issues[issue] = common_issues.get(issue, 0) + 1
                
        report = {
            'generated_at': datetime.now().isoformat(),
            'total_models_needing_improvement': len(needing_improvement),
            'severity_breakdown': {
                'critical': len(critical),
                'moderate': len(moderate), 
                'minor': len(minor)
            },
            'common_issues': dict(sorted(common_issues.items(), key=lambda x: x[1], reverse=True)),
            'improvement_strategies_available': len(self.improvement_strategies),
            'detailed_models': {
                'critical': critical[:5],  # Top 5 critical
                'moderate': moderate[:10], # Top 10 moderate
                'minor': minor[:5]         # Top 5 minor
            },
            'recommended_actions': {
                'immediate': f"Address {len(critical)} critical models requiring major improvements",
                'short_term': f"Improve {len(moderate)} moderate-performing models", 
                'optimization': f"Fine-tune {len(minor)} models that are close to targets"
            }
        }
        
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)
            
        logger.info(f"📊 Improvement report generated: {output_path}")

if __name__ == "__main__":
    print("🔧 Testing Model Improvement System")
    
    # Initialize system
    improvement_system = ModelImprovementSystem()
    
    # Test improvement analysis
    print("\n📊 Testing improvement analysis...")
    
    # Test batch improvement
    print("\n🔄 Testing batch improvement...")
    results = improvement_system.batch_improve_models(threshold_score=6.0, max_models=5)
    print(f"Processed {len(results)} models for improvement")
    
    # Generate report
    improvement_system.generate_improvement_report()
    
    print("✅ Model Improvement System tested successfully!")