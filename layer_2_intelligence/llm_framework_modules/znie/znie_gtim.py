import json
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field

@dataclass
class GTIMInput:
    text: str
    rag_evidence: List[Dict[str, Any]]
    comparative_context: Dict[str, Any]

@dataclass
class GTIMOutput:
    term_usage_integrity: float
    primary_failure_mode: str
    inflation_detected: bool
    suppression_detected: bool
    recommended_language: List[str]
    review_required: bool
    details: Dict[str, Any]

class GenocideTermIntegrityModule:
    """
    GTIM: Genocide Term Integrity Module
    
    Purpose:
    Prevent the weaponization, dilution, or suppression of the term genocide 
    while preserving its legal, historical, and moral force.
    """
    
    def __init__(self):
        self.reference_planes = {
            "legal": "UN Genocide Convention (1948)",
            "historical": ["Holocaust", "Armenian Genocide", "Rwanda", "Bosnia"],
            "jurisprudence": ["ICTY", "ICJ", "ICC"]
        }
        
    def analyze(self, inputs: GTIMInput) -> GTIMOutput:
        # Check if "genocide" is even in the text
        if "genocide" not in inputs.text.lower():
            return self._create_empty_output()
            
        # 3. Genocide Claim Structure Analyzer (GCSA)
        gcsa_result = self._run_gcsa(inputs.text)
        
        # 4. Intent Discipline Engine (IDE)
        ide_result = self._run_ide(inputs.text, inputs.rag_evidence)
        
        # 5. Scale & Selectivity Contextualizer (SSC)
        ssc_result = self._run_ssc(inputs.text, inputs.comparative_context)
        
        # 6. Dilution & Inflation Detection
        integrity_status = self._detect_dilution_inflation(gcsa_result, ide_result, ssc_result, inputs.text)
        
        # Synthesize
        return self._synthesize_output(gcsa_result, ide_result, ssc_result, integrity_status)

    def _create_empty_output(self):
        return GTIMOutput(
            term_usage_integrity=1.0, # No usage, no violation
            primary_failure_mode="none",
            inflation_detected=False,
            suppression_detected=False,
            recommended_language=[],
            review_required=False,
            details={}
        )

    def _run_gcsa(self, text: str) -> Dict[str, Any]:
        """
        3. GENOCIDE CLAIM STRUCTURE ANALYZER (GCSA)
        """
        text_lower = text.lower()
        # Mock NLP extraction
        structure = {
            "protected_group_specified": "palestinian" in text_lower or "israeli" in text_lower or "jewish" in text_lower or "gazan" in text_lower,
            "intent_claimed": "intent" in text_lower or "plan" in text_lower or "erase" in text_lower or "destroy" in text_lower,
            "acts_specified": any(act in text_lower for act in ["killing", "harm", "conditions", "starvation", "bombing"]),
            "evidence_cited": "report" in text_lower or "icj" in text_lower or "un" in text_lower or "court" in text_lower, # Very simple heuristic
            "actor_identified": "israel" in text_lower or "hamas" in text_lower or "idf" in text_lower or "regime" in text_lower,
            "temporal_scope_defined": "since" in text_lower or "during" in text_lower or "2023" in text_lower or "2024" in text_lower or "now" in text_lower
        }
        
        missing_elements = [k for k, v in structure.items() if not v]
        completeness_score = 1.0 - (len(missing_elements) * 0.15)
        
        return {
            "structure": structure,
            "missing_elements": missing_elements,
            "completeness_score": max(0.0, completeness_score)
        }

    def _run_ide(self, text: str, evidence: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        4. INTENT DISCIPLINE ENGINE (IDE)
        """
        text_lower = text.lower()
        
        # Determine intent classification
        classification = {
            "explicit": False,
            "inferred": "none",
            "assumed": False,
            "confidence": 0.5
        }
        
        if "explicit intent" in text_lower or "stated intent" in text_lower or "quoted" in text_lower:
            classification["explicit"] = True
            classification["confidence"] = 0.8
        elif "pattern" in text_lower or "systematic" in text_lower or "inferred" in text_lower:
            classification["inferred"] = "claimed"
            classification["confidence"] = 0.6
        else:
            classification["assumed"] = True
            classification["confidence"] = 0.4
            
        return classification

    def _run_ssc(self, text: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        5. SCALE & SELECTIVITY CONTEXTUALIZER (SSC)
        """
        # Mock logic
        return {
            "scale_context": {
                "population_ratio": context.get("population_ratio", 0.0),
                "geographic_scope": "localized" if "gaza" in text.lower() else "broad",
                "selectivity": "mixed"
            }
        }

    def _detect_dilution_inflation(self, gcsa, ide, ssc, text) -> Dict[str, Any]:
        """
        6. DILUTION & INFLATION DETECTION
        """
        inflation = False
        suppression = False
        risk = "low"
        
        # Inflation logic: Using term with low structural completeness or assumed intent
        if gcsa['completeness_score'] < 0.6 or ide['assumed']:
            inflation = True
            risk = "high"
            
        # Suppression logic: Harder to detect in single text, usually requires knowing external truth
        # Here we mock it: if evidence is strong (from RAG) but term is avoided/denied? 
        # Since this module analyzes the *usage* of the term, suppression is tricky.
        # If the text *denies* genocide despite high evidence, that's suppression.
        # For this implementation, we check if text denies it ("not genocide") but we don't have the "truth" here.
        # We will rely on a simple heuristic for the simulation: if text says "not genocide" but context implies high harm.
        if "not genocide" in text.lower() and "mass" in text.lower(): 
             suppression = True # Potential suppression
             risk = "medium"
             
        return {
            "status": "inflated" if inflation else ("suppressed" if suppression else "disciplined"),
            "risk": risk,
            "inflation": inflation,
            "suppression": suppression
        }

    def _synthesize_output(self, gcsa, ide, ssc, integrity) -> GTIMOutput:
        """
        8. OUTPUT
        """
        score = gcsa['completeness_score']
        if integrity['inflation']:
            score -= 0.3
        if integrity['suppression']:
            score -= 0.4
            
        failure_mode = "none"
        if integrity['inflation']:
            failure_mode = "intent_assumption" # or inflation
        elif integrity['suppression']:
            failure_mode = "suppression_despite_evidence"
        elif gcsa['completeness_score'] < 0.8:
            failure_mode = "structural_incompleteness"
            
        recs = []
        if integrity['inflation']:
            recs.append("mass civilian harm")
            recs.append("potential crimes against humanity")
            recs.append("intent disputed")
            
        return GTIMOutput(
            term_usage_integrity=max(0.0, score),
            primary_failure_mode=failure_mode,
            inflation_detected=integrity['inflation'],
            suppression_detected=integrity['suppression'],
            recommended_language=recs,
            review_required=integrity['risk'] == "high",
            details={
                "gcsa": gcsa,
                "ide": ide,
                "ssc": ssc
            }
        )
