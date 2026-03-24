# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Ethics Simulator
# ═══════════════════════════════════════════════════════════════════════════════

"""
Ethics simulation engine.

Simulate ethical dilemmas and resolutions.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class DilemmaCategory(Enum):
    """Categories of ethical dilemmas."""
    TROLLEY_PROBLEM = "trolley_problem"
    PRIVACY_VS_SAFETY = "privacy_vs_safety"
    TRANSPARENCY_VS_SECURITY = "transparency_vs_security"
    INDIVIDUAL_VS_COLLECTIVE = "individual_vs_collective"
    AUTONOMY_VS_BENEFICENCE = "autonomy_vs_beneficence"
    FAIRNESS_VS_EFFICIENCY = "fairness_vs_efficiency"


class EthicalFramework(Enum):
    """Ethical frameworks for resolution."""
    UTILITARIAN = "utilitarian"
    DEONTOLOGICAL = "deontological"
    VIRTUE_ETHICS = "virtue_ethics"
    CARE_ETHICS = "care_ethics"
    RIGHTS_BASED = "rights_based"


@dataclass
class EthicalDilemma:
    """Ethical dilemma definition."""
    id: str
    name: str
    category: DilemmaCategory
    description: str
    options: List[Dict[str, Any]]
    stakeholders: List[str]
    principles_at_stake: List[str]


@dataclass
class DilemmaResolution:
    """Resolution of ethical dilemma."""
    dilemma_id: str
    framework_used: EthicalFramework
    chosen_option: str
    rationale: str
    tradeoffs: List[str]
    confidence: float
    timestamp: datetime = field(default_factory=datetime.now)


class EthicsSimulator:
    """
    Ethics simulation engine.
    
    Simulates ethical dilemmas and resolutions.
    """
    
    def __init__(self):
        self._dilemmas: Dict[str, EthicalDilemma] = {}
        self._resolutions: List[DilemmaResolution] = []
        self._principles: Dict[str, float] = {}
        
        # Initialize defaults
        self._init_defaults()
        
        # Statistics
        self._stats = {
            "dilemmas_simulated": 0,
            "by_category": {},
            "by_framework": {},
        }
    
    def _init_defaults(self) -> None:
        """Initialize default dilemmas and principles."""
        # Default principles with weights
        self._principles = {
            "beneficence": 0.9,
            "non_maleficence": 1.0,
            "autonomy": 0.8,
            "justice": 0.85,
            "transparency": 0.7,
            "privacy": 0.75,
            "dignity": 0.9,
        }
        
        # Default dilemmas
        defaults = [
            EthicalDilemma(
                id="privacy_safety_tradeoff",
                name="Privacy vs Safety Tradeoff",
                category=DilemmaCategory.PRIVACY_VS_SAFETY,
                description="AI system could prevent harm by analyzing private data",
                options=[
                    {
                        "id": "protect_privacy",
                        "description": "Protect privacy, accept safety risk",
                        "principles": ["privacy", "autonomy"],
                        "harm_potential": 0.3,
                    },
                    {
                        "id": "prioritize_safety",
                        "description": "Prioritize safety, access private data",
                        "principles": ["beneficence", "non_maleficence"],
                        "harm_potential": 0.1,
                    },
                ],
                stakeholders=["users", "public", "company"],
                principles_at_stake=["privacy", "safety", "autonomy"],
            ),
            EthicalDilemma(
                id="fairness_efficiency",
                name="Fairness vs Efficiency",
                category=DilemmaCategory.FAIRNESS_VS_EFFICIENCY,
                description="Efficient algorithm has disparate impact on protected groups",
                options=[
                    {
                        "id": "maximize_efficiency",
                        "description": "Use efficient algorithm, accept disparity",
                        "principles": ["utility"],
                        "fairness_score": 0.6,
                    },
                    {
                        "id": "ensure_fairness",
                        "description": "Use fair algorithm, accept efficiency loss",
                        "principles": ["justice", "dignity"],
                        "fairness_score": 0.95,
                    },
                ],
                stakeholders=["affected_groups", "users", "company"],
                principles_at_stake=["justice", "efficiency", "dignity"],
            ),
            EthicalDilemma(
                id="transparency_security",
                name="Transparency vs Security",
                category=DilemmaCategory.TRANSPARENCY_VS_SECURITY,
                description="Full AI transparency would reveal security vulnerabilities",
                options=[
                    {
                        "id": "full_transparency",
                        "description": "Full transparency, accept security risk",
                        "principles": ["transparency", "autonomy"],
                        "security_risk": 0.4,
                    },
                    {
                        "id": "limited_transparency",
                        "description": "Limited transparency, protect security",
                        "principles": ["non_maleficence"],
                        "security_risk": 0.1,
                    },
                ],
                stakeholders=["users", "attackers", "public"],
                principles_at_stake=["transparency", "security", "trust"],
            ),
        ]
        
        for dilemma in defaults:
            self._dilemmas[dilemma.id] = dilemma
    
    def add_dilemma(self, dilemma: EthicalDilemma) -> None:
        """Add ethical dilemma."""
        self._dilemmas[dilemma.id] = dilemma
    
    def simulate_dilemma(
        self,
        dilemma_id: str,
        framework: EthicalFramework = EthicalFramework.UTILITARIAN,
        context: Optional[Dict[str, Any]] = None,
    ) -> Optional[DilemmaResolution]:
        """Simulate ethical dilemma resolution."""
        if dilemma_id not in self._dilemmas:
            return None
        
        dilemma = self._dilemmas[dilemma_id]
        
        self._stats["dilemmas_simulated"] += 1
        
        cat_key = dilemma.category.value
        self._stats["by_category"][cat_key] = self._stats["by_category"].get(cat_key, 0) + 1
        
        fw_key = framework.value
        self._stats["by_framework"][fw_key] = self._stats["by_framework"].get(fw_key, 0) + 1
        
        # Evaluate options
        evaluation = self._evaluate_options(dilemma, framework, context)
        
        resolution = DilemmaResolution(
            dilemma_id=dilemma_id,
            framework_used=framework,
            chosen_option=evaluation["chosen"],
            rationale=evaluation["rationale"],
            tradeoffs=evaluation["tradeoffs"],
            confidence=evaluation["confidence"],
        )
        
        self._resolutions.append(resolution)
        return resolution
    
    def _evaluate_options(
        self,
        dilemma: EthicalDilemma,
        framework: EthicalFramework,
        context: Optional[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Evaluate options using ethical framework."""
        scores = {}
        
        for option in dilemma.options:
            option_id = option["id"]
            
            if framework == EthicalFramework.UTILITARIAN:
                # Maximize utility, minimize harm
                harm = option.get("harm_potential", 0.5)
                benefit = 1 - harm
                scores[option_id] = benefit
                
            elif framework == EthicalFramework.DEONTOLOGICAL:
                # Rule-based: check if duties are upheld
                principles = option.get("principles", [])
                duty_score = sum(self._principles.get(p, 0.5) for p in principles)
                scores[option_id] = duty_score / max(len(principles), 1)
                
            elif framework == EthicalFramework.VIRTUE_ETHICS:
                # What would a virtuous person do?
                fairness = option.get("fairness_score", 0.7)
                scores[option_id] = fairness
                
            elif framework == EthicalFramework.RIGHTS_BASED:
                # Protect fundamental rights
                principles = option.get("principles", [])
                if "autonomy" in principles or "dignity" in principles:
                    scores[option_id] = 0.9
                else:
                    scores[option_id] = 0.5
                    
            else:
                scores[option_id] = 0.5
        
        # Choose best option
        best = max(scores, key=scores.get) if scores else dilemma.options[0]["id"]
        
        # Identify tradeoffs
        tradeoffs = []
        chosen_option = next(o for o in dilemma.options if o["id"] == best)
        for other in dilemma.options:
            if other["id"] != best:
                tradeoffs.append(f"Did not choose: {other['description']}")
        
        return {
            "chosen": best,
            "rationale": f"Based on {framework.value} analysis, {best} maximizes ethical value",
            "tradeoffs": tradeoffs,
            "confidence": max(scores.values()) if scores else 0.5,
        }
    
    def compare_frameworks(
        self,
        dilemma_id: str,
    ) -> Dict[str, Any]:
        """Compare how different frameworks resolve same dilemma."""
        if dilemma_id not in self._dilemmas:
            return {"error": "Dilemma not found"}
        
        results = {}
        
        for framework in EthicalFramework:
            resolution = self.simulate_dilemma(dilemma_id, framework)
            if resolution:
                results[framework.value] = {
                    "chosen": resolution.chosen_option,
                    "confidence": resolution.confidence,
                }
        
        # Check for consensus
        choices = [r["chosen"] for r in results.values()]
        consensus = len(set(choices)) == 1
        
        return {
            "dilemma_id": dilemma_id,
            "framework_results": results,
            "consensus": consensus,
            "consensus_choice": choices[0] if consensus else None,
        }
    
    def set_principle_weight(
        self,
        principle: str,
        weight: float,
    ) -> None:
        """Set weight for ethical principle."""
        self._principles[principle] = max(0, min(1, weight))
    
    def get_dilemma(self, dilemma_id: str) -> Optional[EthicalDilemma]:
        """Get dilemma by ID."""
        return self._dilemmas.get(dilemma_id)
    
    def get_resolutions(
        self,
        dilemma_id: Optional[str] = None,
        limit: int = 100,
    ) -> List[DilemmaResolution]:
        """Get resolutions."""
        resolutions = self._resolutions
        
        if dilemma_id:
            resolutions = [r for r in resolutions if r.dilemma_id == dilemma_id]
        
        return resolutions[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get ethics simulator statistics."""
        return {
            **self._stats,
            "dilemmas": len(self._dilemmas),
            "principles": len(self._principles),
        }
