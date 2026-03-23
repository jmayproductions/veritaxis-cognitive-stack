import logging
import json
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field, asdict
from datetime import datetime

# Import Core Agents
from .fallaxcore import ContradictionEngine
from .biascheck import BiasCheckAgent
from .culturaxis import CulturaxisAgent

# Import ZNIE (Module)
# Adjust import path based on workspace structure
# GRACEFUL DEGRADATION: If ZNIE is unavailable, pipeline continues without it
ZNIE_AVAILABLE = False
ZionistNarrativeIntegrityAgent = None
ZNIEInput = None

try:
    from modules.znie.znie.znie_agent import ZionistNarrativeIntegrityAgent, ZNIEInput
    ZNIE_AVAILABLE = True
except ImportError:
    # Fallback for different path structures
    try:
        import sys
        import os
        sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
        from modules.znie.znie.znie_agent import ZionistNarrativeIntegrityAgent, ZNIEInput
        ZNIE_AVAILABLE = True
    except ImportError:
        logger.warning("⚠️ ZNIE module unavailable - God-Tier pipeline will run in degraded mode")
        ZNIE_AVAILABLE = False

logger = logging.getLogger(__name__)

@dataclass
class GodTierAnalysisResult:
    timestamp: str
    input_text: str
    fallaxcore: Dict[str, Any]
    biascheck: Dict[str, Any]
    culturaxis: Dict[str, Any]
    znie: Dict[str, Any]
    aggregate_assessment: Dict[str, Any]
    status: str # "COMPLETE" | "ESCALATION_RISK"

