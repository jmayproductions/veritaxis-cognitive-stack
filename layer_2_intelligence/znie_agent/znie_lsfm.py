import time
from typing import List, Dict, Any, Deque, Optional
from dataclasses import dataclass, field
from collections import deque, Counter
import statistics
import math

@dataclass
class LSFMInput:
    platform: str
    content: str
    timestamp: float
    hashed_user_id: str  # Ephemeral/Hashed only. No PII.

@dataclass
class LiveRiskIndex:
    delegitimization: str  # Low | Moderate | High
    industrial_war_normalization: str  # Stable | Rising | Critical
    antisemitism_overlap: str  # Absent | Emerging | Active
    symmetry_collapse: str  # None | Partial | Severe
    timestamp: float

@dataclass
class LSFMOutput:
    risk_index: LiveRiskIndex
    active_triggers: List[str]
    phrase_mutations: List[Dict[str, str]]
    heat_strip_values: Dict[str, float]  # 0.0 to 1.0 for UI visualization
    window_stats: Dict[str, Any]

class LiveSocialFeedMonitor:
    """
    LSFM: Live Social Feed Monitoring
    
    Purpose:
    Detect real-time narrative escalation, coordination, and industrial-war normalization.
    
    BOUNDARIES:
    - No private message tracking
    - No individual profiling
    - No guilt assignment
    - No sentiment policing
    """
    
    def __init__(self, window_size_seconds: int = 3600):
        self.window_size = window_size_seconds
        self.post_buffer: Deque[LSFMInput] = deque()
        
        # Baselines for anomaly detection (simplified)
        self.baseline_rates = {
            "escalation": 0.05, # 5% of posts
            "iwc": 0.02,        # 2% of posts
            "antisemitism": 0.01,
            "phrase_reuse": 0.10
        }
        
        # Signal Dictionaries
        self.escalation_signals = [
            "no right to exist", "fake state", "cancer", "eradicate", "flatten", 
            "animals", "subhuman", "inevitable fall", "colonial entity", "all guilty"
        ]
        
        self.iwc_signals = [
            "surgical strike", "precise ai", "clean war", "human shields", 
            "collateral minimization", "ethical targeting", "algorithm decided",
            "ai precision", "tech inevitability"
        ]
        
        self.antisemitism_signals = [
            "globalist", "control the media", "synagogue of satan", "blood libel", 
            "protocols", "rothschild", "zog"
        ]
        
        # Phrase Mutation Tracking (Conceptual)
        self.known_phrases = {
            "right to exist": "conditional existence",
            "precision strikes": "ethical ai warfare",
            "genocide": "obvious genocide"
        }

    def ingest_batch(self, inputs: List[LSFMInput]) -> LSFMOutput:
        """
        Ingest a batch of public posts and return the current risk assessment.
        """
        current_time = time.time()
        
        # 1. Add new inputs and prune old ones (Sliding Window)
        for item in inputs:
            self.post_buffer.append(item)
            
        # Prune posts older than window_size
        while self.post_buffer and (current_time - self.post_buffer[0].timestamp > self.window_size):
            self.post_buffer.popleft()
            
        # 2. Analyze current window
        return self._analyze_window(current_time)

    def _analyze_window(self, current_time: float) -> LSFMOutput:
        if not self.post_buffer:
            return self._empty_output(current_time)
            
        total_posts = len(self.post_buffer)
        
        # Counters
        escalation_count = 0
        iwc_count = 0
        antisemitism_count = 0
        phrase_hashes = []
        
        # Simple keyword scanning (In production, this would be vector similarity)
        for post in self.post_buffer:
            content_lower = post.content.lower()
            
            if any(s in content_lower for s in self.escalation_signals):
                escalation_count += 1
            
            if any(s in content_lower for s in self.iwc_signals):
                iwc_count += 1
                
            if any(s in content_lower for s in self.antisemitism_signals):
                antisemitism_count += 1
                
            # For coordination check (simplified phrase hash)
            # Taking first 5 words as a "phrase" signature
            words = content_lower.split()
            if len(words) >= 5:
                phrase_hashes.append(" ".join(words[:5]))

        # Calculate Rates
        escalation_rate = escalation_count / total_posts
        iwc_rate = iwc_count / total_posts
        antisemitism_rate = antisemitism_count / total_posts
        
        # Coordination (Phrase Reuse)
        phrase_counts = Counter(phrase_hashes)
        repeated_phrases = sum(1 for count in phrase_counts.values() if count > 1)
        coordination_rate = repeated_phrases / len(phrase_hashes) if phrase_hashes else 0
        
        # 3. Determine Risk Bands
        risk_index = self._calculate_risk_index(
            escalation_rate, iwc_rate, antisemitism_rate, coordination_rate, current_time
        )
        
        # 4. Check Triggers
        triggers = self._check_triggers(
            escalation_rate, iwc_rate, antisemitism_rate, coordination_rate
        )
        
        # 5. Heat Strip Values (Normalized 0-1 for UI)
        heat_strip = {
            "delegitimization": min(1.0, escalation_rate / (self.baseline_rates["escalation"] * 3)),
            "iwc_normalization": min(1.0, iwc_rate / (self.baseline_rates["iwc"] * 3)),
            "genocide_term_drift": min(1.0, coordination_rate / (self.baseline_rates["phrase_reuse"] * 2)) # Proxy
        }
        
        return LSFMOutput(
            risk_index=risk_index,
            active_triggers=triggers,
            phrase_mutations=self._detect_mutations(),
            heat_strip_values=heat_strip,
            window_stats={
                "total_posts": total_posts,
                "escalation_rate": escalation_rate,
                "iwc_rate": iwc_rate,
                "coordination_rate": coordination_rate
            }
        )

    def _calculate_risk_index(self, esc, iwc, anti, coord, timestamp) -> LiveRiskIndex:
        # Delegitimization
        if esc > self.baseline_rates["escalation"] * 3: del_status = "High"
        elif esc > self.baseline_rates["escalation"] * 1.5: del_status = "Moderate"
        else: del_status = "Low"
        
        # IWC Normalization
        if iwc > self.baseline_rates["iwc"] * 3: iwc_status = "Critical"
        elif iwc > self.baseline_rates["iwc"] * 1.5: iwc_status = "Rising"
        else: iwc_status = "Stable"
        
        # Antisemitism
        if anti > self.baseline_rates["antisemitism"] * 2: anti_status = "Active"
        elif anti > self.baseline_rates["antisemitism"]: anti_status = "Emerging"
        else: anti_status = "Absent"
        
        # Symmetry Collapse (Proxy: High coordination + High Escalation)
        if coord > 0.3 and esc > 0.1: sym_status = "Severe"
        elif coord > 0.15 or esc > 0.08: sym_status = "Partial"
        else: sym_status = "None"
        
        return LiveRiskIndex(
            delegitimization=del_status,
            industrial_war_normalization=iwc_status,
            antisemitism_overlap=anti_status,
            symmetry_collapse=sym_status,
            timestamp=timestamp
        )

    def _check_triggers(self, esc, iwc, anti, coord) -> List[str]:
        triggers = []
        
        # Delegitimization Spike (2 sigma approx)
        if esc > self.baseline_rates["escalation"] * 2.5:
            triggers.append("delegitimization_spike")
            
        # AI War Normalization
        if iwc > self.baseline_rates["iwc"] * 2.0:
            triggers.append("ai_war_normalization")
            
        # Coordination / Term Inflation
        if coord > self.baseline_rates["phrase_reuse"] * 2.0:
            triggers.append("genocide_term_inflation")
            
        return triggers

    def _detect_mutations(self) -> List[Dict[str, str]]:
        # In a real system, this would track semantic drift over time.
        # Here we return a static example or simple detection based on buffer.
        mutations = []
        # Placeholder logic
        return mutations

    def _empty_output(self, timestamp) -> LSFMOutput:
        return LSFMOutput(
            risk_index=LiveRiskIndex("Low", "Stable", "Absent", "None", timestamp),
            active_triggers=[],
            phrase_mutations=[],
            heat_strip_values={"delegitimization": 0.0, "iwc_normalization": 0.0, "genocide_term_drift": 0.0},
            window_stats={"total_posts": 0}
        )
