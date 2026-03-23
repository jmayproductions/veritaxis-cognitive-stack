"""
============================================================
File: core/ethic_router.py
Version: v4.0 - BIG SEVEN INTEGRATION
System: VERITAXIS COMPREHENSIVE FORENSIC ANALYSIS HUB
Purpose: Harmonize ESA-100+, NPRS, Politigon, FallaxCore, DarkPsych, BiasCore, and ASPI
         into unified Truth Vector analysis
============================================================

The "Big Seven" Analytical Engines:

1. ESA-100+ (Ethics System Audit)
   - Evaluates moral integrity, fairness, bias
   - Cultural amplification & temporal context
   - Output: ethical_score (0-100) + bias_profile + cultural_context
   - Weight: 25%

2. NPRS (Narrative Plausibility Rating System)
   - Quantifies story coherence, source reliability
   - Bias framing, omission detection, fact network alignment
   - Output: plausibility_score (0-100) + credibility_band + flagged_axes
   - Weight: 20%

3. FallaxCore (Logical Fallacy Detection Engine)
   - Detects logical fallacies, contradictions, gaslighting patterns
   - Emotional manipulation, cognitive bias exploitation
   - Output: fallacy_count + severity_score + manipulation_flags
   - Weight: 15%

4. DarkPsych (Dark Psychology Detection Engine)
   - Detects manipulation techniques, Dark Triad indicators
   - Emotional exploitation, cognitive bias weaponization
   - Output: manipulation_score + techniques + dark_triad_profile
   - Weight: 12%

5. BiasCore (Unified Bias Detection Engine) [NEW]
   - Consolidates NPRS framing bias, ESA institutional bias, ESA platform bias
   - Detects partisan framing, loaded language, algorithmic exploitation
   - Output: bias_score (0-100) + bias_types + partisan_lean + violation_count
   - Weight: 13%

6. ASPI (Automated Source Prioritization Intelligence) [NEW]
   - Source credibility scoring, cross-verification, independence analysis
   - Bot detection, conflict of interest, echo chamber identification
   - Output: aspi_score (0-100) + source_count + violations + risk_level
   - Weight: 8%

7. Politigon (Ideological Topology Engine)
   - Maps ideological & narrative vectors
   - Who benefits, faction alignment, geopolitical clustering
   - Output: alignment_vector + cluster_label + power_axis
   - Weight: 7%

Together: Ethics × Narrative × Logic × Manipulation × Bias × Sources × Ideology = Truth Vector
"""

import sys
import asyncio
import logging
import time
from pathlib import Path
from typing import Dict, Any, Optional, Tuple
from functools import lru_cache
from dataclasses import dataclass, asdict
from datetime import datetime

# Add project root to Python path
ROOT_DIR = Path(__file__).parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

logger = logging.getLogger("ethic_router")


# ============================================================================
# DATA MODELS
# ============================================================================

@dataclass
class ESAResult:
    """ESA-100+ Ethics System Audit Result"""
    ethical_score: float  # 0-100
    bias_profile: Dict[str, Any]
    cultural_context: str
    axes: Dict[str, float]
    integrity_score: float
    transparency_score: float
    accountability_score: float
    fairness_score: float
    sustainability_score: float
    timestamp: str
    target: str


@dataclass
class NPRSResult:
    """NPRS Narrative Plausibility Rating Result"""
    plausibility_score: float  # 0-100
    credibility_band: str  # A, B, C, D, F
    entropy_index: float  # 0.0-1.0
    flags: list
    axes: list
    narrative: str
    timestamp: str
    coherence_score: float
    source_reliability: float
    bias_framing: float
    omission_index: float


@dataclass
class PolitigonResult:
    """Politigon Ideological Topology Result"""
    alignment_vector: Dict[str, float]
    cluster_label: str
    power_axis: Dict[str, Any]
    class_band: str
    figure: str
    role: str
    axes: list
    timestamp: str
    esa_linked: bool


@dataclass
class FallacyResult:
    """FallaxCore fallacy detection result"""
    fallacy_count: int
    severity_score: float  # 0-100 (inverted: lower is better)
    fallacy_types: list
    contradiction_count: int
    gaslighting_detected: bool
    manipulation_detected: bool
    esa_modifier: float  # Adjustment factor for ESA score
    confidence: float  # 0-1.0
    detections: list  # Raw detection objects
    timestamp: str
    entity: str


@dataclass
class DarkPsychResult:
    """Dark Psychology manipulation detection result"""
    manipulation_score: float  # 0-100
    techniques_detected: list  # Manipulation techniques found
    dark_triad_indicators: Dict[str, float]  # narcissism, machiavellianism, psychopathy, sadism (0-10 each)
    cognitive_bias_exploitation: list  # Biases being weaponized
    emotional_manipulation: bool
    gaslighting_detected: bool  # Overlaps with FallaxCore
    confidence: float  # 0-1.0
    risk_level: str  # low, medium, high, severe
    patterns: list  # Detected pattern details
    timestamp: str
    entity: str


@dataclass
class BiasResult:
    """Unified bias detection result (BiasCore)"""
    bias_score: float  # 0-100 (composite of framing, institutional, platform bias)
    framing_bias_score: float  # 0-100 (NPRS framing/loaded language)
    institutional_bias_score: float  # 0-100 (ESA institutional bias)
    platform_bias_score: float  # 0-100 (ESA platform bias)
    bias_types_detected: list  # List of bias types found
    bias_severity: str  # low, medium, high, severe
    violation_count: int  # Total violations across all domains
    framing_violations: list  # NPRS framing bias violations
    institutional_violations: list  # ESA institutional bias violations
    platform_violations: list  # ESA platform bias violations
    partisan_lean: str  # left, right, center, unknown
    evidence: list  # Detected evidence strings
    confidence: float  # 0.0-1.0


