#!/usr/bin/env python3
"""
Model Progress Tracker - Comprehensive logging and improvement system
Tracks all model training attempts with detailed metrics and automatic improvement suggestions
"""

import sqlite3
import json
import logging
import time
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import torch
import numpy as np

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ModelStatus(Enum):
    """Model training status enumeration"""
    QUEUED = "queued"
    TRAINING = "training"
    COMPLETED = "completed"
    FAILED = "failed"
    IMPROVING = "improving"
    PRODUCTION_READY = "production_ready"

@dataclass
class TrainingMetrics:
    """Comprehensive training metrics structure"""
    # Core metrics
    readiness_score: float = 0.0
    final_loss: float = float('inf')
    best_loss: float = float('inf')
    epochs_trained: int = 0
    training_time_minutes: float = 0.0
    
    # Quality metrics
    creative_quality: float = 0.0
    perceptual_similarity: float = 0.0
    convergence_stability: float = 0.0
    overfitting_risk: float = 0.0
    
    # Phase-specific metrics (for curriculum learning)
    phases_completed: int = 0
    early_stopping_triggered: bool = False
    best_epoch: int = 0
    
    # Hardware/Resource usage
    peak_memory_mb: float = 0.0
    gpu_utilization: float = 0.0
    
    # Data quality
    training_samples: int = 0
    data_diversity_score: float = 0.0
    augmentation_effectiveness: float = 0.0

@dataclass
class TrainingConfig:
    """Training configuration snapshot"""
    learning_rate: float = 0.001
    batch_size: int = 32
    lora_rank: int = 32
    dropout_rate: float = 0.1
    weight_decay: float = 1e-4
    curriculum_phases: int = 3
    early_stopping_patience: int = 15
    data_multiplier: int = 3
    augmentation_strategy: str = "advanced"

@dataclass
class ImprovementRecommendation:
    """Automatic improvement recommendation"""
    category: str  # "curriculum", "parameters", "data", "architecture"
    priority: str  # "high", "medium", "low" 
    description: str
    suggested_changes: Dict[str, Any]
    expected_improvement: float  # Estimated improvement (0-1)
    confidence: float  # Confidence in recommendation (0-1)

