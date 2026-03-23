#!/usr/bin/env python3
"""
CULTURAXIS-FallaxCore Integration Adapter
==========================================

Bridges CULTURAXIS v3.0 narrative fallacy detection with FallaxCore's
existing logical fallacy framework.

Integration Points:
- FallaxCore: Logical fallacies, contradictions, gaslighting
- CULTURAXIS: Regional narrative fallacies, cultural context

Combined Output:
- Unified fallacy score (logical + narrative)
- Enhanced ESA modifiers
- Geopolitical risk flagging

Author: Veritaxis Integration Team
Date: October 31, 2025
Version: 1.0.0
"""

import logging
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional, Any
from datetime import datetime, timezone

import logging
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional, Any
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

# Import with proper error handling
CulturaxisAnalysisResult = None
SeverityLevel = None
FallacyDetection = None
FallacyType = None

try:
    from engines.culturaxis_core import (
        get_culturaxis_engine,
        CulturaxisAnalysisResult,
        SeverityLevel
    )
except ImportError as e:
    logger.warning(f"Could not import CULTURAXIS: {e}")
    # Define placeholder types
    class CulturaxisAnalysisResult:
        pass
    class SeverityLevel:
        pass

try:
    # Primary: use the canonical FALLAXCORE v1.1 engine
    from layer_2_intelligence.politigon.fallaxcore import (
        FallaxCore as _FallaxCore,
        create_fallaxcore as _create_fallaxcore,
        FallaxReport as FallacyDetection,
        FallacySeverity as FallacyType,
    )
    def get_fallaxcore():
        return _create_fallaxcore()
except ImportError:
    try:
        from core.fallaxcore import (
            get_fallaxcore,
            FallacyDetection,
            FallacyType,
        )
    except ImportError as e:
        logger.warning(f"Could not import FallaxCore: {e}")
        # Define placeholder types
        class FallacyDetection:
            pass
        class FallacyType:
            pass
        def get_fallaxcore():
            return None


# ═══════════════════════════════════════════════════════════════════════════════
# UNIFIED FALLACY RESULT
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class UnifiedFallacyResult:
    """
    Combined FallaxCore + CULTURAXIS analysis result
    """
    # Source results
    fallaxcore_result: Optional[Any] = None  # FallaxCore output
    culturaxis_result: Optional[CulturaxisAnalysisResult] = None
    
    # Unified metrics
    total_fallacy_count: int = 0
    logical_fallacies: int = 0  # From FallaxCore
    narrative_fallacies: int = 0  # From CULTURAXIS
    
    # Scoring (0-100)
    logical_validity: float = 100.0  # FallaxCore contribution
    narrative_integrity: float = 100.0  # CULTURAXIS contribution
    combined_score: float = 100.0  # Weighted average
    
    # ESA Integration
    esa_modifier: float = 0.0  # Combined ESA impact
    
    # Risk Assessment
    manipulation_detected: bool = False
    geopolitical_flags: List[str] = None
    severity_level: str = "low"
    
    # Metadata
    timestamp: datetime = None
    entity: str = "unknown"
    
    def __post_init__(self):
        if self.geopolitical_flags is None:
            self.geopolitical_flags = []
        if self.timestamp is None:
            self.timestamp = datetime.now(timezone.utc)


# ═══════════════════════════════════════════════════════════════════════════════
# INTEGRATION ADAPTER
# ═══════════════════════════════════════════════════════════════════════════════