@dataclass
class ASPIResult:
    """Automated Source Prioritization Intelligence Result"""
    aspi_score: float  # 0-100 (composite of source quality metrics)
    source_credibility: float  # 0-100 (quality and reliability)
    cross_verification: float  # 0-100 (multi-source corroboration)
    independence_score: float  # 0-100 (conflict of interest detection)
    bot_detection_score: float  # 0-100 (coordinated activity detection)
    source_count: int  # Number of distinct sources
    high_credibility_count: int  # High-credibility source count
    medium_credibility_count: int  # Medium-credibility source count
    low_credibility_count: int  # Low-credibility source count
    violations_detected: list  # Source quality violations
    risk_level: str  # low, medium, high, severe
    evidence: list  # Detected evidence strings
    confidence: float  # 0.0-1.0


@dataclass
class TruthVector:
    """Unified Truth Vector combining all seven systems (Big Seven)"""
    veritaxis_index: float  # 0-100 (weighted fusion)
    ethical_validity: float  # ESA contribution
    narrative_coherence: float  # NPRS contribution
    logical_validity: float  # FallaxCore contribution (inverted severity)
    manipulation_resistance: float  # DarkPsych contribution (inverted score)
    bias_resistance: float  # BiasCore contribution (inverted score) [NEW]
    source_quality: float  # ASPI contribution [NEW]
    ideological_orientation: float  # Politigon contribution
    
    esa_result: ESAResult
    nprs_result: NPRSResult
    politigon_result: PolitigonResult
    fallacy_result: FallacyResult
    darkpsych_result: DarkPsychResult
    bias_result: BiasResult  # [NEW]
    aspi_result: ASPIResult  # [NEW]
    
    confidence: float  # 0-1.0
    timestamp: str
    input_text: str
    
    # Composite flags
    red_flags: list
    green_flags: list
    amber_flags: list
    
    # Recommendations
    verification_priority: str  # HIGH, MEDIUM, LOW
    suggested_chains: list


# ============================================================================
# ENGINE WRAPPERS (with fallback safety)
# ============================================================================

def run_esa_safe(text: str, target: str = "unnamed") -> ESAResult:
    """
    Safe wrapper for ESA-100+ execution with fallback
    """
    try:
        from engines.esa_runner import compute_esa_score
        
        data = {
            "target": target,
            "name": target,
            "tags": extract_tags_from_text(text),
            "metadata": {"source": "ethic_router", "timestamp": datetime.utcnow().isoformat()}
        }
        
        result = compute_esa_score(data)
        
        return ESAResult(
            ethical_score=result.get("final_score", 50.0),
            bias_profile=result.get("bias_profile", {}),
            cultural_context=result.get("cultural_context", "neutral"),
            axes=result.get("axes", {}),
            integrity_score=result["axes"].get("Integrity", 50.0),
            transparency_score=result["axes"].get("Transparency", 50.0),
            accountability_score=result["axes"].get("Accountability", 50.0),
            fairness_score=result["axes"].get("Fairness", 50.0),
            sustainability_score=result["axes"].get("Sustainability", 50.0),
            timestamp=datetime.utcnow().isoformat(),
            target=target
        )
        
    except ImportError as e:
        logger.warning(f"ESA-100+ not available: {e}")
        return get_esa_fallback(target)
    except Exception as e:
        logger.error(f"ESA execution failed: {e}")
        return get_esa_fallback(target)


def run_nprs_safe(text: str, narrative: str = None) -> NPRSResult:
    """
    Safe wrapper for NPRS execution with fallback
    """
    try:
        from engines.nprs_runner import run_nprs
        from engines.scoreboard_evaluator import score_narrative
        
        narrative_text = narrative or text
        
        # Try to use score_narrative if available
        try:
            result = score_narrative({"narrative": narrative_text, "source": "ethic_router"})
        except:
            # Fallback to basic NPRS
            result = {
                "narrative": narrative_text,
                "entropy_index": calculate_entropy(narrative_text),
                "rating": "C",
                "axes": [],
                "tags": []
            }
        
        return NPRSResult(
            plausibility_score=result.get("plausibility_score", calculate_plausibility(narrative_text)),
            credibility_band=result.get("rating", "C"),
            entropy_index=result.get("entropy_index", 0.5),
            flags=result.get("tags", []),
            axes=result.get("axes", []),
            narrative=narrative_text,
            timestamp=datetime.utcnow().isoformat(),
            coherence_score=result.get("coherence_score", 50.0),
            source_reliability=result.get("source_reliability", 50.0),
            bias_framing=result.get("bias_framing", 0.0),
            omission_index=result.get("omission_index", 0.0)
        )
        
    except ImportError as e:
        logger.warning(f"NPRS not available: {e}")
        return get_nprs_fallback(text)
    except Exception as e:
        logger.error(f"NPRS execution failed: {e}")
        return get_nprs_fallback(text)


def run_politigon_safe(text: str, figure: str = "unnamed") -> PolitigonResult:
    """
    Safe wrapper for Politigon execution with fallback
    """
    try:
        from engines.politigon_runner import run_politigon
        from engines.scoreboard_evaluator import compute_politigon_score
        
        data = {
            "figure": figure,
            "role": "unknown",
            "tags": extract_tags_from_text(text),
            "metadata": {"source": "ethic_router"}
        }
        
        try:
            result = compute_politigon_score(data)
        except:
            result = {
                "figure": figure,
                "role": "unknown",
                "class_band": "Unknown",
                "axes": [],
                "esa_linked": False
            }
        
        return PolitigonResult(
            alignment_vector=result.get("alignment_vector", {"ethical_axis": 50}),
            cluster_label=result.get("class_band", "Unknown"),
            power_axis=result.get("power_axis", {}),
            class_band=result.get("class_band", "Unknown"),
            figure=figure,
            role=result.get("role", "unknown"),
            axes=result.get("axes", []),
            timestamp=datetime.utcnow().isoformat(),
            esa_linked=result.get("esa_linked", False)
        )
        
    except ImportError as e:
        logger.warning(f"Politigon not available: {e}")
        return get_politigon_fallback(figure)
    except Exception as e:
        logger.error(f"Politigon execution failed: {e}")
        return get_politigon_fallback(figure)


