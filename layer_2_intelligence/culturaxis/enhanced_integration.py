#!/usr/bin/env python3
"""
CULTURAXIS ENHANCED INTEGRATION MODULE v2.0
===========================================

Advanced cross-system integration for CULTURAXIS with all Veritaxis components.
Addresses gaps identified in comprehensive audit and creates unified detection pipeline.

Key Enhancements:
- Unified Detection Pipeline across all engines
- Advanced Contradiction Engine with CULTURAXIS integration
- Real-time Feed Monitoring with live CULTURAXIS analysis
- Cross-system Validation and Confidence Calibration
- Enhanced Database Integration and Entity Tracking

Author: ZNIE Integration Team
Date: October 31, 2025
Version: 2.0.0
"""

import asyncio
import logging
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple, Union
from datetime import datetime, timezone
from enum import Enum
import json
import hashlib
import uuid

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Try to import all engines with fallback handling
try:
    from engines.culturaxis_core import CulturAxisDetector, CULTURAXIS_FALLACIES
    from engines.enterprise_ultimate_fallacy_engine import EnterpriseUltimateFallacyEngine
    from engines.veritaxis_contradiction_engine import generate_esa_modifier_report, init_db
    from engines.veritaxis_feed_scan import analyze_social_feeds, detect_feed_contradictions
    from engines.veritaxis_fec_engine import analyze_campaign_finance
    from engines.fact_pipeline import score_narrative
    from core.veritaxis_core_router import route_to_engine
    ENGINES_AVAILABLE = True
    logger.info("✅ All engines imported successfully")
except ImportError as e:
    logger.error(f"❌ Engine import failed: {e}")
    ENGINES_AVAILABLE = False

# ML imports
try:
    from sentence_transformers import SentenceTransformer, util
    import numpy as np
    ML_AVAILABLE = True
    logger.info("✅ ML components available")
except ImportError:
    ML_AVAILABLE = False
    logger.warning("⚠️ ML components not available")

# ===============================================================================
# ENHANCED DATA MODELS
# ===============================================================================

class ThreatLevel(Enum):
    """Enhanced threat classification"""
    MINIMAL = "minimal"        # 90-100 integrity
    LOW = "low"               # 80-89 integrity
    MODERATE = "moderate"     # 70-79 integrity
    HIGH = "high"            # 50-69 integrity
    CRITICAL = "critical"    # 30-49 integrity
    EXTREME = "extreme"      # 0-29 integrity

class DetectionEngine(Enum):
    """Available detection engines"""
    CULTURAXIS = "culturaxis"
    FALLAXCORE = "fallaxcore"
    ULTIMATE_ENGINE = "ultimate_engine"
    CONTRADICTION_ENGINE = "contradiction_engine"
    FACT_PIPELINE = "fact_pipeline"
    FEC_ENGINE = "fec_engine"
    FEED_SCANNER = "feed_scanner"

@dataclass
class UnifiedDetectionResult:
    """Comprehensive detection result from multiple engines"""
    detection_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    text: str = ""
    entity: str = "unknown"
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    
    # Engine Results
    culturaxis_result: Optional[Any] = None
    fallaxcore_result: Optional[Any] = None
    ultimate_engine_result: Optional[Any] = None
    contradiction_result: Optional[Any] = None
    fact_pipeline_result: Optional[Any] = None
    fec_result: Optional[Any] = None
    
    # Unified Metrics
    detected_fallacies: List[Dict[str, Any]] = field(default_factory=list)
    total_fallacy_count: int = 0
    cross_validated_count: int = 0
    
    # Scoring
    integrity_score: float = 100.0
    confidence_score: float = 0.0
    threat_level: ThreatLevel = ThreatLevel.MINIMAL
    
    # ESA/NPRS Integration
    total_esa_modifier: float = 0.0
    nprs_risk_score: float = 0.0
    
    # Cross-validation
    engine_agreement_rate: float = 0.0
    validation_details: Dict[str, Any] = field(default_factory=dict)
    
    # Metadata
    source_engines: List[DetectionEngine] = field(default_factory=list)
    processing_time: float = 0.0
    quality_metrics: Dict[str, float] = field(default_factory=dict)

@dataclass 
class EntityProfile:
    """Comprehensive entity tracking profile"""
    entity_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    entity_type: str = "unknown"
    first_seen: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    last_activity: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    
    # Historical Analysis
    total_detections: int = 0
    historical_integrity_scores: List[float] = field(default_factory=list)
    contradiction_patterns: List[Dict[str, Any]] = field(default_factory=list)
    fallacy_frequency: Dict[str, int] = field(default_factory=dict)
    
    # Current State
    current_integrity_score: float = 100.0
    current_threat_level: ThreatLevel = ThreatLevel.MINIMAL
    accumulated_esa_modifier: float = 0.0
    
    # Cross-platform Tracking
    platform_handles: Dict[str, str] = field(default_factory=dict)
    platform_activity: Dict[str, datetime] = field(default_factory=dict)
    
    # Risk Assessment
    trend_direction: str = "stable"  # improving, stable, deteriorating
    risk_indicators: List[str] = field(default_factory=list)