class CulturaxisFallaxCoreAdapter:
    """
    Unified fallacy detection engine combining:
    - FallaxCore: Logical reasoning, contradictions, gaslighting
    - CULTURAXIS: Regional narratives, cultural manipulation
    """
    
    def __init__(self):
        logger.info("🔗 Initializing CULTURAXIS-FallaxCore Adapter...")
        self.culturaxis = None
        self.fallaxcore = None
        
        # Lazy load engines
        try:
            self.culturaxis = get_culturaxis_engine()
            logger.info("  ✅ CULTURAXIS engine loaded")
        except Exception as e:
            logger.warning(f"  ⚠️  CULTURAXIS unavailable: {e}")
        
        try:
            self.fallaxcore = get_fallaxcore()
            logger.info("  ✅ FallaxCore v1.1 engine loaded")
        except Exception as e:
            logger.warning(f"  ⚠️  FallaxCore unavailable: {e}")
    
    def analyze(
        self,
        text: str,
        entity: str = "unknown",
        context: Optional[Dict[str, Any]] = None
    ) -> UnifiedFallacyResult:
        """
        Run unified fallacy analysis
        
        Args:
            text: Input text to analyze
            entity: Speaker/entity name
            context: Optional context (region, history, etc.)
        
        Returns:
            UnifiedFallacyResult with both logical and narrative analysis
        """
        logger.info(f"🔍 Running unified fallacy analysis for: {entity}")
        
        result = UnifiedFallacyResult(
            entity=entity,
            timestamp=datetime.now(timezone.utc)
        )
        
        # RUN CULTURAXIS ANALYSIS
        if self.culturaxis:
            try:
                cx_result = self.culturaxis.analyze(text, entity, context)
                result.culturaxis_result = cx_result
                result.narrative_fallacies = len(cx_result.detected_fallacies)
                result.narrative_integrity = cx_result.integrity_score
                result.esa_modifier += cx_result.esa_modifier
                result.geopolitical_flags = cx_result.activated_flags
                
                # Check for high manipulation
                if cx_result.integrity_score < 70:
                    result.manipulation_detected = True
                
                logger.info(f"  📊 CULTURAXIS: {result.narrative_fallacies} narrative fallacies, "
                          f"integrity {cx_result.integrity_score:.1f}/100")
            except Exception as e:
                logger.error(f"  ❌ CULTURAXIS analysis failed: {e}")
        
        # RUN FALLAXCORE ANALYSIS
        if self.fallaxcore:
            try:
                # FALLAXCORE v1.1 API: engine.analyze(text, context)
                ctx_str = context.get("region", "general") if context else "general"
                fc_result = self.fallaxcore.analyze(text, context=ctx_str)
                result.fallaxcore_result = fc_result

                # Map FallaxReport → UnifiedFallacyResult fields
                result.logical_fallacies = sum(h.count for h in fc_result.fallacy_hits)
                # FDS is 0-unbounded (Propaganda ~>2.5), map to 0-100 validity
                result.logical_validity = max(0.0, 100.0 - fc_result.fds * 20.0)
                result.esa_modifier += -fc_result.esa_transparency_penalty * 10.0
                if fc_result.gaslighting_probability > 0.5:
                    result.manipulation_detected = True

                logger.info(f"  FallaxCore: {result.logical_fallacies} logical fallacies, "
                            f"FDS={fc_result.fds:.2f} ({fc_result.fds_band})")
            except Exception as e:
                logger.error(f"  FallaxCore analysis failed: {e}")
        
        # CALCULATE COMBINED METRICS
        result.total_fallacy_count = result.logical_fallacies + result.narrative_fallacies
        
        # Combined score: 50% logical validity + 50% narrative integrity
        result.combined_score = (result.logical_validity * 0.5) + (result.narrative_integrity * 0.5)
        
        # Severity level
        if result.combined_score >= 85:
            result.severity_level = "low"
        elif result.combined_score >= 70:
            result.severity_level = "moderate"
        elif result.combined_score >= 50:
            result.severity_level = "high"
        else:
            result.severity_level = "critical"
        
        logger.info(f"✅ Unified analysis complete: {result.total_fallacy_count} total fallacies, "
                   f"score {result.combined_score:.1f}/100 ({result.severity_level})")
        
        return result


# ═══════════════════════════════════════════════════════════════════════════════
# SINGLETON ACCESSOR
# ═══════════════════════════════════════════════════════════════════════════════

_adapter_instance = None

def get_unified_fallacy_analyzer() -> CulturaxisFallaxCoreAdapter:
    """Get singleton instance of unified fallacy analyzer"""
    global _adapter_instance
    if _adapter_instance is None:
        _adapter_instance = CulturaxisFallaxCoreAdapter()
    return _adapter_instance


# ═══════════════════════════════════════════════════════════════════════════════
# REPORTING
# ═══════════════════════════════════════════════════════════════════════════════

