"""
Continuous Learning
===================

Adaptive security models with continuous threat intelligence updates.
Implements concepts from "AI for Military Applications with Blockchain" (Ch. 10, pages 340-350)

Key capabilities:
- Adaptive ML model updates
- Threat intelligence integration
- Adversarial learning
- Model retraining automation
- Performance monitoring
- Drift detection

Usage:
    from core.intelligence.military.cybersecurity import ContinuousLearning, ThreatIntelligence

    learner = ContinuousLearning()
    intel = ThreatIntelligence(
        source="CERT",
        threat_type="malware",
        indicators=["hash123", "domain.evil"]
    )
    learner.ingest_intelligence(intel)
    learner.retrain_model()
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple
import math
import random

try:
    from ...base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class IntelligenceSource(Enum):
    """Threat intelligence sources."""
    CERT = "cert"
    ISAC = "information_sharing_analysis_center"
    OSINT = "open_source_intelligence"
    INTERNAL = "internal_detection"
    VENDOR = "security_vendor"
    GOVERNMENT = "government_agency"
    COMMUNITY = "security_community"


class ModelType(Enum):
    """ML model types for security."""
    ANOMALY_DETECTOR = "anomaly_detector"
    CLASSIFIER = "classifier"
    BEHAVIORAL = "behavioral_analyzer"
    SIGNATURE = "signature_matcher"
    PREDICTIVE = "predictive_threat"


class UpdateStrategy(Enum):
    """Model update strategies."""
    IMMEDIATE = "immediate"
    SCHEDULED = "scheduled"
    THRESHOLD = "threshold_based"
    VALIDATION = "validated_update"


@dataclass
class ThreatIntelligence:
    """Threat intelligence feed item."""
    intel_id: str = ""
    source: IntelligenceSource = IntelligenceSource.INTERNAL
    threat_type: str = ""
    indicators: List[str] = field(default_factory=list)
    confidence: float = 0.8
    severity: str = "medium"
    description: str = ""
    timestamp: datetime = field(default_factory=datetime.utcnow)
    ttl: int = 86400  # Time to live in seconds
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        if not self.intel_id:
            import hashlib
            data = f"{self.source.value}_{self.threat_type}_{self.timestamp.isoformat()}"
            self.intel_id = hashlib.md5(data.encode()).hexdigest()[:16]


@dataclass
class ModelUpdate:
    """Model update record."""
    update_id: str
    model_type: ModelType
    version: str
    accuracy_before: float
    accuracy_after: float
    samples_added: int
    timestamp: datetime = field(default_factory=datetime.utcnow)
    description: str = ""


@dataclass
class AdversarialSample:
    """Adversarial training sample."""
    sample_id: str
    original_label: str
    adversarial_label: str
    perturbation: float
    success: bool
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class LearningMetrics:
    """Continuous learning performance metrics."""
    model_version: str
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    false_positive_rate: float
    false_negative_rate: float
    detection_rate: float
    training_samples: int
    last_update: datetime = field(default_factory=datetime.utcnow)


class ContinuousLearning(BaseModule):
    """
    Continuous learning system for adaptive security.
    
    Features from book (Chapter 10, pages 340-350):
    1. Incremental Learning - Online model updates
    2. Threat Intelligence Integration - Multi-source feeds
    3. Adversarial Training - Robustness against attacks
    4. Model Retraining - Automated updates
    5. Performance Monitoring - Drift detection
    6. Validation Pipeline - Safe model deployment
    """

    # Update thresholds
    ACCURACY_THRESHOLD = 0.85
    DRIFT_THRESHOLD = 0.15
    RETRAIN_SAMPLE_COUNT = 1000
    
    # Intelligence TTL
    INTEL_DEFAULT_TTL = 86400  # 24 hours

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Model registry
        self.models: Dict[ModelType, Dict[str, Any]] = {
            ModelType.ANOMALY_DETECTOR: {
                "version": "1.0.0",
                "accuracy": 0.90,
                "samples": 10000,
                "features": ["frequency", "size", "pattern", "behavior"],
            },
            ModelType.CLASSIFIER: {
                "version": "1.0.0",
                "accuracy": 0.85,
                "samples": 5000,
                "classes": 15,  # Number of threat types
            },
            ModelType.BEHAVIORAL: {
                "version": "1.0.0",
                "accuracy": 0.88,
                "samples": 8000,
                "features": ["protocol", "timing", "volume"],
            },
        }
        
        # Intelligence feeds
        self.intelligence_feeds: List[ThreatIntelligence] = []
        self.processed_intel: Set[str] = set()
        
        # Training data
        self.training_samples: List[Dict[str, Any]] = []
        self.adversarial_samples: List[AdversarialSample] = []
        
        # Update history
        self.model_updates: List[ModelUpdate] = []
        self.metrics_history: List[LearningMetrics] = []
        
        # Statistics
        self.total_updates: int = 0
        self.total_intel_ingested: int = 0
        self.adversarial_tests: int = 0

    def ingest_intelligence(self, intel: ThreatIntelligence):
        """
        Ingest threat intelligence feed.
        
        Process:
        1. Validate intelligence
        2. Extract indicators
        3. Update threat models
        4. Trigger retraining if needed
        """
        # Check if already processed
        if intel.intel_id in self.processed_intel:
            return
        
        # Validate intelligence
        if not self._validate_intelligence(intel):
            return
        
        # Add to feeds
        self.intelligence_feeds.append(intel)
        self.processed_intel.add(intel.intel_id)
        self.total_intel_ingested += 1
        
        # Extract training samples from indicators
        samples = self._extract_training_samples(intel)
        self.training_samples.extend(samples)
        
        # Check if retraining needed
        if len(self.training_samples) >= self.RETRAIN_SAMPLE_COUNT:
            self.retrain_model(ModelType.CLASSIFIER)

    def retrain_model(self, model_type: ModelType) -> ModelUpdate:
        """
        Retrain ML model with new data.
        
        Process:
        1. Prepare training data
        2. Train updated model
        3. Validate performance
        4. Deploy if improved
        """
        if model_type not in self.models:
            raise ValueError(f"Unknown model type: {model_type}")
        
        model = self.models[model_type]
        
        # Get current metrics
        accuracy_before = model["accuracy"]
        
        # Simulate training (in real system, would train actual ML model)
        new_samples = len(self.training_samples)
        accuracy_after = self._simulate_training(model_type, new_samples)
        
        # Create update record
        update = ModelUpdate(
            update_id=f"UPDATE_{self.total_updates:04d}",
            model_type=model_type,
            version=self._increment_version(model["version"]),
            accuracy_before=accuracy_before,
            accuracy_after=accuracy_after,
            samples_added=new_samples,
            description=f"Retrained with {new_samples} new samples",
        )
        
        # Update model if improved
        if accuracy_after >= accuracy_before - 0.02:  # Allow small degradation
            model["version"] = update.version
            model["accuracy"] = accuracy_after
            model["samples"] += new_samples
            
            # Clear training buffer
            self.training_samples = []
            
            self.model_updates.append(update)
            self.total_updates += 1
        
        return update

    def _simulate_training(self, model_type: ModelType, new_samples: int) -> float:
        """Simulate model training (placeholder for real ML training)."""
        current_accuracy = self.models[model_type]["accuracy"]
        current_samples = self.models[model_type]["samples"]
        
        # Simulate improvement from more data
        # Logarithmic improvement with diminishing returns
        total_samples = current_samples + new_samples
        improvement = 0.01 * math.log(1 + new_samples / max(current_samples, 1000))
        
        # Add some randomness
        noise = random.uniform(-0.01, 0.02)
        
        new_accuracy = min(0.99, current_accuracy + improvement + noise)
        return new_accuracy

    def adversarial_training(self, num_samples: int = 100) -> List[AdversarialSample]:
        """
        Generate and train on adversarial samples.
        
        Adversarial training improves robustness against evasion attacks.
        """
        adversarial_samples = []
        
        for i in range(num_samples):
            # Simulate adversarial sample generation
            sample = self._generate_adversarial_sample(i)
            adversarial_samples.append(sample)
            
            # Add to training data
            self.training_samples.append({
                "type": "adversarial",
                "label": sample.adversarial_label,
                "perturbation": sample.perturbation,
            })
            
            self.adversarial_tests += 1
        
        self.adversarial_samples.extend(adversarial_samples)
        
        # Retrain with adversarial samples
        if len(adversarial_samples) >= 50:
            self.retrain_model(ModelType.CLASSIFIER)
        
        return adversarial_samples

    def _generate_adversarial_sample(self, idx: int) -> AdversarialSample:
        """Generate adversarial sample."""
        # Simulate adversarial perturbation
        perturbation = random.uniform(0.01, 0.2)
        
        # Success probability (higher perturbation = higher success)
        success_prob = min(0.9, perturbation * 3)
        success = random.random() < success_prob
        
        return AdversarialSample(
            sample_id=f"ADV_{idx:04d}",
            original_label="benign",
            adversarial_label="malicious" if success else "benign",
            perturbation=perturbation,
            success=success,
        )

    def detect_model_drift(self, model_type: ModelType) -> Tuple[bool, float]:
        """
        Detect model performance drift.
        
        Returns:
            (has_drifted, drift_amount)
        """
        if model_type not in self.models:
            return (False, 0.0)
        
        # Get current accuracy
        current_accuracy = self.models[model_type]["accuracy"]
        
        # Get baseline accuracy (from first metrics)
        if self.metrics_history:
            baseline_metrics = [m for m in self.metrics_history if m.model_version.startswith("1.0")]
            if baseline_metrics:
                baseline_accuracy = baseline_metrics[0].accuracy
                drift = baseline_accuracy - current_accuracy
                
                has_drifted = drift >= self.DRIFT_THRESHOLD
                return (has_drifted, drift)
        
        return (False, 0.0)

    def update_metrics(self, model_type: ModelType, metrics: LearningMetrics):
        """Update performance metrics."""
        self.metrics_history.append(metrics)
        
        # Check for drift
        has_drifted, drift_amount = self.detect_model_drift(model_type)
        
        if has_drifted:
            # Auto-retrain on significant drift
            self.retrain_model(model_type)

    def cleanup_expired_intelligence(self):
        """Remove expired threat intelligence."""
        now = datetime.utcnow()
        
        # Filter out expired intelligence
        self.intelligence_feeds = [
            intel for intel in self.intelligence_feeds
            if (now - intel.timestamp).total_seconds() < intel.ttl
        ]

    def _validate_intelligence(self, intel: ThreatIntelligence) -> bool:
        """Validate threat intelligence."""
        # Check confidence threshold
        if intel.confidence < 0.5:
            return False
        
        # Check required fields
        if not intel.threat_type or not intel.indicators:
            return False
        
        # Check source reliability
        trusted_sources = {
            IntelligenceSource.CERT,
            IntelligenceSource.GOVERNMENT,
            IntelligenceSource.VENDOR,
        }
        
        if intel.source in trusted_sources:
            return True
        
        # Lower confidence sources need higher confidence scores
        if intel.source in {IntelligenceSource.OSINT, IntelligenceSource.COMMUNITY}:
            return intel.confidence >= 0.7
        
        return True

    def _extract_training_samples(self, intel: ThreatIntelligence) -> List[Dict[str, Any]]:
        """Extract training samples from threat intelligence."""
        samples = []
        
        for indicator in intel.indicators:
            sample = {
                "type": intel.threat_type,
                "indicator": indicator,
                "confidence": intel.confidence,
                "source": intel.source.value,
                "timestamp": intel.timestamp,
            }
            samples.append(sample)
        
        return samples

    def _increment_version(self, version: str) -> str:
        """Increment semantic version."""
        parts = version.split(".")
        if len(parts) == 3:
            major, minor, patch = parts
            patch = str(int(patch) + 1)
            return f"{major}.{minor}.{patch}"
        return version

    def get_model_info(self, model_type: ModelType) -> Dict[str, Any]:
        """Get model information."""
        if model_type not in self.models:
            return {}
        
        model = self.models[model_type]
        
        # Get latest metrics
        latest_metrics = None
        for metrics in reversed(self.metrics_history):
            if metrics.model_version == model["version"]:
                latest_metrics = metrics
                break
        
        # Detect drift
        has_drifted, drift_amount = self.detect_model_drift(model_type)
        
        return {
            "type": model_type.value,
            "version": model["version"],
            "accuracy": model["accuracy"],
            "samples": model["samples"],
            "has_drifted": has_drifted,
            "drift_amount": drift_amount,
            "latest_metrics": latest_metrics,
        }

    def get_intelligence_summary(self) -> Dict[str, Any]:
        """Get threat intelligence summary."""
        # Count by source
        source_counts = {}
        for intel in self.intelligence_feeds:
            source = intel.source.value
            source_counts[source] = source_counts.get(source, 0) + 1
        
        # Count by threat type
        threat_counts = {}
        for intel in self.intelligence_feeds:
            threat_type = intel.threat_type
            threat_counts[threat_type] = threat_counts.get(threat_type, 0) + 1
        
        # Average confidence
        if self.intelligence_feeds:
            avg_confidence = sum(i.confidence for i in self.intelligence_feeds) / len(self.intelligence_feeds)
        else:
            avg_confidence = 0.0
        
        return {
            "total_feeds": len(self.intelligence_feeds),
            "sources": source_counts,
            "threat_types": threat_counts,
            "avg_confidence": avg_confidence,
            "total_ingested": self.total_intel_ingested,
        }

    def get_statistics(self) -> Dict[str, Any]:
        """Get continuous learning statistics."""
        return {
            "total_updates": self.total_updates,
            "total_intel_ingested": self.total_intel_ingested,
            "adversarial_tests": self.adversarial_tests,
            "training_samples": len(self.training_samples),
            "models_tracked": len(self.models),
            "active_intelligence": len(self.intelligence_feeds),
        }


# Example usage
if __name__ == "__main__":
    print("=== CONTINUOUS LEARNING DEMO ===\n")
    
    learner = ContinuousLearning()
    
    print("=== INITIAL MODEL STATE ===")
    for model_type in [ModelType.ANOMALY_DETECTOR, ModelType.CLASSIFIER]:
        info = learner.get_model_info(model_type)
        print(f"{model_type.value}:")
        print(f"  Version: {info['version']}")
        print(f"  Accuracy: {info['accuracy']:.2%}")
        print(f"  Samples: {info['samples']}")
    
    print("\n=== INGESTING THREAT INTELLIGENCE ===")
    
    # Intelligence from CERT
    intel1 = ThreatIntelligence(
        source=IntelligenceSource.CERT,
        threat_type="malware",
        indicators=["hash_abc123", "hash_def456", "domain.evil.com"],
        confidence=0.95,
        severity="high",
        description="New malware variant detected",
    )
    learner.ingest_intelligence(intel1)
    print(f"Ingested CERT intelligence: {intel1.threat_type}")
    
    # Intelligence from OSINT
    intel2 = ThreatIntelligence(
        source=IntelligenceSource.OSINT,
        threat_type="phishing",
        indicators=["phishing.site", "attacker@evil.com"],
        confidence=0.75,
        severity="medium",
        description="Phishing campaign targeting military",
    )
    learner.ingest_intelligence(intel2)
    print(f"Ingested OSINT intelligence: {intel2.threat_type}")
    
    # Add more samples to trigger retraining
    for i in range(20):
        intel = ThreatIntelligence(
            source=IntelligenceSource.VENDOR,
            threat_type=random.choice(["malware", "ransomware", "apt"]),
            indicators=[f"indicator_{i}_{j}" for j in range(50)],
            confidence=random.uniform(0.7, 0.95),
            severity="high",
        )
        learner.ingest_intelligence(intel)
    
    print(f"Total intelligence feeds: {learner.total_intel_ingested}")
    
    print("\n=== MODEL RETRAINING ===")
    
    update = learner.retrain_model(ModelType.CLASSIFIER)
    print(f"Update ID: {update.update_id}")
    print(f"Version: {update.version}")
    print(f"Accuracy before: {update.accuracy_before:.2%}")
    print(f"Accuracy after: {update.accuracy_after:.2%}")
    print(f"Improvement: {(update.accuracy_after - update.accuracy_before):.2%}")
    print(f"Samples added: {update.samples_added}")
    
    print("\n=== ADVERSARIAL TRAINING ===")
    
    adversarial_samples = learner.adversarial_training(num_samples=50)
    
    successful_attacks = sum(1 for s in adversarial_samples if s.success)
    print(f"Generated {len(adversarial_samples)} adversarial samples")
    print(f"Successful attacks: {successful_attacks} ({successful_attacks/len(adversarial_samples):.1%})")
    
    avg_perturbation = sum(s.perturbation for s in adversarial_samples) / len(adversarial_samples)
    print(f"Average perturbation: {avg_perturbation:.3f}")
    
    print("\n=== DRIFT DETECTION ===")
    
    for model_type in [ModelType.ANOMALY_DETECTOR, ModelType.CLASSIFIER]:
        has_drifted, drift_amount = learner.detect_model_drift(model_type)
        print(f"{model_type.value}:")
        print(f"  Has drifted: {has_drifted}")
        print(f"  Drift amount: {drift_amount:.3f}")
    
    print("\n=== INTELLIGENCE SUMMARY ===")
    
    intel_summary = learner.get_intelligence_summary()
    print(f"Active feeds: {intel_summary['total_feeds']}")
    print(f"Total ingested: {intel_summary['total_ingested']}")
    print(f"Average confidence: {intel_summary['avg_confidence']:.2%}")
    
    print("\nSources:")
    for source, count in intel_summary['sources'].items():
        print(f"  - {source}: {count}")
    
    print("\nThreat types:")
    for threat_type, count in sorted(intel_summary['threat_types'].items(), key=lambda x: x[1], reverse=True)[:5]:
        print(f"  - {threat_type}: {count}")
    
    print("\n=== UPDATED MODEL STATE ===")
    
    info = learner.get_model_info(ModelType.CLASSIFIER)
    print(f"Classifier:")
    print(f"  Version: {info['version']}")
    print(f"  Accuracy: {info['accuracy']:.2%}")
    print(f"  Samples: {info['samples']}")
    
    print("\n=== STATISTICS ===")
    
    stats = learner.get_statistics()
    print(f"Total model updates: {stats['total_updates']}")
    print(f"Total intelligence ingested: {stats['total_intel_ingested']}")
    print(f"Adversarial tests: {stats['adversarial_tests']}")
    print(f"Training samples queued: {stats['training_samples']}")