class ModelProgressTracker:
    """Comprehensive model progress tracking and improvement system"""
    
    def __init__(self, db_path: str = "model_progress.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(exist_ok=True)
        
        # Initialize database
        self._init_database()
        
        # Performance benchmarks for improvement suggestions
        self.benchmarks = {
            'readiness_score': {'excellent': 9.0, 'good': 7.0, 'acceptable': 5.0},
            'creative_quality': {'excellent': 0.8, 'good': 0.6, 'acceptable': 0.4},
            'convergence_stability': {'excellent': 0.9, 'good': 0.7, 'acceptable': 0.5}
        }
        
        logger.info(f"🗃️ Model Progress Tracker initialized: {self.db_path}")

    def _init_database(self):
        """Initialize SQLite database with comprehensive schema"""
        with sqlite3.connect(self.db_path) as conn:
            # Main training records table
            conn.execute('''
                CREATE TABLE IF NOT EXISTS training_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    model_id TEXT UNIQUE NOT NULL,
                    gif_source TEXT NOT NULL,
                    status TEXT NOT NULL,
                    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    completed_at TIMESTAMP,
                    training_metrics TEXT,  -- JSON
                    training_config TEXT,   -- JSON
                    error_message TEXT,
                    model_path TEXT,
                    grade TEXT,
                    improvement_attempts INTEGER DEFAULT 0
                )
            ''')
            
            # Improvement recommendations table
            conn.execute('''
                CREATE TABLE IF NOT EXISTS improvement_recommendations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    model_id TEXT NOT NULL,
                    recommendation TEXT,  -- JSON
                    applied BOOLEAN DEFAULT 0,
                    applied_at TIMESTAMP,
                    result_improvement REAL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (model_id) REFERENCES training_records (model_id)
                )
            ''')
            
            # Training history for detailed tracking
            conn.execute('''
                CREATE TABLE IF NOT EXISTS training_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    model_id TEXT NOT NULL,
                    epoch INTEGER NOT NULL,
                    phase TEXT,
                    loss REAL,
                    metrics TEXT,  -- JSON
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (model_id) REFERENCES training_records (model_id)
                )
            ''')
            
            conn.commit()

    def start_training(self, model_id: str, gif_source: str, config: TrainingConfig) -> None:
        """Start tracking a new training session"""
        with sqlite3.connect(self.db_path) as conn:
            try:
                conn.execute('''
                    INSERT OR REPLACE INTO training_records 
                    (model_id, gif_source, status, training_config, started_at)
                    VALUES (?, ?, ?, ?, ?)
                ''', (
                    model_id, gif_source, ModelStatus.TRAINING.value,
                    json.dumps(asdict(config)), datetime.now()
                ))
                conn.commit()
                logger.info(f"📊 Started tracking training: {model_id}")
            except Exception as e:
                logger.error(f"Failed to start training tracking: {e}")

    def log_epoch_progress(self, model_id: str, epoch: int, phase: str, 
                          loss: float, metrics: Dict[str, Any]) -> None:
        """Log progress for a specific epoch"""
        with sqlite3.connect(self.db_path) as conn:
            try:
                conn.execute('''
                    INSERT INTO training_history 
                    (model_id, epoch, phase, loss, metrics)
                    VALUES (?, ?, ?, ?, ?)
                ''', (model_id, epoch, phase, loss, json.dumps(metrics)))
                conn.commit()
            except Exception as e:
                logger.error(f"Failed to log epoch progress: {e}")

    def complete_training(self, model_id: str, metrics: TrainingMetrics, 
                         model_path: Optional[str] = None, 
                         grade: Optional[str] = None,
                         error_message: Optional[str] = None) -> None:
        """Complete training session with final metrics"""
        status = ModelStatus.FAILED.value if error_message else ModelStatus.COMPLETED.value
        
        with sqlite3.connect(self.db_path) as conn:
            try:
                conn.execute('''
                    UPDATE training_records 
                    SET status = ?, completed_at = ?, training_metrics = ?, 
                        model_path = ?, grade = ?, error_message = ?
                    WHERE model_id = ?
                ''', (
                    status, datetime.now(), json.dumps(asdict(metrics)),
                    model_path, grade, error_message, model_id
                ))
                conn.commit()
                
                # Generate improvement recommendations if needed
                if status == ModelStatus.COMPLETED.value:
                    self._generate_improvement_recommendations(model_id, metrics)
                    
                logger.info(f"📋 Completed tracking for {model_id}: {status} (Grade: {grade})")
                
            except Exception as e:
                logger.error(f"Failed to complete training tracking: {e}")

    def _generate_improvement_recommendations(self, model_id: str, 
                                           metrics: TrainingMetrics) -> List[ImprovementRecommendation]:
        """Generate automatic improvement recommendations based on metrics"""
        recommendations = []
        
        # Readiness score analysis
        if metrics.readiness_score < self.benchmarks['readiness_score']['acceptable']:
            if metrics.epochs_trained < 100:
                recommendations.append(ImprovementRecommendation(
                    category="curriculum",
                    priority="high",
                    description="Increase training duration - model appears undertrained",
                    suggested_changes={
                        "max_epochs_per_phase": [200, 300, 400],
                        "early_stopping_patience": 25
                    },
                    expected_improvement=0.3,
                    confidence=0.8
                ))
                
            if metrics.convergence_stability < 0.5:
                recommendations.append(ImprovementRecommendation(
                    category="parameters",
                    priority="high", 
                    description="Reduce learning rate for better convergence stability",
                    suggested_changes={
                        "learning_rate_schedule": [0.0005, 0.0002, 0.0001],
                        "warmup_epochs": 10
                    },
                    expected_improvement=0.25,
                    confidence=0.7
                ))
                
        # Creative quality analysis
        if metrics.creative_quality < self.benchmarks['creative_quality']['acceptable']:
            recommendations.append(ImprovementRecommendation(
                category="data",
                priority="medium",
                description="Enhance data diversity and augmentation",
                suggested_changes={
                    "data_multiplier": metrics.training_samples * 2 if metrics.training_samples < 1000 else metrics.data_multiplier * 1.5,
                    "augmentation_strategy": "ultra_advanced",
                    "contrastive_learning": True
                },
                expected_improvement=0.2,
                confidence=0.6
            ))
            
        # Architecture recommendations
        if metrics.overfitting_risk > 0.7:
            recommendations.append(ImprovementRecommendation(
                category="architecture",
                priority="medium",
                description="Increase regularization to prevent overfitting",
                suggested_changes={
                    "dropout_rate": min(0.3, metrics.overfitting_risk * 0.4),
                    "weight_decay": 1e-3,
                    "batch_size": 16  # Smaller batches for regularization
                },
                expected_improvement=0.15,
                confidence=0.75
            ))
            
        # Save recommendations to database
        with sqlite3.connect(self.db_path) as conn:
            for rec in recommendations:
                try:
                    conn.execute('''
                        INSERT INTO improvement_recommendations 
                        (model_id, recommendation)
                        VALUES (?, ?)
                    ''', (model_id, json.dumps(asdict(rec))))
                    conn.commit()
                except Exception as e:
                    logger.error(f"Failed to save recommendation: {e}")
                    
        logger.info(f"💡 Generated {len(recommendations)} improvement recommendations for {model_id}")
        return recommendations

    def get_model_progress(self, model_id: str) -> Optional[Dict[str, Any]]:
        """Get comprehensive progress information for a specific model"""
        with sqlite3.connect(self.db_path) as conn:
            # Get main record
            cursor = conn.execute('''
                SELECT * FROM training_records WHERE model_id = ?
            ''', (model_id,))
            
            record = cursor.fetchone()
            if not record:
                return None
                
            columns = [desc[0] for desc in cursor.description]
            main_data = dict(zip(columns, record))
            
            # Get training history
            cursor = conn.execute('''
                SELECT epoch, phase, loss, metrics FROM training_history 
                WHERE model_id = ? ORDER BY epoch
            ''', (model_id,))
            
            history = []
            for row in cursor.fetchall():
                epoch, phase, loss, metrics_json = row
                metrics = json.loads(metrics_json) if metrics_json else {}
                history.append({
                    'epoch': epoch, 'phase': phase, 'loss': loss, 'metrics': metrics
                })
                
            # Get recommendations
            cursor = conn.execute('''
                SELECT recommendation, applied FROM improvement_recommendations 
                WHERE model_id = ? ORDER BY created_at DESC
            ''', (model_id,))
            
            recommendations = []
            for row in cursor.fetchall():
                rec_json, applied = row
                rec_data = json.loads(rec_json)
                rec_data['applied'] = bool(applied)
                recommendations.append(rec_data)
                
            return {
                'main_record': main_data,
                'training_history': history, 
                'recommendations': recommendations
            }

    def get_models_needing_improvement(self, threshold_score: float = 6.0) -> List[Dict[str, Any]]:
        """Get models that need improvement based on performance thresholds"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute('''
                SELECT model_id, gif_source, training_metrics, grade, improvement_attempts
                FROM training_records 
                WHERE status = ? AND training_metrics IS NOT NULL
                ORDER BY started_at DESC
            ''', (ModelStatus.COMPLETED.value,))
            
            needing_improvement = []
            
            for row in cursor.fetchall():
                model_id, gif_source, metrics_json, grade, attempts = row
                metrics = json.loads(metrics_json)
                
                readiness_score = metrics.get('readiness_score', 0.0)
                
                if readiness_score < threshold_score:
                    needing_improvement.append({
                        'model_id': model_id,
                        'gif_source': gif_source,
                        'readiness_score': readiness_score,
                        'grade': grade,
                        'improvement_attempts': attempts,
                        'metrics': metrics
                    })
                    
            return needing_improvement

    def apply_improvement_recommendations(self, model_id: str, 
                                        recommendation_ids: Optional[List[int]] = None) -> TrainingConfig:
        """Apply improvement recommendations to create new training config"""
        with sqlite3.connect(self.db_path) as conn:
            # Get current config
            cursor = conn.execute('''
                SELECT training_config FROM training_records WHERE model_id = ?
            ''', (model_id,))
            
            record = cursor.fetchone()
            if not record:
                raise ValueError(f"Model {model_id} not found")
                
            current_config = TrainingConfig(**json.loads(record[0]))
            
            # Get recommendations to apply
            if recommendation_ids:
                placeholders = ','.join('?' * len(recommendation_ids))
                cursor = conn.execute(f'''
                    SELECT recommendation FROM improvement_recommendations 
                    WHERE model_id = ? AND id IN ({placeholders})
                ''', [model_id] + recommendation_ids)
            else:
                cursor = conn.execute('''
                    SELECT recommendation FROM improvement_recommendations 
                    WHERE model_id = ? AND applied = 0 
                    ORDER BY created_at DESC LIMIT 3
                ''', (model_id,))
                
            recommendations = [json.loads(row[0]) for row in cursor.fetchall()]
            
            # Apply recommendations
            improved_config = current_config
            changes_applied = []
            
            for rec in recommendations:
                suggested = rec['suggested_changes']
                
                for param, value in suggested.items():
                    if hasattr(improved_config, param):
                        setattr(improved_config, param, value)
                        changes_applied.append(f"{param}: {value}")
                        
            logger.info(f"🔧 Applied improvements to {model_id}: {', '.join(changes_applied)}")
            return improved_config

    def get_training_summary(self, days: int = 7) -> Dict[str, Any]:
        """Get comprehensive training summary for the last N days"""
        with sqlite3.connect(self.db_path) as conn:
            cutoff_date = datetime.now() - timedelta(days=days)
            
            # Overall stats
            cursor = conn.execute('''
                SELECT status, COUNT(*) as count FROM training_records 
                WHERE started_at >= ? GROUP BY status
            ''', (cutoff_date,))
            
            status_counts = dict(cursor.fetchall())
            
            # Grade distribution
            cursor = conn.execute('''
                SELECT grade, COUNT(*) as count FROM training_records 
                WHERE started_at >= ? AND grade IS NOT NULL GROUP BY grade
            ''', (cutoff_date,))
            
            grade_counts = dict(cursor.fetchall())
            
            # Best performing models
            cursor = conn.execute('''
                SELECT model_id, gif_source, training_metrics, grade 
                FROM training_records 
                WHERE started_at >= ? AND training_metrics IS NOT NULL 
                ORDER BY json_extract(training_metrics, '$.readiness_score') DESC 
                LIMIT 10
            ''', (cutoff_date,))
            
            top_models = []
            for row in cursor.fetchall():
                model_id, gif_source, metrics_json, grade = row
                metrics = json.loads(metrics_json)
                top_models.append({
                    'model_id': model_id,
                    'gif_source': gif_source,
                    'readiness_score': metrics.get('readiness_score', 0),
                    'grade': grade
                })
                
            return {
                'period_days': days,
                'status_distribution': status_counts,
                'grade_distribution': grade_counts,
                'top_performing_models': top_models,
                'total_models': sum(status_counts.values()),
                'success_rate': status_counts.get('completed', 0) / max(1, sum(status_counts.values())) * 100
            }

    def export_progress_report(self, output_path: str = "model_progress_report.json") -> None:
        """Export comprehensive progress report"""
        summary = self.get_training_summary(days=30)
        needing_improvement = self.get_models_needing_improvement()
        
        report = {
            'generated_at': datetime.now().isoformat(),
            'summary_30_days': summary,
            'models_needing_improvement': needing_improvement[:20],  # Top 20
            'improvement_opportunities': len(needing_improvement),
            'recommendations': {
                'high_priority_fixes': len([m for m in needing_improvement 
                                          if m['readiness_score'] < 3.0]),
                'medium_priority_improvements': len([m for m in needing_improvement 
                                                   if 3.0 <= m['readiness_score'] < 6.0]),
                'fine_tuning_candidates': len([m for m in needing_improvement 
                                             if 6.0 <= m['readiness_score'] < 8.0])
            }
        }
        
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)
            
        logger.info(f"📊 Progress report exported: {output_path}")

# Integration helper for existing training systems
class TrainingProgressWrapper:
    """Wrapper to easily integrate progress tracking into existing training loops"""
    
    def __init__(self, model_id: str, gif_source: str, config: TrainingConfig):
        self.tracker = ModelProgressTracker()
        self.model_id = model_id
        self.gif_source = gif_source
        
        # Start tracking
        self.tracker.start_training(model_id, gif_source, config)
        
    def log_epoch(self, epoch: int, phase: str, loss: float, **kwargs):
        """Log epoch progress with additional metrics"""
        self.tracker.log_epoch_progress(self.model_id, epoch, phase, loss, kwargs)
        
    def complete_success(self, metrics: TrainingMetrics, model_path: str, grade: str):
        """Complete successful training"""
        self.tracker.complete_training(self.model_id, metrics, model_path, grade)
        
    def complete_failure(self, error_message: str):
        """Complete failed training"""
        metrics = TrainingMetrics()  # Empty metrics for failed training
        self.tracker.complete_training(self.model_id, metrics, error_message=error_message)

if __name__ == "__main__":
    # Test the system
    print("🧪 Testing Model Progress Tracking System")
    
    tracker = ModelProgressTracker()
    
    # Simulate some training sessions
    config = TrainingConfig(learning_rate=0.001, batch_size=32)
    metrics = TrainingMetrics(
        readiness_score=4.5,
        final_loss=0.25,
        epochs_trained=150,
        creative_quality=0.3,
        convergence_stability=0.4
    )
    
    # Test tracking
    tracker.start_training("test_model_1", "test.gif", config)
    tracker.log_epoch_progress("test_model_1", 50, "foundation", 0.35, {"quality": 0.2})
    tracker.complete_training("test_model_1", metrics, "model.pth", "C")
    
    # Test improvement recommendations
    recommendations = tracker.get_model_progress("test_model_1")
    print(f"📋 Generated recommendations: {len(recommendations['recommendations'])}")
    
    # Test summary
    summary = tracker.get_training_summary()
    print(f"📊 Training summary: {summary}")
    
    # Export report
    tracker.export_progress_report()
    
    print("✅ Model Progress Tracking System tested successfully!")