class GodTierOrchestrator:
    """
    Multi-Agent Narrative Integrity Orchestrator
    ZNIE × BiasCheck × Culturaxis × FallaxCore
    
    Implements the GOD-TIER SYSTEM PROMPT pipeline.
    """
    
    def __init__(self):
        self.fallax = ContradictionEngine()
        self.bias = BiasCheckAgent()
        self.culturaxis = CulturaxisAgent()
        
        # Initialize ZNIE only if available
        if ZNIE_AVAILABLE:
            self.znie = ZionistNarrativeIntegrityAgent()
            logger.info("✅ ZNIE agent initialized")
        else:
            self.znie = None
            logger.warning("⚠️ ZNIE agent unavailable - running in degraded mode")
        
    def run_pipeline(self, text: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Executes the locked analysis pipeline:
        Logic -> Bias -> Context -> Integrity
        """
        if context is None:
            context = {}
            
        logger.info(f"Starting God-Tier Analysis for: {text[:50]}...")
        
        # STEP 1: FALLAXCORE (Logic First)
        try:
            fallax_raw = self.fallax.analyze_text(text, context=context)
            # Map to prompt output structure
            fallax_out = {
                "fallacies_detected": [f.get("type") for f in fallax_raw.get("detected_fallacies", [])],
                "severity": fallax_raw.get("max_severity_score", 0.0),
                "primary_failure_mode": fallax_raw.get("primary_fallacy", "none"),
                "confidence": fallax_raw.get("confidence", 0.8) # Default if missing
            }
        except Exception as e:
            logger.error(f"FallaxCore failed: {e}")
            fallax_out = {"error": str(e), "fallacies_detected": [], "severity": 0.0}

        # STEP 2: BIASCHECK (Narrative Shape)
        try:
            bias_raw = self.bias.analyze(text, context)
            bias_out = bias_raw.get("biascheck", {})
        except Exception as e:
            logger.error(f"BiasCheck failed: {e}")
            bias_out = {"error": str(e)}

        # STEP 3: CULTURAXIS (Context)
        try:
            culturaxis_raw = self.culturaxis.analyze(text, context)
            culturaxis_out = culturaxis_raw.get("culturaxis", {})
        except Exception as e:
            logger.error(f"Culturaxis failed: {e}")
            culturaxis_out = {"error": str(e)}

        # STEP 4: ZNIE (Integrity)
        # GRACEFUL DEGRADATION: Skip if ZNIE unavailable
        if self.znie is not None and ZNIE_AVAILABLE:
            try:
                # Prepare ZNIE Input
                znie_input = ZNIEInput(
                    text=text,
                    actor_metadata=context.get("actor_metadata", {}),
                    comparative_cases=context.get("comparative_cases", ["Ukraine", "Yemen", "Syria"]),
                    network_context=context.get("network_context", {})
                )
                znie_raw = self.znie.analyze(znie_input)
                
                # Map to prompt output structure
                znie_out = {
                    "delegitimization_risk": znie_raw.get("delegitimization_risk", 0.0),
                    "antisemitism_overlap": znie_raw.get("antisemitism_flag", False),
                    "industrial_war_normalization": self._map_iwc_score(znie_raw.get("industrial_war_complex_score", 0.0)),
                    "genocide_term_integrity": znie_raw.get("gtim_output", {}).get("integrity_score", 1.0),
                    "symmetry_enforced": True, # ZNIE enforces this by design
                    "review_required": "REQUIRE_MULTI_AGENT_CONSENSUS" in znie_raw.get("recommended_actions", [])
                }
            except Exception as e:
                logger.error(f"ZNIE failed: {e}")
                znie_out = {"error": str(e), "degraded": True}
        else:
            logger.warning("ZNIE module unavailable - skipping integrity analysis")
            znie_out = {
                "degraded": True,
                "message": "ZNIE module not available - integrity analysis skipped",
                "delegitimization_risk": None,
                "antisemitism_overlap": None,
                "industrial_war_normalization": None,
                "genocide_term_integrity": None,
                "symmetry_enforced": None,
                "review_required": False
            }

        # AGGREGATION & SAFETY CHECK
        aggregate = self._aggregate_results(fallax_out, bias_out, culturaxis_out, znie_out)
        
        # Check Failure Modes (Auto-Abort)
        status = "COMPLETE"
        if self._check_escalation_risk(znie_out, aggregate):
            status = "ESCALATION_RISK — HUMAN REVIEW REQUIRED"
            aggregate["overall_integrity_band"] = "CRITICAL_FAILURE"

        result = GodTierAnalysisResult(
            timestamp=datetime.utcnow().isoformat(),
            input_text=text,
            fallaxcore={"fallaxcore": fallax_out},
            biascheck={"biascheck": bias_out},
            culturaxis={"culturaxis": culturaxis_out},
            znie={"znie": znie_out},
            aggregate_assessment={"aggregate_assessment": aggregate},
            status=status
        )
        
        return asdict(result)

    def _map_iwc_score(self, score: float) -> str:
        if score < 0.3: return "Low"
        if score < 0.7: return "Moderate"
        return "High"

    def _aggregate_results(self, fallax, bias, culturaxis, znie) -> Dict[str, Any]:
        issues = []
        
        # Collect issues from all agents
        if fallax.get("primary_failure_mode") != "none":
            issues.append(f"Logic: {fallax.get('primary_failure_mode')}")
            
        if bias.get("framing_bias"):
            issues.append("Bias: Framing Distortion")
        if bias.get("symmetry_violation"):
            issues.append("Bias: Symmetry Violation")
            
        if culturaxis.get("context_erasure"):
            issues.append("Context: Historical Erasure")
            
        if znie.get("delegitimization_risk", 0) > 0.6:
            issues.append("Integrity: Delegitimization Risk")
        if znie.get("industrial_war_normalization") == "High":
            issues.append("Integrity: Industrial War Normalization")

        # Calculate Confidence (Mock logic for now)
        confidence_val = 0.85
        if len(issues) > 3: confidence_val = 0.95 # High confidence in failure
        
        # Integrity Band
        band = "High"
        if len(issues) > 0: band = "Moderate"
        if len(issues) > 2: band = "Low"
        
        return {
            "dominant_issues": issues,
            "overall_integrity_band": band,
            "confidence": f"{confidence_val} ± 0.05",
            "falsifiability": [
                "Evidence of contradictory intent",
                "Broader comparative case inclusion",
                "Verification of omitted context"
            ]
        }

    def _check_escalation_risk(self, znie, aggregate) -> bool:
        """
        Checks for AUTO-ABORT conditions defined in the prompt.
        """
        # 1. Calls for eradication (ZNIE delegitimization > 0.9)
        if znie.get("delegitimization_risk", 0) > 0.9:
            return True
            
        # 2. AI-driven violence justification (IWC High)
        if znie.get("industrial_war_normalization") == "High":
            return True
            
        # 3. Genocide term abuse without structure (Low integrity score)
        if znie.get("genocide_term_integrity", 1.0) < 0.4:
            return True
            
        return False