def run_fallaxcore_safe(text: str, entity: str = "unnamed") -> FallacyResult:
    """
    Safe wrapper for FallaxCore execution with fallback
    """
    try:
        from core.fallaxcore import get_fallaxcore
        
        fallaxcore = get_fallaxcore()
        
        # Run comprehensive analysis
        analysis = fallaxcore.analyze_text(text, entity=entity, context=None)
        
        # Extract key metrics
        summary = analysis.get("summary", {})
        detections = analysis.get("detections", [])
        
        # Count specific detection types
        contradiction_count = sum(1 for d in detections if "contradiction" in d.get("fallacy_type", ""))
        gaslighting_count = sum(1 for d in detections if "gaslighting" in d.get("fallacy_type", "") or 
                                                         "reality_denial" in d.get("fallacy_type", "") or
                                                         "history_revision" in d.get("fallacy_type", ""))
        manipulation_count = sum(1 for d in detections if "manipulation" in d.get("fallacy_type", "") or
                                                           "emotional_manipulation" in d.get("fallacy_type", ""))
        
        # Severity score (0-100, lower is better)
        severity_map = {"low": 10, "medium": 30, "high": 60, "critical": 90}
        severity_scores = [severity_map.get(d.get("severity", "low"), 10) for d in detections]
        avg_severity = sum(severity_scores) / len(severity_scores) if severity_scores else 0
        
        return FallacyResult(
            fallacy_count=summary.get("total_detections", 0),
            severity_score=avg_severity,
            fallacy_types=summary.get("fallacy_types", []),
            contradiction_count=contradiction_count,
            gaslighting_detected=gaslighting_count > 0,
            manipulation_detected=manipulation_count > 0,
            esa_modifier=summary.get("esa_modifier", 1.0),
            confidence=min(0.9, 0.5 + (len(detections) * 0.1)),  # Higher confidence with more detections
            detections=detections,
            timestamp=datetime.utcnow().isoformat(),
            entity=entity
        )
        
    except ImportError as e:
        logger.warning(f"FallaxCore not available: {e}")
        return get_fallaxcore_fallback(entity)
    except Exception as e:
        logger.error(f"FallaxCore execution failed: {e}")
        return get_fallaxcore_fallback(entity)


def get_fallaxcore_fallback(entity: str = "unnamed") -> FallacyResult:
    """Fallback FallacyResult when FallaxCore unavailable"""
    return FallacyResult(
        fallacy_count=0,
        severity_score=0.0,
        fallacy_types=[],
        contradiction_count=0,
        gaslighting_detected=False,
        manipulation_detected=False,
        esa_modifier=1.0,
        confidence=0.0,
        detections=[],
        timestamp=datetime.utcnow().isoformat(),
        entity=entity
    )


def run_darkpsych_safe(text: str, entity: str = "unnamed") -> DarkPsychResult:
    """
    Safe wrapper for Dark Psychology execution with fallback
    """
    try:
        from engines.dark_psychology_runner import calculate_dark_psych_score
        
        # Run dark psychology analysis
        result = calculate_dark_psych_score(text, entity)
        
        return result
        
    except ImportError as e:
        logger.warning(f"DarkPsych not available: {e}")
        return get_darkpsych_fallback(entity)
    except Exception as e:
        logger.error(f"DarkPsych execution failed: {e}")
        return get_darkpsych_fallback(entity)


def get_darkpsych_fallback(entity: str = "unnamed") -> DarkPsychResult:
    """Fallback DarkPsychResult when DarkPsych unavailable"""
    return DarkPsychResult(
        manipulation_score=0.0,
        techniques_detected=[],
        dark_triad_indicators={"narcissism": 0.0, "machiavellianism": 0.0, "psychopathy": 0.0, "sadism": 0.0},
        cognitive_bias_exploitation=[],
        emotional_manipulation=False,
        gaslighting_detected=False,
        confidence=0.0,
        risk_level="low",
        patterns=[],
        timestamp=datetime.utcnow().isoformat(),
        entity=entity
    )


def run_biascore_safe(text: str, context: Optional[Dict] = None) -> BiasResult:
    """
    Safe wrapper for BiasCore execution with fallback
    """
    try:
        from engines.bias_runner import calculate_bias_score
        
        # Run unified bias analysis
        result = calculate_bias_score(text, context)
        
        return result
        
    except ImportError as e:
        logger.warning(f"BiasCore not available: {e}")
        return get_biascore_fallback()
    except Exception as e:
        logger.error(f"BiasCore execution failed: {e}")
        return get_biascore_fallback()


def get_biascore_fallback() -> BiasResult:
    """Fallback BiasResult when BiasCore unavailable"""
    return BiasResult(
        bias_score=0.0,
        framing_bias_score=0.0,
        institutional_bias_score=0.0,
        platform_bias_score=0.0,
        bias_types_detected=[],
        bias_severity="low",
        violation_count=0,
        framing_violations=[],
        institutional_violations=[],
        platform_violations=[],
        partisan_lean="unknown",
        evidence=[],
        confidence=0.0
    )