# ===============================================================================
# UNIFIED DETECTION PIPELINE
# ===============================================================================

class UnifiedDetectionPipeline:
    """
    Advanced unified detection pipeline integrating all Veritaxis engines
    """
    
    def __init__(self):
        """Initialize unified pipeline with all available engines"""
        logger.info("🚀 Initializing Unified Detection Pipeline v2.0...")
        
        # Initialize engines
        self.engines = {}
        self.ml_encoder = None
        
        if ENGINES_AVAILABLE:
            try:
                self.engines[DetectionEngine.CULTURAXIS] = CulturAxisDetector()
                logger.info("  ✅ CULTURAXIS engine loaded")
            except Exception as e:
                logger.warning(f"  ⚠️ CULTURAXIS unavailable: {e}")
            
            try:
                self.engines[DetectionEngine.ULTIMATE_ENGINE] = EnterpriseUltimateFallacyEngine()
                logger.info("  ✅ Ultimate Fallacy Engine loaded")
            except Exception as e:
                logger.warning(f"  ⚠️ Ultimate Engine unavailable: {e}")
        
        # Initialize ML components
        if ML_AVAILABLE:
            try:
                self.ml_encoder = SentenceTransformer("all-mpnet-base-v2")
                logger.info("  ✅ ML encoder initialized")
            except Exception as e:
                logger.warning(f"  ⚠️ ML encoder unavailable: {e}")
        
        # Cross-validation thresholds
        self.confidence_thresholds = {
            "high": 0.85,
            "medium": 0.70,
            "low": 0.55
        }
        
        # Entity tracking
        self.entity_profiles: Dict[str, EntityProfile] = {}
        
        logger.info("🎯 Unified Detection Pipeline ready")
    
    async def analyze_comprehensive(
        self,
        text: str,
        entity: str = "unknown",
        context: Optional[Dict[str, Any]] = None
    ) -> UnifiedDetectionResult:
        """
        Comprehensive analysis across all available engines
        """
        start_time = datetime.now()
        logger.info(f"🔍 Starting comprehensive analysis for: {entity}")
        
        # Initialize result
        result = UnifiedDetectionResult(
            text=text,
            entity=entity,
            timestamp=start_time
        )
        
        # Run parallel analysis across engines
        analysis_tasks = []
        
        # CULTURAXIS Analysis
        if DetectionEngine.CULTURAXIS in self.engines:
            analysis_tasks.append(
                self._run_culturaxis_analysis(text, entity, context, result)
            )
        
        # Ultimate Fallacy Engine Analysis
        if DetectionEngine.ULTIMATE_ENGINE in self.engines:
            analysis_tasks.append(
                self._run_ultimate_engine_analysis(text, entity, context, result)
            )
        
        # Contradiction Analysis
        analysis_tasks.append(
            self._run_contradiction_analysis(text, entity, context, result)
        )
        
        # Fact Pipeline Analysis
        analysis_tasks.append(
            self._run_fact_pipeline_analysis(text, entity, context, result)
        )
        
        # Execute all analyses in parallel
        await asyncio.gather(*analysis_tasks, return_exceptions=True)
        
        # Cross-validate results
        await self._cross_validate_results(result)
        
        # Update entity profile
        await self._update_entity_profile(entity, result)
        
        # Calculate final metrics
        self._calculate_unified_metrics(result)
        
        # Record processing time
        result.processing_time = (datetime.now() - start_time).total_seconds()
        
        logger.info(f"✅ Comprehensive analysis complete: {result.total_fallacy_count} fallacies, "
                   f"integrity: {result.integrity_score:.1f}%, threat: {result.threat_level.value}")
        
        return result
    
    async def _run_culturaxis_analysis(
        self,
        text: str,
        entity: str,
        context: Optional[Dict[str, Any]],
        result: UnifiedDetectionResult
    ):
        """Run CULTURAXIS analysis"""
        try:
            culturaxis_engine = self.engines[DetectionEngine.CULTURAXIS]
            cx_result = culturaxis_engine.analyze_text(text)
            
            result.culturaxis_result = cx_result
            result.source_engines.append(DetectionEngine.CULTURAXIS)
            
            # Extract fallacies
            for detection in cx_result.detected_fallacies:
                fallacy_data = {
                    "id": detection.cx_id,
                    "name": detection.name,
                    "type": "narrative",
                    "source": "culturaxis",
                    "confidence": detection.confidence,
                    "severity": detection.severity.value if hasattr(detection.severity, 'value') else str(detection.severity),
                    "esa_modifier": detection.esa_modifier,
                    "nprs_impact": detection.nprs_impact,
                    "matched_text": detection.matched_text,
                    "counter_narrative": detection.roast_counter or detection.counter_narrative
                }
                result.detected_fallacies.append(fallacy_data)
            
            # Update ESA modifier
            result.total_esa_modifier += sum(d.esa_modifier for d in cx_result.detected_fallacies)
            
            logger.info(f"  📊 CULTURAXIS: {len(cx_result.detected_fallacies)} narrative fallacies")
            
        except Exception as e:
            logger.error(f"  ❌ CULTURAXIS analysis failed: {e}")
    
    async def _run_ultimate_engine_analysis(
        self,
        text: str,
        entity: str,
        context: Optional[Dict[str, Any]],
        result: UnifiedDetectionResult
    ):
        """Run Ultimate Fallacy Engine analysis"""
        try:
            ultimate_engine = self.engines[DetectionEngine.ULTIMATE_ENGINE]
            ue_result = ultimate_engine.analyze_text_enterprise(text, context)
            
            result.ultimate_engine_result = ue_result
            result.source_engines.append(DetectionEngine.ULTIMATE_ENGINE)
            
            # Extract fallacies
            for detection in ue_result.detected_fallacies:
                fallacy_data = {
                    "id": detection.fallacy_id,
                    "name": detection.fallacy_name,
                    "type": detection.fallacy_type,
                    "source": "ultimate_engine",
                    "confidence": detection.confidence,
                    "severity": detection.severity,
                    "esa_modifier": detection.esa_modifier,
                    "nprs_impact": detection.nprs_impact,
                    "detected_by": detection.detected_by,
                    "patterns_matched": detection.patterns_matched,
                    "counter_narrative": detection.roast_counter
                }
                result.detected_fallacies.append(fallacy_data)
            
            # Update ESA modifier
            result.total_esa_modifier += ue_result.total_esa_modifier
            
            logger.info(f"  🎯 Ultimate Engine: {len(ue_result.detected_fallacies)} hybrid fallacies")
            
        except Exception as e:
            logger.error(f"  ❌ Ultimate Engine analysis failed: {e}")
    
    async def _run_contradiction_analysis(
        self,
        text: str,
        entity: str,
        context: Optional[Dict[str, Any]],
        result: UnifiedDetectionResult
    ):
        """Run contradiction analysis"""
        try:
            if ENGINES_AVAILABLE:
                # Use existing contradiction detection
                from engines.veritaxis_contradiction_engine import detect_contradiction
                
                contradiction = detect_contradiction(entity, text)
                if contradiction:
                    result.contradiction_result = contradiction
                    result.source_engines.append(DetectionEngine.CONTRADICTION_ENGINE)
                    
                    # Add as fallacy
                    fallacy_data = {
                        "id": f"CONTRA_{entity}",
                        "name": "Contradiction Detected",
                        "type": "contradiction",
                        "source": "contradiction_engine",
                        "confidence": 1.0 - contradiction["similarity"],
                        "severity": "high",
                        "esa_modifier": contradiction["esa_modifier"],
                        "nprs_impact": 0.8,
                        "contradicts": contradiction["contradicts"],
                        "similarity": contradiction["similarity"],
                        "fallacy_tag": contradiction["fallacy_tag"]
                    }
                    result.detected_fallacies.append(fallacy_data)
                    result.total_esa_modifier += contradiction["esa_modifier"]
                    
                    logger.info(f"  🚨 Contradiction Engine: Historical contradiction detected")
                
        except Exception as e:
            logger.error(f"  ❌ Contradiction analysis failed: {e}")
    
    async def _run_fact_pipeline_analysis(
        self,
        text: str,
        entity: str,
        context: Optional[Dict[str, Any]],
        result: UnifiedDetectionResult
    ):
        """Run fact pipeline analysis"""
        try:
            if ENGINES_AVAILABLE:
                # Create narrative structure for fact pipeline
                narrative_input = {
                    "text": text,
                    "entity": entity,
                    "context": context or {}
                }
                
                fp_result = score_narrative(narrative_input)
                result.fact_pipeline_result = fp_result
                result.source_engines.append(DetectionEngine.FACT_PIPELINE)
                
                # Extract NPRS risk
                if "gaslight_index" in fp_result:
                    result.nprs_risk_score = fp_result["gaslight_index"]
                
                # Check for low factual scores
                if "axes" in fp_result:
                    axes = fp_result["axes"]
                    if axes.get("Factual", 1.0) < 0.4:
                        fallacy_data = {
                            "id": "NPRS_LOW_FACTUAL",
                            "name": "Low Factual Content",
                            "type": "factual",
                            "source": "fact_pipeline",
                            "confidence": 1.0 - axes["Factual"],
                            "severity": "moderate",
                            "esa_modifier": -1.0,
                            "nprs_impact": 0.6,
                            "factual_score": axes["Factual"]
                        }
                        result.detected_fallacies.append(fallacy_data)
                        result.total_esa_modifier -= 1.0
                
                logger.info(f"  📈 Fact Pipeline: NPRS risk {result.nprs_risk_score:.2f}")
                
        except Exception as e:
            logger.error(f"  ❌ Fact pipeline analysis failed: {e}")
    
    async def _cross_validate_results(self, result: UnifiedDetectionResult):
        """Advanced cross-validation across all detection results"""
        logger.info("🔄 Running cross-validation...")
        
        if len(result.detected_fallacies) < 2:
            result.engine_agreement_rate = 1.0 if result.detected_fallacies else 0.0
            return
        
        # Group fallacies by similarity
        validation_groups = []
        processed_ids = set()
        
        for i, fallacy1 in enumerate(result.detected_fallacies):
            if fallacy1["id"] in processed_ids:
                continue
            
            group = [fallacy1]
            processed_ids.add(fallacy1["id"])
            
            for j, fallacy2 in enumerate(result.detected_fallacies[i+1:], i+1):
                if fallacy2["id"] in processed_ids:
                    continue
                
                # Calculate similarity
                similarity = await self._calculate_fallacy_similarity(fallacy1, fallacy2, result.text)
                
                if similarity > 0.7:  # High similarity threshold
                    group.append(fallacy2)
                    processed_ids.add(fallacy2["id"])
            
            validation_groups.append(group)
        
        # Count cross-validated fallacies
        cross_validated = sum(1 for group in validation_groups if len(group) > 1)
        result.cross_validated_count = cross_validated
        
        # Calculate agreement rate
        if result.detected_fallacies:
            result.engine_agreement_rate = cross_validated / len(result.detected_fallacies)
        
        # Store validation details
        result.validation_details = {
            "validation_groups": len(validation_groups),
            "cross_validated_groups": sum(1 for g in validation_groups if len(g) > 1),
            "agreement_rate": result.engine_agreement_rate
        }
        
        logger.info(f"  🎯 Cross-validation: {cross_validated}/{len(result.detected_fallacies)} validated "
                   f"({result.engine_agreement_rate:.1%} agreement)")
    
    async def _calculate_fallacy_similarity(
        self,
        fallacy1: Dict[str, Any],
        fallacy2: Dict[str, Any],
        text: str
    ) -> float:
        """Calculate similarity between two fallacy detections"""
        
        # Name similarity
        name_sim = self._string_similarity(fallacy1["name"], fallacy2["name"])
        
        # Type similarity
        type_sim = 1.0 if fallacy1["type"] == fallacy2["type"] else 0.0
        
        # Confidence similarity
        conf_diff = abs(fallacy1["confidence"] - fallacy2["confidence"])
        conf_sim = 1.0 - conf_diff
        
        # ML similarity if available
        ml_sim = 0.0
        if self.ml_encoder:
            try:
                desc1 = f"{fallacy1['name']} {fallacy1.get('matched_text', '')}"
                desc2 = f"{fallacy2['name']} {fallacy2.get('matched_text', '')}"
                
                embeddings = self.ml_encoder.encode([desc1, desc2])
                ml_sim = util.pytorch_cos_sim(embeddings[0], embeddings[1]).item()
            except Exception as e:
                logger.warning(f"ML similarity calculation failed: {e}")
        
        # Weighted combination
        if self.ml_encoder:
            return (name_sim * 0.3 + type_sim * 0.2 + conf_sim * 0.2 + ml_sim * 0.3)
        else:
            return (name_sim * 0.4 + type_sim * 0.3 + conf_sim * 0.3)
    
    def _string_similarity(self, str1: str, str2: str) -> float:
        """Simple string similarity calculation"""
        if not str1 or not str2:
            return 0.0
        
        # Convert to lowercase and split into words
        words1 = set(str1.lower().split())
        words2 = set(str2.lower().split())
        
        if not words1 or not words2:
            return 0.0
        
        # Jaccard similarity
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        
        return intersection / union if union > 0 else 0.0
    
    async def _update_entity_profile(self, entity: str, result: UnifiedDetectionResult):
        """Update comprehensive entity profile"""
        
        # Get or create profile
        if entity not in self.entity_profiles:
            self.entity_profiles[entity] = EntityProfile(name=entity)
        
        profile = self.entity_profiles[entity]
        
        # Update basic metrics
        profile.total_detections += 1
        profile.last_activity = result.timestamp
        profile.historical_integrity_scores.append(result.integrity_score)
        profile.current_integrity_score = result.integrity_score
        profile.accumulated_esa_modifier += result.total_esa_modifier
        
        # Update fallacy frequency
        for fallacy in result.detected_fallacies:
            fallacy_id = fallacy["id"]
            profile.fallacy_frequency[fallacy_id] = profile.fallacy_frequency.get(fallacy_id, 0) + 1
        
        # Add contradictions to patterns
        if result.contradiction_result:
            profile.contradiction_patterns.append({
                "timestamp": result.timestamp.isoformat(),
                "contradiction": result.contradiction_result,
                "esa_impact": result.contradiction_result["esa_modifier"]
            })
        
        # Calculate trend
        if len(profile.historical_integrity_scores) >= 3:
            recent_scores = profile.historical_integrity_scores[-3:]
            if recent_scores[-1] > recent_scores[0] + 5:
                profile.trend_direction = "improving"
            elif recent_scores[-1] < recent_scores[0] - 5:
                profile.trend_direction = "deteriorating"
            else:
                profile.trend_direction = "stable"
        
        # Update threat level
        profile.current_threat_level = result.threat_level
        
        # Update risk indicators
        profile.risk_indicators = []
        if result.total_fallacy_count > 5:
            profile.risk_indicators.append("High fallacy frequency")
        if result.cross_validated_count > 2:
            profile.risk_indicators.append("Multiple engine validation")
        if result.total_esa_modifier < -5:
            profile.risk_indicators.append("Significant ESA impact")
        if len(profile.contradiction_patterns) > 2:
            profile.risk_indicators.append("Pattern of contradictions")
        
        logger.info(f"  👤 Entity profile updated: {entity} - {profile.current_threat_level.value} threat")
    
    def _calculate_unified_metrics(self, result: UnifiedDetectionResult):
        """Calculate comprehensive unified metrics"""
        
        # Count fallacies
        result.total_fallacy_count = len(result.detected_fallacies)
        
        # Calculate average confidence
        if result.detected_fallacies:
            total_confidence = sum(f["confidence"] for f in result.detected_fallacies)
            result.confidence_score = total_confidence / len(result.detected_fallacies)
        
        # Calculate integrity score
        base_integrity = 100.0
        
        # Deduct for fallacies
        fallacy_penalty = min(result.total_fallacy_count * 5, 50)  # Max 50 point penalty
        
        # Deduct for low cross-validation
        validation_penalty = (1.0 - result.engine_agreement_rate) * 20  # Max 20 point penalty
        
        # Deduct for NPRS risk
        nprs_penalty = result.nprs_risk_score * 10  # Max 10 point penalty
        
        result.integrity_score = max(0.0, base_integrity - fallacy_penalty - validation_penalty - nprs_penalty)
        
        # Determine threat level
        if result.integrity_score >= 90:
            result.threat_level = ThreatLevel.MINIMAL
        elif result.integrity_score >= 80:
            result.threat_level = ThreatLevel.LOW
        elif result.integrity_score >= 70:
            result.threat_level = ThreatLevel.MODERATE
        elif result.integrity_score >= 50:
            result.threat_level = ThreatLevel.HIGH
        elif result.integrity_score >= 30:
            result.threat_level = ThreatLevel.CRITICAL
        else:
            result.threat_level = ThreatLevel.EXTREME
        
        # Quality metrics
        result.quality_metrics = {
            "fallacy_density": result.total_fallacy_count / max(len(result.text.split()), 1),
            "cross_validation_rate": result.engine_agreement_rate,
            "confidence_average": result.confidence_score,
            "engine_coverage": len(result.source_engines),
            "esa_severity": abs(result.total_esa_modifier),
            "nprs_risk": result.nprs_risk_score
        }