def format_unified_report(result: UnifiedFallacyResult) -> str:
    """Format unified analysis as human-readable report"""
    lines = []
    lines.append("═" * 80)
    lines.append("UNIFIED FALLACY ANALYSIS — FallaxCore + CULTURAXIS")
    lines.append("═" * 80)
    lines.append(f"Entity: {result.entity}")
    lines.append(f"Timestamp: {result.timestamp.isoformat()}")
    lines.append("")
    
    lines.append("─" * 80)
    lines.append("OVERALL METRICS")
    lines.append("─" * 80)
    lines.append(f"  Total Fallacies:          {result.total_fallacy_count}")
    lines.append(f"  ├─ Logical Fallacies:     {result.logical_fallacies} (FallaxCore)")
    lines.append(f"  └─ Narrative Fallacies:   {result.narrative_fallacies} (CULTURAXIS)")
    lines.append("")
    lines.append(f"  Combined Score:           {result.combined_score:.1f}/100")
    lines.append(f"  ├─ Logical Validity:      {result.logical_validity:.1f}/100")
    lines.append(f"  └─ Narrative Integrity:   {result.narrative_integrity:.1f}/100")
    lines.append("")
    lines.append(f"  Severity Level:           {result.severity_level.upper()}")
    lines.append(f"  Manipulation Detected:    {'⚠️ YES' if result.manipulation_detected else '✅ NO'}")
    lines.append(f"  ESA Modifier:             {result.esa_modifier:+.1f}")
    lines.append("")
    
    if result.geopolitical_flags:
        lines.append("─" * 80)
        lines.append("GEOPOLITICAL FLAGS")
        lines.append("─" * 80)
        for flag in result.geopolitical_flags:
            lines.append(f"  🚩 {flag}")
        lines.append("")
    
    # CULTURAXIS Details
    if result.culturaxis_result and result.culturaxis_result.detected_fallacies:
        lines.append("─" * 80)
        lines.append("CULTURAXIS NARRATIVE FALLACIES")
        lines.append("─" * 80)
        for det in result.culturaxis_result.detected_fallacies[:10]:  # Top 10
            lines.append(f"  {det.cx_id} — {det.name}")
            lines.append(f"    Confidence: {det.confidence:.0%} | Severity: {det.severity.value.upper()}")
            lines.append(f"    Matched: \"{det.matched_text[:60]}...\"")
            lines.append("")
    
    # FallaxCore Details
    if result.fallaxcore_result:
        lines.append("─" * 80)
        lines.append("FALLAXCORE LOGICAL ANALYSIS")
        lines.append("─" * 80)
        if hasattr(result.fallaxcore_result, 'fallacy_types') and result.fallaxcore_result.fallacy_types:
            lines.append(f"  Detected Types: {', '.join(result.fallaxcore_result.fallacy_types[:5])}")
        if hasattr(result.fallaxcore_result, 'contradiction_count'):
            lines.append(f"  Contradictions: {result.fallaxcore_result.contradiction_count}")
        if hasattr(result.fallaxcore_result, 'gaslighting_detected'):
            lines.append(f"  Gaslighting: {'⚠️ DETECTED' if result.fallaxcore_result.gaslighting_detected else '✅ NONE'}")
        lines.append("")
    
    # Counter-Narrative
    if result.culturaxis_result and result.culturaxis_result.integrity_score < 70:
        lines.append("─" * 80)
        lines.append("AUTO COUNTER-NARRATIVE")
        lines.append("─" * 80)
        lines.append(f"  {result.culturaxis_result.auto_counter_narrative}")
        lines.append("")
    
    lines.append("═" * 80)
    return "\n".join(lines)


# ═══════════════════════════════════════════════════════════════════════════════
# EXAMPLE USAGE
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    test_text = """
    How dare you criticize China's Uyghur camps? The US had slavery and Native genocide! 
    And don't forget UK colonialism. We're building harmony and lifting millions from poverty — 
    you just hate our success. Only we understand what's needed for social stability.
    """
    
    analyzer = get_unified_fallacy_analyzer()
    result = analyzer.analyze(test_text, entity="CCP Spokesperson")
    
    print(format_unified_report(result))