def run_aspi_safe(text: str, context: Optional[Dict] = None) -> ASPIResult:
    """
    Safe wrapper for ASPI execution with fallback
    """
    try:
        from engines.aspi_runner import calculate_aspi_score
        
        # Run source prioritization analysis
        result = calculate_aspi_score(text, context)
        
        return result
        
    except ImportError as e:
        logger.warning(f"ASPI not available: {e}")
        return get_aspi_fallback()
    except Exception as e:
        logger.error(f"ASPI execution failed: {e}")
        return get_aspi_fallback()


def get_aspi_fallback() -> ASPIResult:
    """Fallback ASPIResult when ASPI unavailable"""
    return ASPIResult(
        aspi_score=50.0,  # Neutral fallback
        source_credibility=50.0,
        cross_verification=50.0,
        independence_score=50.0,
        bot_detection_score=50.0,
        source_count=0,
        high_credibility_count=0,
        medium_credibility_count=0,
        low_credibility_count=0,
        violations_detected=[],
        risk_level="medium",
        evidence=["ASPI unavailable - using fallback"],
        confidence=0.0
    )


# ============================================================================
# ASYNC ORCHESTRATION
# ============================================================================

@lru_cache(maxsize=128)
def _cached_hash(text: str) -> str:
    """Generate cache key for memoization"""
    return f"{hash(text)}_{len(text)}"


async def run_big_seven_async(
    text: str,
    target: str = "unnamed",
    narrative: str = None,
    figure: str = None,
    context: Optional[Dict] = None
) -> TruthVector:
    """
    Parallel async orchestration of all SEVEN forensic analysis systems.
    
    THE BIG SEVEN:
    1. ESA-100+ → Ethical validity (25%)
    2. NPRS → Narrative coherence (20%)
    3. FallaxCore → Logical validity (15%)
    4. DarkPsych → Manipulation detection (12%)
    5. BiasCore → Unified bias detection (13%)
    6. ASPI → Source quality & prioritization (8%)
    7. Politigon → Ideological orientation (7%)
    
    Args:
        text: Input text to analyze
        target: Target entity for ESA analysis
        narrative: Specific narrative text for NPRS (defaults to text)
        figure: Figure/actor for Politigon (defaults to target)
        context: Optional context dict for BiasCore/ASPI
    
    Returns:
        TruthVector: Unified analysis result with all seven systems
    """
    start_time = time.time()
    
    try:
        figure = figure or target
        context = context or {}
        
        # Run all SEVEN systems concurrently
        logger.info(f"[ETHIC ROUTER] 🎯 Running Big Seven analysis on: {text[:50]}...")
        
        esa_task = asyncio.to_thread(run_esa_safe, text, target)
        nprs_task = asyncio.to_thread(run_nprs_safe, text, narrative)
        pol_task = asyncio.to_thread(run_politigon_safe, text, figure)
        fallax_task = asyncio.to_thread(run_fallaxcore_safe, text, target)
        darkpsych_task = asyncio.to_thread(run_darkpsych_safe, text, target)
        bias_task = asyncio.to_thread(run_biascore_safe, text, context)
        aspi_task = asyncio.to_thread(run_aspi_safe, text, context)
        
        results = await asyncio.gather(
            esa_task, nprs_task, pol_task, fallax_task, darkpsych_task, bias_task, aspi_task,
            return_exceptions=True
        )
        
        esa_result, nprs_result, pol_result, fallax_result, darkpsych_result, bias_result, aspi_result = results
        
        # Handle any exceptions
        if isinstance(esa_result, Exception):
            logger.error(f"ESA failed: {esa_result}")
            esa_result = get_esa_fallback(target)
        
        if isinstance(nprs_result, Exception):
            logger.error(f"NPRS failed: {nprs_result}")
            nprs_result = get_nprs_fallback(text)
        
        if isinstance(pol_result, Exception):
            logger.error(f"Politigon failed: {pol_result}")
            pol_result = get_politigon_fallback(figure)
        
        if isinstance(fallax_result, Exception):
            logger.error(f"FallaxCore failed: {fallax_result}")
            fallax_result = get_fallaxcore_fallback(target)
        
        if isinstance(darkpsych_result, Exception):
            logger.error(f"DarkPsych failed: {darkpsych_result}")
            darkpsych_result = get_darkpsych_fallback(target)
        
        if isinstance(bias_result, Exception):
            logger.error(f"BiasCore failed: {bias_result}")
            bias_result = get_biascore_fallback()
        
        if isinstance(aspi_result, Exception):
            logger.error(f"ASPI failed: {aspi_result}")
            aspi_result = get_aspi_fallback()
        
        # Fuse scores into unified Truth Vector
        truth_vector = fuse_into_truth_vector(
            esa_result=esa_result,
            nprs_result=nprs_result,
            politigon_result=pol_result,
            fallax_result=fallax_result,
            darkpsych_result=darkpsych_result,
            bias_result=bias_result,
            aspi_result=aspi_result,
            input_text=text
        )
        
        execution_time = time.time() - start_time
        logger.info(f"[ETHIC ROUTER] ✅ Big Seven complete in {execution_time:.2f}s - Veritaxis Index: {truth_vector.veritaxis_index:.1f}")
        logger.info(
            f"   📊 Scores: ESA={esa_result.ethical_score:.1f}, NPRS={nprs_result.plausibility_score:.1f}, " +
            f"FallaxCore={100-fallax_result.severity_score:.1f}, DarkPsych={100-darkpsych_result.manipulation_score:.1f}, " +
            f"BiasCore={100-bias_result.bias_score:.1f}, ASPI={aspi_result.aspi_score:.1f}, Politigon={pol_result.alignment_vector.get('ethical_axis', 50):.1f}"
        )
        logger.info(
            f"   🧿 Dark Triad: N={darkpsych_result.dark_triad_indicators['narcissism']:.1f}, " +
            f"M={darkpsych_result.dark_triad_indicators['machiavellianism']:.1f}, " +
            f"P={darkpsych_result.dark_triad_indicators['psychopathy']:.1f}"
        )
        logger.info(
            f"   ⚖️ Bias: {bias_result.bias_severity.upper()} ({bias_result.violation_count} violations), " +
            f"Partisan: {bias_result.partisan_lean.upper()}"
        )
        logger.info(
            f"   📰 Sources: {aspi_result.source_count} total (H:{aspi_result.high_credibility_count}/" +
            f"M:{aspi_result.medium_credibility_count}/L:{aspi_result.low_credibility_count}), Risk: {aspi_result.risk_level.upper()}"
        )
        
        return truth_vector
        
    except Exception as e:
        logger.error(f"Ethic Router Error: {e}")
        return get_truth_vector_fallback(text)


