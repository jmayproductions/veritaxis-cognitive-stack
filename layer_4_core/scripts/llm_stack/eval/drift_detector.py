"""
Drift Detector
===============

Detect when model behavior has drifted from baseline.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple
import json
from pathlib import Path
import hashlib


@dataclass
class DriftAlert:
    """Alert for detected drift."""
    alert_type: str  # "output_drift", "latency_drift", "quality_drift"
    severity: str  # "low", "medium", "high", "critical"
    prompt_id: str
    baseline_value: Any
    current_value: Any
    drift_score: float
    message: str
    timestamp: float = 0


class DriftDetector:
    """
    Detect behavioral drift in LLM outputs.
    
    Monitors:
    - Output similarity drift (responses changing)
    - Latency drift (performance degradation)
    - Quality drift (evaluation scores dropping)
    - Distribution drift (output patterns changing)
    
    Usage:
        detector = DriftDetector()
        
        # Record baseline
        detector.record_baseline("prompt_1", "Expected output", latency_ms=500)
        
        # Check for drift
        alerts = detector.check("prompt_1", "Actual output", latency_ms=800)
        
        if alerts:
            for alert in alerts:
                print(f"DRIFT: {alert.message}")
    """
    
    def __init__(
        self,
        output_similarity_threshold: float = 0.7,
        latency_drift_threshold: float = 2.0,  # 2x baseline
        quality_drift_threshold: float = 0.1,  # 10% drop
    ):
        self.output_similarity_threshold = output_similarity_threshold
        self.latency_drift_threshold = latency_drift_threshold
        self.quality_drift_threshold = quality_drift_threshold
        
        self.baselines: Dict[str, Dict[str, Any]] = {}
        self.alerts: List[DriftAlert] = []
    
    def record_baseline(
        self,
        prompt_id: str,
        output: str,
        latency_ms: float = 0,
        quality_score: float = 1.0,
        metadata: Optional[Dict[str, Any]] = None,
    ):
        """Record a baseline for comparison."""
        self.baselines[prompt_id] = {
            "output": output,
            "output_hash": self._hash_output(output),
            "output_embedding": self._simple_embedding(output),
            "latency_ms": latency_ms,
            "quality_score": quality_score,
            "metadata": metadata or {},
        }
    
    def check(
        self,
        prompt_id: str,
        output: str,
        latency_ms: float = 0,
        quality_score: Optional[float] = None,
    ) -> List[DriftAlert]:
        """Check for drift against baseline."""
        if prompt_id not in self.baselines:
            return []
        
        baseline = self.baselines[prompt_id]
        alerts = []
        
        # Check output drift
        similarity = self._compute_similarity(
            baseline["output_embedding"],
            self._simple_embedding(output)
        )
        
        if similarity < self.output_similarity_threshold:
            drift_score = 1 - similarity
            severity = self._severity_from_drift(drift_score)
            
            alert = DriftAlert(
                alert_type="output_drift",
                severity=severity,
                prompt_id=prompt_id,
                baseline_value=baseline["output"][:100],
                current_value=output[:100],
                drift_score=drift_score,
                message=f"Output drift detected: similarity={similarity:.2f} (threshold={self.output_similarity_threshold})"
            )
            alerts.append(alert)
        
        # Check latency drift
        if baseline["latency_ms"] > 0 and latency_ms > 0:
            latency_ratio = latency_ms / baseline["latency_ms"]
            
            if latency_ratio > self.latency_drift_threshold:
                alert = DriftAlert(
                    alert_type="latency_drift",
                    severity="medium" if latency_ratio < 3 else "high",
                    prompt_id=prompt_id,
                    baseline_value=baseline["latency_ms"],
                    current_value=latency_ms,
                    drift_score=latency_ratio,
                    message=f"Latency drift: {latency_ms:.0f}ms vs baseline {baseline['latency_ms']:.0f}ms ({latency_ratio:.1f}x)"
                )
                alerts.append(alert)
        
        # Check quality drift
        if quality_score is not None and baseline.get("quality_score"):
            quality_drop = baseline["quality_score"] - quality_score
            
            if quality_drop > self.quality_drift_threshold:
                alert = DriftAlert(
                    alert_type="quality_drift",
                    severity="high" if quality_drop > 0.2 else "medium",
                    prompt_id=prompt_id,
                    baseline_value=baseline["quality_score"],
                    current_value=quality_score,
                    drift_score=quality_drop,
                    message=f"Quality drift: {quality_score:.2f} vs baseline {baseline['quality_score']:.2f}"
                )
                alerts.append(alert)
        
        self.alerts.extend(alerts)
        return alerts
    
    def _hash_output(self, output: str) -> str:
        """Hash output for exact match detection."""
        return hashlib.md5(output.encode()).hexdigest()
    
    def _simple_embedding(self, text: str) -> List[float]:
        """
        Simple bag-of-words embedding for similarity.
        For production, use proper embeddings from runtime.embed()
        """
        # Normalize
        text = text.lower()
        words = text.split()
        
        # Create simple word frequency vector
        word_freq: Dict[str, int] = {}
        for word in words:
            word_freq[word] = word_freq.get(word, 0) + 1
        
        # Convert to sparse representation (word, count)
        # Store as list for JSON serialization
        return [(w, c) for w, c in sorted(word_freq.items())]
    
    def _compute_similarity(
        self,
        emb1: List[Tuple[str, int]],
        emb2: List[Tuple[str, int]]
    ) -> float:
        """Compute cosine similarity between simple embeddings."""
        # Convert to dicts
        d1 = dict(emb1)
        d2 = dict(emb2)
        
        # All words
        all_words = set(d1.keys()) | set(d2.keys())
        
        if not all_words:
            return 1.0
        
        # Compute dot product and magnitudes
        dot = sum(d1.get(w, 0) * d2.get(w, 0) for w in all_words)
        mag1 = sum(v**2 for v in d1.values()) ** 0.5
        mag2 = sum(v**2 for v in d2.values()) ** 0.5
        
        if mag1 == 0 or mag2 == 0:
            return 0.0
        
        return dot / (mag1 * mag2)
    
    def _severity_from_drift(self, drift_score: float) -> str:
        """Convert drift score to severity."""
        if drift_score > 0.5:
            return "critical"
        elif drift_score > 0.3:
            return "high"
        elif drift_score > 0.15:
            return "medium"
        return "low"
    
    def save_baselines(self, path: str):
        """Save baselines to file."""
        with open(path, "w") as f:
            json.dump(self.baselines, f, indent=2)
    
    def load_baselines(self, path: str):
        """Load baselines from file."""
        with open(path) as f:
            self.baselines = json.load(f)
    
    def get_alerts(
        self,
        severity: Optional[str] = None,
        alert_type: Optional[str] = None
    ) -> List[DriftAlert]:
        """Get filtered alerts."""
        alerts = self.alerts
        
        if severity:
            alerts = [a for a in alerts if a.severity == severity]
        if alert_type:
            alerts = [a for a in alerts if a.alert_type == alert_type]
        
        return alerts
    
    def clear_alerts(self):
        """Clear all alerts."""
        self.alerts.clear()