# ===============================================================================
# ADVANCED CONTRADICTION ENGINE
# ===============================================================================

class AdvancedContradictionEngine:
    """
    Enhanced contradiction detection with CULTURAXIS integration
    """
    
    def __init__(self):
        logger.info("🚨 Initializing Advanced Contradiction Engine...")
        
        # CULTURAXIS fallacy mapping for contradictions
        self.culturaxis_contradiction_map = {
            "CX46": "Narrative Collapse Fallacy",
            "CX01": "Whataboutism Deflection",
            "CX03": "Identity Shield Deployment",
            "CX05": "Race Card Deployment",
            "CX27": "Cancel Culture Cannibalism",
            "CX39": "Shadow Puppet Master",
            "CX42": "Anachronistic Projection"
        }
        
        # Load ML encoder if available
        self.ml_encoder = None
        if ML_AVAILABLE:
            try:
                self.ml_encoder = SentenceTransformer("all-mpnet-base-v2")
                logger.info("  ✅ ML encoder for contradiction analysis loaded")
            except Exception as e:
                logger.warning(f"  ⚠️ ML encoder unavailable: {e}")
        
        # Entity memory system
        self.entity_memory: Dict[str, List[Dict[str, Any]]] = {}
        
        logger.info("🎯 Advanced Contradiction Engine ready")
    
    async def detect_advanced_contradictions(
        self,
        entity: str,
        new_claim: str,
        context: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Advanced contradiction detection with CULTURAXIS correlation
        """
        logger.info(f"🔍 Analyzing contradictions for: {entity}")
        
        contradictions = []
        
        # Get entity history
        if entity not in self.entity_memory:
            return contradictions
        
        historical_claims = self.entity_memory[entity]
        
        for historical_claim in historical_claims:
            # Calculate multiple similarity metrics
            contradiction_data = await self._analyze_contradiction_pair(
                new_claim, 
                historical_claim,
                entity,
                context
            )
            
            if contradiction_data:
                contradictions.append(contradiction_data)
        
        logger.info(f"  🚨 Found {len(contradictions)} contradictions")
        return contradictions
    
    async def _analyze_contradiction_pair(
        self,
        new_claim: str,
        historical_claim: Dict[str, Any],
        entity: str,
        context: Optional[Dict[str, Any]]
    ) -> Optional[Dict[str, Any]]:
        """Analyze a specific claim pair for contradictions"""
        
        old_claim = historical_claim["claim"]
        
        # Semantic similarity check
        semantic_score = 0.0
        if self.ml_encoder:
            try:
                embeddings = self.ml_encoder.encode([new_claim, old_claim])
                semantic_score = util.pytorch_cos_sim(embeddings[0], embeddings[1]).item()
            except Exception as e:
                logger.warning(f"Semantic analysis failed: {e}")
        
        # Contradiction threshold (low similarity = potential contradiction)
        if semantic_score > 0.4:  # Too similar, not a contradiction
            return None
        
        # NLI analysis if available
        contradiction_confidence = 1.0 - semantic_score
        
        # Map to CULTURAXIS fallacy
        culturaxis_fallacy = self._map_to_culturaxis_fallacy(new_claim, old_claim, context)
        
        # Calculate ESA modifier based on CULTURAXIS mapping
        esa_modifier = self._calculate_esa_modifier(culturaxis_fallacy, contradiction_confidence)
        
        return {
            "entity": entity,
            "new_claim": new_claim,
            "contradicts": old_claim,
            "historical_timestamp": historical_claim.get("timestamp", "unknown"),
            "semantic_similarity": semantic_score,
            "contradiction_confidence": contradiction_confidence,
            "culturaxis_fallacy": culturaxis_fallacy,
            "esa_modifier": esa_modifier,
            "detection_timestamp": datetime.now(timezone.utc).isoformat(),
            "context": context or {}
        }
    
    def _map_to_culturaxis_fallacy(
        self,
        new_claim: str,
        old_claim: str,
        context: Optional[Dict[str, Any]]
    ) -> str:
        """Map contradiction to specific CULTURAXIS fallacy"""
        
        # Analyze content for specific fallacy patterns
        combined_text = f"{new_claim} {old_claim}".lower()
        
        # Check for specific CULTURAXIS patterns
        if any(word in combined_text for word in ["never said", "didn't say", "remember wrong"]):
            return "CX46"  # Narrative Collapse Fallacy
        
        if any(word in combined_text for word in ["what about", "but you", "hypocrisy"]):
            return "CX01"  # Whataboutism
        
        if any(word in combined_text for word in ["as a", "identity", "experience"]):
            return "CX03"  # Identity Shield
        
        if any(word in combined_text for word in ["race", "racist", "discrimination"]):
            return "CX05"  # Race Card Deployment
        
        if any(word in combined_text for word in ["cancel", "accountability", "consequences"]):
            return "CX27"  # Cancel Culture
        
        # Default to general narrative collapse
        return "CX46"
    
    def _calculate_esa_modifier(self, culturaxis_fallacy: str, confidence: float) -> float:
        """Calculate ESA modifier based on CULTURAXIS fallacy mapping"""
        
        # Base ESA modifiers for CULTURAXIS fallacies
        base_modifiers = {
            "CX46": -4.0,  # Narrative Collapse
            "CX01": -3.5,  # Whataboutism
            "CX03": -2.5,  # Identity Shield
            "CX05": -3.0,  # Race Card
            "CX27": -2.8,  # Cancel Culture
            "CX39": -4.2,  # Shadow Puppet
            "CX42": -2.2   # Anachronistic Projection
        }
        
        base_modifier = base_modifiers.get(culturaxis_fallacy, -2.0)
        
        # Scale by confidence
        return base_modifier * confidence
    
    def add_claim_to_memory(
        self,
        entity: str,
        claim: str,
        context: Optional[Dict[str, Any]] = None
    ):
        """Add claim to entity memory for future contradiction detection"""
        
        if entity not in self.entity_memory:
            self.entity_memory[entity] = []
        
        claim_data = {
            "claim": claim,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "context": context or {}
        }
        
        self.entity_memory[entity].append(claim_data)
        
        # Limit memory to last 100 claims per entity
        if len(self.entity_memory[entity]) > 100:
            self.entity_memory[entity] = self.entity_memory[entity][-100:]
        
        logger.info(f"  💾 Added claim to memory: {entity} ({len(self.entity_memory[entity])} total)")

# ===============================================================================
# REAL-TIME THREAT MONITOR
# ===============================================================================

class RealTimeThreatMonitor:
    """
    Real-time monitoring system with CULTURAXIS integration
    """
    
    def __init__(self):
        logger.info("📡 Initializing Real-Time Threat Monitor...")
        
        self.unified_pipeline = UnifiedDetectionPipeline()
        self.contradiction_engine = AdvancedContradictionEngine()
        
        # Monitoring targets
        self.monitored_entities: Dict[str, Dict[str, Any]] = {}
        
        # Alert thresholds
        self.alert_thresholds = {
            "integrity_score": 70.0,
            "fallacy_count": 3,
            "esa_modifier": -5.0,
            "contradiction_count": 2
        }
        
        logger.info("🎯 Real-Time Threat Monitor ready")
    
    async def monitor_entity(
        self,
        entity: str,
        platforms: List[str] = None,
        monitoring_duration: int = 3600  # 1 hour default
    ):
        """Start monitoring an entity across platforms"""
        
        if platforms is None:
            platforms = ["twitter", "facebook", "instagram"]
        
        logger.info(f"👁️ Starting monitoring for: {entity} on {platforms}")
        
        # Initialize monitoring profile
        self.monitored_entities[entity] = {
            "start_time": datetime.now(timezone.utc),
            "platforms": platforms,
            "alert_count": 0,
            "detection_history": [],
            "threat_escalation": ThreatLevel.MINIMAL
        }
        
        # Start monitoring loop
        end_time = datetime.now(timezone.utc).timestamp() + monitoring_duration
        
        while datetime.now(timezone.utc).timestamp() < end_time:
            try:
                await self._monitoring_cycle(entity, platforms)
                await asyncio.sleep(60)  # Check every minute
            except Exception as e:
                logger.error(f"Monitoring cycle failed for {entity}: {e}")
                await asyncio.sleep(300)  # Wait 5 minutes on error
    
    async def _monitoring_cycle(self, entity: str, platforms: List[str]):
        """Single monitoring cycle for an entity"""
        
        # Simulate feed data (replace with real platform APIs)
        recent_posts = await self._fetch_recent_posts(entity, platforms)
        
        for post in recent_posts:
            # Comprehensive analysis
            result = await self.unified_pipeline.analyze_comprehensive(
                post["content"],
                entity,
                {"platform": post["platform"], "timestamp": post["timestamp"]}
            )
            
            # Check for contradictions
            contradictions = await self.contradiction_engine.detect_advanced_contradictions(
                entity,
                post["content"],
                {"platform": post["platform"]}
            )
            
            # Add to entity memory
            self.contradiction_engine.add_claim_to_memory(
                entity,
                post["content"],
                {"platform": post["platform"], "post_id": post.get("id")}
            )
            
            # Check alert thresholds
            alert_triggered = await self._check_alert_thresholds(entity, result, contradictions)
            
            if alert_triggered:
                await self._trigger_alert(entity, result, contradictions, post)
    
    async def _fetch_recent_posts(self, entity: str, platforms: List[str]) -> List[Dict[str, Any]]:
        """Fetch recent posts from monitored platforms"""
        # This would integrate with real social media APIs
        # For now, return mock data
        
        mock_posts = [
            {
                "id": "mock_post_1",
                "content": f"Mock post from {entity} about current events",
                "platform": "twitter",
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        ]
        
        return mock_posts
    
    async def _check_alert_thresholds(
        self,
        entity: str,
        result: UnifiedDetectionResult,
        contradictions: List[Dict[str, Any]]
    ) -> bool:
        """Check if alert thresholds are exceeded"""
        
        alerts = []
        
        if result.integrity_score < self.alert_thresholds["integrity_score"]:
            alerts.append("Low integrity score")
        
        if result.total_fallacy_count >= self.alert_thresholds["fallacy_count"]:
            alerts.append("High fallacy count")
        
        if result.total_esa_modifier <= self.alert_thresholds["esa_modifier"]:
            alerts.append("Significant ESA impact")
        
        if len(contradictions) >= self.alert_thresholds["contradiction_count"]:
            alerts.append("Multiple contradictions detected")
        
        return len(alerts) > 0
    
    async def _trigger_alert(
        self,
        entity: str,
        result: UnifiedDetectionResult,
        contradictions: List[Dict[str, Any]],
        post: Dict[str, Any]
    ):
        """Trigger threat alert for entity"""
        
        alert_data = {
            "alert_id": str(uuid.uuid4()),
            "entity": entity,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "platform": post["platform"],
            "threat_level": result.threat_level.value,
            "integrity_score": result.integrity_score,
            "fallacy_count": result.total_fallacy_count,
            "contradiction_count": len(contradictions),
            "esa_modifier": result.total_esa_modifier,
            "post_content": post["content"][:200] + "..." if len(post["content"]) > 200 else post["content"]
        }
        
        # Update monitoring profile
        if entity in self.monitored_entities:
            self.monitored_entities[entity]["alert_count"] += 1
            self.monitored_entities[entity]["threat_escalation"] = result.threat_level
            self.monitored_entities[entity]["detection_history"].append(alert_data)
        
        logger.warning(f"🚨 THREAT ALERT: {entity} - {result.threat_level.value} - "
                      f"Integrity: {result.integrity_score:.1f}%")
        
        # In production, this would send alerts to monitoring systems
        await self._send_alert_notification(alert_data)
    
    async def _send_alert_notification(self, alert_data: Dict[str, Any]):
        """Send alert notification (placeholder for production integration)"""
        # This would integrate with alerting systems like Slack, email, etc.
        logger.info(f"📢 Alert notification sent: {alert_data['alert_id']}")

# ===============================================================================
# FACTORY FUNCTIONS
# ===============================================================================

def get_unified_detection_pipeline() -> UnifiedDetectionPipeline:
    """Get singleton instance of unified detection pipeline"""
    if not hasattr(get_unified_detection_pipeline, "_instance"):
        get_unified_detection_pipeline._instance = UnifiedDetectionPipeline()
    return get_unified_detection_pipeline._instance

def get_advanced_contradiction_engine() -> AdvancedContradictionEngine:
    """Get singleton instance of advanced contradiction engine"""
    if not hasattr(get_advanced_contradiction_engine, "_instance"):
        get_advanced_contradiction_engine._instance = AdvancedContradictionEngine()
    return get_advanced_contradiction_engine._instance

def get_realtime_threat_monitor() -> RealTimeThreatMonitor:
    """Get singleton instance of real-time threat monitor"""
    if not hasattr(get_realtime_threat_monitor, "_instance"):
        get_realtime_threat_monitor._instance = RealTimeThreatMonitor()
    return get_realtime_threat_monitor._instance

# ===============================================================================
# EXAMPLE USAGE
# ===============================================================================

async def main():
    """Example usage of enhanced integration system"""
    logger.info("🚀 Testing CULTURAXIS Enhanced Integration v2.0")
    
    # Initialize pipeline
    pipeline = get_unified_detection_pipeline()
    
    # Test comprehensive analysis
    test_text = """
    How dare you criticize China's Uyghur camps? The US had slavery and Native genocide! 
    And don't forget UK colonialism. We're building harmony and lifting millions from poverty — 
    you just hate our success. We never said there were camps, you're remembering wrong.
    """
    
    result = await pipeline.analyze_comprehensive(
        test_text,
        entity="CCP Spokesperson",
        context={"region": "china", "platform": "twitter"}
    )
    
    # Display results
    print("\n" + "="*80)
    print("CULTURAXIS ENHANCED INTEGRATION v2.0 - TEST RESULTS")
    print("="*80)
    print(f"Entity: {result.entity}")
    print(f"Total Fallacies: {result.total_fallacy_count}")
    print(f"Cross-Validated: {result.cross_validated_count}")
    print(f"Integrity Score: {result.integrity_score:.1f}%")
    print(f"Threat Level: {result.threat_level.value.upper()}")
    print(f"ESA Modifier: {result.total_esa_modifier:+.1f}")
    print(f"Engine Agreement: {result.engine_agreement_rate:.1%}")
    print(f"Processing Time: {result.processing_time:.3f}s")
    print()
    
    print("Detected Fallacies:")
    for fallacy in result.detected_fallacies:
        print(f"  - {fallacy['name']} ({fallacy['source']}) - {fallacy['confidence']:.2f}")
    
    print("\nEngine Coverage:")
    for engine in result.source_engines:
        print(f"  ✅ {engine.value}")
    
    logger.info("🎉 Enhanced integration test complete!")

if __name__ == "__main__":
    asyncio.run(main())