async def run_big_five_async(
    text: str,
    target: str = "unnamed",
    narrative: str = None,
    figure: str = None
) -> TruthVector:
    """
    LEGACY: Parallel async orchestration of five systems (ESA, NPRS, FallaxCore, DarkPsych, Politigon).
    
    ⚠️ DEPRECATED: Use run_big_seven_async() instead (includes BiasCore + ASPI)
    
    This function now calls run_big_seven_async() for backward compatibility.
    """
    logger.warning("[ETHIC ROUTER] run_big_five_async() is deprecated. Use run_big_seven_async() instead.")
    return await run_big_seven_async(text, target, narrative, figure)


async def run_big_four_async(
    text: str,
    target: str = "unnamed",
    narrative: str = None,
    figure: str = None
) -> TruthVector:
    """
    LEGACY: Parallel async orchestration of ESA-100+, NPRS, Politigon, and FallaxCore.
    
    ⚠️ DEPRECATED: Use run_big_seven_async() instead (includes DarkPsych + BiasCore + ASPI)
    
    This function now calls run_big_seven_async() for backward compatibility.
    """
    logger.warning("[ETHIC ROUTER] run_big_four_async() is deprecated. Use run_big_seven_async() instead.")
    return await run_big_seven_async(text, target, narrative, figure)


async def run_big_three_async(
    text: str,
    target: str = "unnamed",
    narrative: str = None,
    figure: str = None
) -> TruthVector:
    """
    LEGACY: Parallel async orchestration of ESA-100+, NPRS, and Politigon.
    
    ⚠️ DEPRECATED: Use run_big_seven_async() instead (includes all forensic systems)
    
    This function now calls run_big_seven_async() for backward compatibility.
    """
    logger.warning("[ETHIC ROUTER] run_big_three_async() is deprecated. Use run_big_seven_async() instead.")
    return await run_big_seven_async(text, target, narrative, figure)


def run_big_seven_sync(text: str, target: str = "unnamed", narrative: str = None, figure: str = None, context: Optional[Dict] = None) -> TruthVector:
    """
    Synchronous wrapper for run_big_seven_async
    """
    return asyncio.run(run_big_seven_async(text, target, narrative, figure, context))


def run_big_five_sync(text: str, target: str = "unnamed", narrative: str = None, figure: str = None) -> TruthVector:
    """
    LEGACY: Synchronous wrapper for run_big_five_async
    
    ⚠️ DEPRECATED: Use run_big_seven_sync() instead
    """
    logger.warning("[ETHIC ROUTER] run_big_five_sync() is deprecated. Use run_big_seven_sync() instead.")
    return asyncio.run(run_big_seven_async(text, target, narrative, figure))


def run_big_four_sync(text: str, target: str = "unnamed", narrative: str = None, figure: str = None) -> TruthVector:
    """
    LEGACY: Synchronous wrapper (calls Big Five)
    """
    logger.warning("run_big_four_sync() is deprecated. Use run_big_five_sync() instead.")
    return run_big_five_sync(text, target, narrative, figure)


# ============================================================================
# SCORE FUSION
# ============================================================================

def fuse_into_truth_vector(
    esa_result: ESAResult,
    nprs_result: NPRSResult,
    politigon_result: PolitigonResult,
    fallax_result: FallacyResult,
    darkpsych_result: DarkPsychResult,
    bias_result: BiasResult,
    aspi_result: ASPIResult,
    input_text: str
) -> TruthVector:
    """
    Weighted fusion of all SEVEN systems into a single Truth Vector.
    
    Formula: Veritaxis Index = (ESA × 0.25) + (NPRS × 0.20) + (FallaxCore × 0.15) + (DarkPsych × 0.12) + (BiasCore × 0.13) + (ASPI × 0.08) + (Politigon × 0.07)
    
    Weights tuned for Big Seven:
    - ESA (25%): High weight - ethical foundation is critical
    - NPRS (20%): Medium-high weight - narrative coherence validates claims
    - FallaxCore (15%): Medium weight - logical validity catches fallacies
    - DarkPsych (12%): Medium-low weight - manipulation detection
    - BiasCore (13%): Medium-low weight - framing/institutional/platform bias
    - ASPI (8%): Lower weight - source quality and credibility
    - Politigon (7%): Lowest weight - ideological bias is informative but less deterministic
    
    Note: FallaxCore, DarkPsych, and BiasCore scores are INVERTED (100 - score) since lower = better
    """
    
    # Extract component scores
    esa_score = esa_result.ethical_score
    nprs_score = nprs_result.plausibility_score
    pol_score = politigon_result.alignment_vector.get("ethical_axis", 50.0)
    aspi_score = aspi_result.aspi_score
    
    # FallaxCore: Invert severity (0 = worst, 100 = best) and apply ESA modifier
    logical_validity = (100.0 - fallax_result.severity_score) * fallax_result.esa_modifier
    logical_validity = max(0.0, min(100.0, logical_validity))  # Clamp 0-100
    
    # DarkPsych: Invert manipulation score (100 - manipulation = resistance)
    manipulation_resistance = 100.0 - darkpsych_result.manipulation_score
    manipulation_resistance = max(0.0, min(100.0, manipulation_resistance))  # Clamp 0-100
    
    # BiasCore: Invert bias score (100 - bias = resistance)
    bias_resistance = 100.0 - bias_result.bias_score
    bias_resistance = max(0.0, min(100.0, bias_resistance))  # Clamp 0-100
    
    # Weighted fusion (Big Seven)
    w_esa, w_nprs, w_fallax, w_darkpsych, w_bias, w_aspi, w_pol = 0.25, 0.20, 0.15, 0.12, 0.13, 0.08, 0.07
    veritaxis_index = (
        (esa_score * w_esa) + 
        (nprs_score * w_nprs) + 
        (logical_validity * w_fallax) +
        (manipulation_resistance * w_darkpsych) +
        (bias_resistance * w_bias) +
        (aspi_score * w_aspi) +
        (pol_score * w_pol)
    )
    
    # Calculate confidence based on score variance
    scores = [esa_score, nprs_score, logical_validity, manipulation_resistance, bias_resistance, aspi_score, pol_score]
    score_variance = max(scores) - min(scores)
    confidence = max(0.0, 1.0 - (score_variance / 100.0))
    
    # Aggregate flags
    red_flags = []
    green_flags = []
    amber_flags = []
    
    # ESA flags
    if esa_score < 40:
        red_flags.append("Low ethical score")
    elif esa_score > 80:
        green_flags.append("High ethical integrity")
    else:
        amber_flags.append("Moderate ethical concerns")
    
    # NPRS flags
    if nprs_result.credibility_band in ["D", "F"]:
        red_flags.append(f"Low narrative credibility: {nprs_result.credibility_band}")
    elif nprs_result.credibility_band == "A":
        green_flags.append("High narrative plausibility")
    
    red_flags.extend(nprs_result.flags)
    
    # FallaxCore flags
    if fallax_result.fallacy_count > 5:
        red_flags.append(f"High fallacy count: {fallax_result.fallacy_count} detected")
    elif fallax_result.fallacy_count == 0:
        green_flags.append("No logical fallacies detected")
    elif fallax_result.fallacy_count > 2:
        amber_flags.append(f"Moderate fallacy count: {fallax_result.fallacy_count}")
    
    if fallax_result.gaslighting_detected:
        red_flags.append("⚠️ GASLIGHTING PATTERNS DETECTED (FallaxCore)")
    
    if fallax_result.manipulation_detected:
        red_flags.append("⚠️ EMOTIONAL MANIPULATION DETECTED (FallaxCore)")
    
    if fallax_result.contradiction_count > 0:
        amber_flags.append(f"Contradictions found: {fallax_result.contradiction_count}")
    
    # DarkPsych flags
    if darkpsych_result.manipulation_score >= 70:
        red_flags.append(f"🧿 HIGH MANIPULATION SCORE: {darkpsych_result.manipulation_score:.0f}/100")
    elif darkpsych_result.manipulation_score >= 40:
        amber_flags.append(f"🧿 Moderate manipulation score: {darkpsych_result.manipulation_score:.0f}/100")
    elif darkpsych_result.manipulation_score < 20:
        green_flags.append("🧿 Low manipulation detected")
    
    if darkpsych_result.gaslighting_detected:
        red_flags.append("🧿 GASLIGHTING PATTERNS DETECTED (DarkPsych)")
    
    if darkpsych_result.emotional_manipulation:
        red_flags.append("🧿 EMOTIONAL MANIPULATION TACTICS DETECTED")
    
    if darkpsych_result.risk_level in ["severe", "high"]:
        red_flags.append(f"🧿 Dark Psychology Risk: {darkpsych_result.risk_level.upper()}")
    
    # Dark Triad indicators
    dark_triad = darkpsych_result.dark_triad_indicators
    if any(score >= 7.0 for score in dark_triad.values()):
        high_traits = [trait for trait, score in dark_triad.items() if score >= 7.0]
        red_flags.append(f"🧿 Dark Triad Indicators: {', '.join(high_traits)}")
    
    if len(darkpsych_result.techniques_detected) >= 3:
        amber_flags.append(f"🧿 Multiple manipulation techniques: {len(darkpsych_result.techniques_detected)}")
    
    # BiasCore flags [NEW]
    if bias_result.bias_score >= 70:
        red_flags.append(f"⚖️ HIGH BIAS SCORE: {bias_result.bias_score:.0f}/100 ({bias_result.bias_severity.upper()})")
    elif bias_result.bias_score >= 50:
        amber_flags.append(f"⚖️ Moderate bias: {bias_result.bias_score:.0f}/100 ({bias_result.bias_severity})")
    elif bias_result.bias_score < 30:
        green_flags.append("⚖️ Low bias detected")
    
    if bias_result.violation_count > 5:
        red_flags.append(f"⚖️ High bias violation count: {bias_result.violation_count}")
    elif bias_result.violation_count > 2:
        amber_flags.append(f"⚖️ Moderate bias violations: {bias_result.violation_count}")
    
    if bias_result.partisan_lean in ["left", "right"]:
        amber_flags.append(f"⚖️ Partisan lean detected: {bias_result.partisan_lean.upper()}")
    
    if bias_result.framing_bias_score >= 60:
        red_flags.append("⚖️ SEVERE FRAMING BIAS DETECTED")
    
    if bias_result.institutional_bias_score >= 60:
        red_flags.append("⚖️ INSTITUTIONAL BIAS DETECTED")
    
    if bias_result.platform_bias_score >= 60:
        red_flags.append("⚖️ PLATFORM BIAS DETECTED")
    
    # ASPI flags [NEW]
    if aspi_result.aspi_score < 40:
        red_flags.append(f"📰 LOW SOURCE QUALITY: {aspi_result.aspi_score:.0f}/100 ({aspi_result.risk_level.upper()} risk)")
    elif aspi_result.aspi_score < 60:
        amber_flags.append(f"📰 Moderate source quality: {aspi_result.aspi_score:.0f}/100")
    elif aspi_result.aspi_score >= 80:
        green_flags.append("📰 High source quality")
    
    if aspi_result.source_count <= 1:
        red_flags.append("📰 SINGLE SOURCE DEPENDENCY")
    elif aspi_result.source_count == 2:
        amber_flags.append("📰 Limited source diversity (2 sources)")
    elif aspi_result.source_count >= 5:
        green_flags.append(f"📰 Excellent source diversity ({aspi_result.source_count} sources)")
    
    if aspi_result.low_credibility_count > aspi_result.high_credibility_count:
        red_flags.append("📰 MORE LOW-CREDIBILITY THAN HIGH-CREDIBILITY SOURCES")
    
    if len(aspi_result.violations_detected) > 3:
        red_flags.append(f"📰 Multiple source violations: {len(aspi_result.violations_detected)}")
    
    if "bot_sources" in aspi_result.violations_detected:
        red_flags.append("📰 BOT/COORDINATED ACTIVITY DETECTED")
    
    # Politigon flags
    if "extreme" in politigon_result.cluster_label.lower():
        red_flags.append(f"Extreme ideological position: {politigon_result.cluster_label}")
    
    # Determine verification priority (updated for Big Seven)
    if (veritaxis_index < 40 or len(red_flags) > 3 or darkpsych_result.risk_level == "severe" or 
        bias_result.bias_severity == "severe" or aspi_result.risk_level == "severe"):
        verification_priority = "HIGH"
        suggested_chains = ["VERIFICATION_CHAIN", "FORENSIC_CHAIN", "INFLUENCE_DETECTION_CHAIN", "DARK_PSYCH_DEEP_DIVE", "BIAS_ANALYSIS_CHAIN", "SOURCE_VERIFICATION_CHAIN"]
    elif veritaxis_index < 65 or len(red_flags) > 0:
        verification_priority = "MEDIUM"
        suggested_chains = ["VERIFICATION_CHAIN", "NARRATIVE_DRIFT_CHAIN", "BIAS_CHECK_CHAIN"]
    else:
        verification_priority = "LOW"
        suggested_chains = ["LINGUISTIC_CHAIN"]
    
    return TruthVector(
        veritaxis_index=round(veritaxis_index, 2),
        ethical_validity=esa_score,
        narrative_coherence=nprs_score,
        logical_validity=logical_validity,
        manipulation_resistance=manipulation_resistance,
        bias_resistance=bias_resistance,  # [NEW]
        source_quality=aspi_score,  # [NEW]
        ideological_orientation=pol_score,
        esa_result=esa_result,
        nprs_result=nprs_result,
        politigon_result=politigon_result,
        fallacy_result=fallax_result,
        darkpsych_result=darkpsych_result,
        bias_result=bias_result,  # [NEW]
        aspi_result=aspi_result,  # [NEW]
        confidence=round(confidence, 3),
        timestamp=datetime.utcnow().isoformat(),
        input_text=input_text,
        red_flags=red_flags,
        green_flags=green_flags,
        amber_flags=amber_flags,
        verification_priority=verification_priority,
        suggested_chains=suggested_chains
    )


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def extract_tags_from_text(text: str) -> list:
    """Extract relevant tags from text for scoring"""
    tags = []
    text_lower = text.lower()
    
    # Negative indicators
    if any(word in text_lower for word in ["scandal", "corrupt", "fraud", "lying"]):
        tags.append("scandal")
    if any(word in text_lower for word in ["contradict", "inconsistent", "flip-flop"]):
        tags.append("contradiction")
    
    # Positive indicators
    if any(word in text_lower for word in ["transparent", "honest", "integrity"]):
        tags.append("transparent")
    if any(word in text_lower for word in ["community", "public", "reform"]):
        tags.append("community")
    
    return tags


def calculate_entropy(text: str) -> float:
    """Simple entropy calculation for narrative coherence"""
    if not text or len(text) < 10:
        return 0.5
    
    # Very basic entropy based on character distribution
    from collections import Counter
    char_freq = Counter(text.lower())
    total = len(text)
    
    entropy = 0.0
    for count in char_freq.values():
        p = count / total
        if p > 0:
            entropy -= p * (p ** 0.5)  # Simplified
    
    # Normalize to 0-1
    return min(1.0, max(0.0, entropy / 3.0))


def calculate_plausibility(text: str) -> float:
    """Calculate basic plausibility score"""
    # Simple heuristics
    score = 50.0
    
    # Length bonus
    if 50 < len(text) < 1000:
        score += 10
    
    # Coherence indicators
    if any(word in text.lower() for word in ["because", "therefore", "evidence", "shows"]):
        score += 15
    
    # Red flags
    if any(word in text.lower() for word in ["definitely", "always", "never", "everyone knows"]):
        score -= 20
    
    return max(0, min(100, score))


# ============================================================================
# FALLBACK HANDLERS
# ============================================================================

def get_esa_fallback(target: str) -> ESAResult:
    """Fallback ESA result when system unavailable"""
    return ESAResult(
        ethical_score=50.0,
        bias_profile={"status": "unavailable"},
        cultural_context="unknown",
        axes={"Integrity": 50, "Transparency": 50, "Accountability": 50, "Fairness": 50, "Sustainability": 50},
        integrity_score=50.0,
        transparency_score=50.0,
        accountability_score=50.0,
        fairness_score=50.0,
        sustainability_score=50.0,
        timestamp=datetime.utcnow().isoformat(),
        target=target
    )


def get_nprs_fallback(text: str) -> NPRSResult:
    """Fallback NPRS result when system unavailable"""
    return NPRSResult(
        plausibility_score=50.0,
        credibility_band="C",
        entropy_index=0.5,
        flags=["system_unavailable"],
        axes=[],
        narrative=text[:100],
        timestamp=datetime.utcnow().isoformat(),
        coherence_score=50.0,
        source_reliability=50.0,
        bias_framing=0.0,
        omission_index=0.0
    )


def get_politigon_fallback(figure: str) -> PolitigonResult:
    """Fallback Politigon result when system unavailable"""
    return PolitigonResult(
        alignment_vector={"ethical_axis": 50},
        cluster_label="Unknown",
        power_axis={},
        class_band="Unknown",
        figure=figure,
        role="unknown",
        axes=[],
        timestamp=datetime.utcnow().isoformat(),
        esa_linked=False
    )


def get_truth_vector_fallback(text: str) -> TruthVector:
    """Complete fallback Truth Vector"""
    return fuse_into_truth_vector(
        esa_result=get_esa_fallback("unknown"),
        nprs_result=get_nprs_fallback(text),
        politigon_result=get_politigon_fallback("unknown"),
        fallax_result=get_fallaxcore_fallback("unknown"),
        darkpsych_result=get_darkpsych_fallback("unknown"),
        input_text=text
    )


# ============================================================================
# EXPORT UTILITIES
# ============================================================================

def truth_vector_to_dict(tv: TruthVector) -> dict:
    """Convert TruthVector to dictionary for JSON export"""
    return {
        "VeritaxisIndex": tv.veritaxis_index,
        "confidence": tv.confidence,
        "verification_priority": tv.verification_priority,
        "suggested_chains": tv.suggested_chains,
        "timestamp": tv.timestamp,
        
        "ESA100": asdict(tv.esa_result),
        "NPRS": asdict(tv.nprs_result),
        "Politigon": asdict(tv.politigon_result),
        "FallaxCore": asdict(tv.fallacy_result),
        "DarkPsych": asdict(tv.darkpsych_result),
        
        "flags": {
            "red": tv.red_flags,
            "green": tv.green_flags,
            "amber": tv.amber_flags
        },
        
        "components": {
            "ethical_validity": tv.ethical_validity,
            "narrative_coherence": tv.narrative_coherence,
            "logical_validity": tv.logical_validity,
            "manipulation_resistance": tv.manipulation_resistance,
            "ideological_orientation": tv.ideological_orientation
        }
    }


def format_truth_vector_markdown(tv: TruthVector) -> str:
    """Format Truth Vector as Markdown report"""
    lines = []
    lines.append("# 🎯 Veritaxis Truth Vector Analysis\n")
    lines.append(f"**Timestamp:** {tv.timestamp}")
    lines.append(f"**Input:** {tv.input_text[:100]}...\n")
    
    lines.append("## 📊 Veritaxis Index Summary")
    lines.append(f"**Overall Score:** {tv.veritaxis_index} / 100")
    lines.append(f"**Confidence:** {tv.confidence * 100:.1f}%")
    lines.append(f"**Verification Priority:** {tv.verification_priority}\n")
    
    lines.append("| System | Score | Weight | Contribution |")
    lines.append("|--------|-------|--------|--------------|")
    lines.append(f"| ESA-100+ (Ethics) | {tv.ethical_validity:.1f} | 35% | {tv.ethical_validity * 0.35:.1f} |")
    lines.append(f"| NPRS (Narrative) | {tv.narrative_coherence:.1f} | 30% | {tv.narrative_coherence * 0.30:.1f} |")
    lines.append(f"| FallaxCore (Logic) | {tv.logical_validity:.1f} | 20% | {tv.logical_validity * 0.20:.1f} |")
    lines.append(f"| Politigon (Ideology) | {tv.ideological_orientation:.1f} | 15% | {tv.ideological_orientation * 0.15:.1f} |")
    lines.append(f"| Politigon (Ideology) | {tv.ideological_orientation:.1f} | 20% | {tv.ideological_orientation * 0.20:.1f} |\n")
    
    if tv.red_flags:
        lines.append("## 🚨 Red Flags")
        for flag in tv.red_flags:
            lines.append(f"- ⛔ {flag}")
        lines.append("")
    
    if tv.green_flags:
        lines.append("## ✅ Green Flags")
        for flag in tv.green_flags:
            lines.append(f"- ✓ {flag}")
        lines.append("")
    
    if tv.amber_flags:
        lines.append("## ⚠️ Amber Flags")
        for flag in tv.amber_flags:
            lines.append(f"- ⚠ {flag}")
        lines.append("")
    
    lines.append("## 🔗 Suggested Analysis Chains")
    for chain in tv.suggested_chains:
        lines.append(f"- {chain}")
    
    return "\n".join(lines)


# ============================================================================
# MAIN INTERFACE
# ============================================================================

if __name__ == "__main__":
    # Test the ethic router
    test_text = "The politician claimed that climate change is a hoax created by scientists seeking grant money."
    
    print("="*70)
    print("ETHIC ROUTER - BIG THREE TEST")
    print("="*70 + "\n")
    
    truth_vector = run_big_three_sync(
        text=test_text,
        target="politician",
        narrative=test_text,
        figure="politician"
    )
    
    print(format_truth_vector_markdown(truth_vector))
    print("\n" + "="*70)
    print(f"JSON Output:\n")
    import json
    print(json.dumps(truth_vector_to_dict(truth_vector), indent=2))
