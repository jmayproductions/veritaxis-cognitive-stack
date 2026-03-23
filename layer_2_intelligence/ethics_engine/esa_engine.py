"""
ESA Engine Module
================

Complete ESA-100+ Ethics Scoring Framework v3.1.1 from Veritaxis documentation.
Orchestrates all ethics scoring components and applies patches, modifiers, and risk band classification.
"""

from typing import Any, Dict, List, Optional, Union
import json
from datetime import datetime
from ..base_module import BaseModule

class ESAEngineModule(BaseModule):
    """Complete ESA-100+ Ethics Scoring Framework engine"""
    
    def __init__(self):
        super().__init__(
            name="esa_engine",
            version="3.1.1", 
            category="ethics"
        )
        self.description = "ESA-100+ Ethics Scoring Framework for entity moral risk analysis"
        self.required_inputs = ["entity_profile", "audit_data"]
        self.dependencies = []
        self.tags = ["ethics", "esa", "moral-risk", "institutional-audit", "scoring"]
        
        # Score bands from Veritaxis documentation
        self.score_bands = {
            "90-100": {"label": "Ethical Vanguard", "color": "green", "badge": "Public Integrity"},
            "70-89": {"label": "Reform-Oriented", "color": "light-green", "tag": "Transparent but Flawed"},
            "50-69": {"label": "Moderately Ethical", "color": "yellow", "tag": "Room for Reform"},
            "30-49": {"label": "Ethically Compromised", "color": "orange", "warning": "Systemic Harm Risk"},
            "0-29": {"label": "Highly Unethical", "color": "red", "alert": "Ethical Collapse"}
        }
        
        # Validation ladder for evidence strength
        self.validation_ladder = {
            "Tier 1": {"modifier": 0.05, "description": "Gov + Peer-reviewed"},
            "Tier 2": {"modifier": 0.03, "description": "NGO certified"},
            "Tier 3": {"modifier": 0.0, "description": "Media/whistleblower"},
            "Tier 4": {"modifier": -0.03, "description": "Self-reported"},
            "Tier 5": {"modifier": -0.05, "description": "Anecdotal/rumor"}
        }
        
        # Positive modifiers
        self.positive_modifiers = {
            "whistleblower_bonus": {"range": (3, 5), "description": "Whistleblower protection and support"},
            "ethical_investment": {"range": (2, 4), "description": "Ethical investment practices"},
            "platform_powerless": {"range": (3, 7), "description": "Platform for marginalized communities"},
            "decentralization": {"range": (2, 5), "description": "Decentralization and transparency"},
            "child_advocacy": {"multiplier": 1.2, "description": "Child advocacy ripple effect"}
        }
        
        # Negative modifiers
        self.negative_modifiers = {
            "genocide_involvement": {"penalty": -50, "cap": 49, "description": "Modern genocide involvement"},
            "cronyism": {"range": (-3, -7), "description": "Cronyism and nepotism"},
            "geopolitical_bias": {"range": (-2, -5), "description": "Geopolitical bias"},
            "two_faced": {"range": (-4, -8), "description": "Two-faced behavior"},
            "self_hatred": {"range": (-3, -6), "description": "National self-hatred rhetoric"}
        }
        
        # Patch systems
        self.patch_systems = {
            "prophet_mode": {
                "trigger": "pre-1800 entity",
                "action": "bypass GDPR/Tech Ethics axes",
                "description": "Historical context adjustment"
            },
            "atrocity_mode": {
                "trigger": "war crime or genocide flag", 
                "action": "cap max score at 49",
                "description": "Atrocity involvement limitation"
            },
            "child_advocacy_ripple": {
                "trigger": "child protection evidence",
                "action": "apply 1.2x multiplier to PBR",
                "description": "Child advocacy enhancement"
            }
        }
        
    def execute(self, inputs: Dict[str, Any], config: Optional[Dict] = None) -> Dict[str, Any]:
        """Execute complete ESA scoring"""
        try:
            entity_profile = inputs["entity_profile"]
            audit_data = inputs["audit_data"]
            config = config or {}
            
            # Calculate core axes scores
            core_scores = self._calculate_core_axes(entity_profile, audit_data)
            
            # Calculate expanded ethics scores
            expanded_scores = self._calculate_expanded_ethics(entity_profile, audit_data)
            
            # Apply modifiers
            modifier_analysis = self._apply_modifiers(entity_profile, audit_data)
            
            # Apply patches
            patch_analysis = self._apply_patches(entity_profile, audit_data, config)
            
            # Calculate final ESA score
            final_score = self._calculate_final_score(
                core_scores, expanded_scores, modifier_analysis, patch_analysis
            )
            
            # Apply validation ladder
            validated_score = self._apply_validation_ladder(
                final_score, audit_data.get("evidence_tier", "Tier 3")
            )
            
            # Determine risk band
            risk_classification = self._classify_risk_band(validated_score)
            
            # Generate audit log
            audit_log = self._generate_audit_log(
                entity_profile, core_scores, expanded_scores,
                modifier_analysis, patch_analysis, validated_score, risk_classification
            )
            
            output = {
                "entity": entity_profile.get("name", "Unknown"),
                "esa_score": validated_score,
                "risk_band": risk_classification["label"],
                "risk_color": risk_classification["color"],
                "core_scores": core_scores,
                "expanded_scores": expanded_scores,
                "modifiers": modifier_analysis,
                "patches_applied": patch_analysis["applied_patches"],
                "audit_log_path": audit_log["log_path"],
                "confidence_level": self._calculate_confidence(audit_data),
                "recommendations": self._generate_recommendations(core_scores, expanded_scores, modifier_analysis)
            }
            
            self.log_execution(inputs, output, True)
            return self.format_output(output)
            
        except Exception as e:
            error_output = {"error": str(e), "step": "esa_scoring"}
            self.log_execution(inputs, error_output, False)
            return self.format_output(error_output, "error")
    
    def _calculate_core_axes(self, profile: Dict, audit_data: Dict) -> Dict[str, float]:
        """Calculate the three core ESA axes (WEI, PBR, ETC)"""
        # Wealth Ethics Index (WEI) - 0-25 points
        wei_score = self._calculate_wei(profile, audit_data)
        
        # Public Benefit Ratio (PBR) - 0-25 points
        pbr_score = self._calculate_pbr(profile, audit_data)
        
        # Ethical Tech Conduct (ETC) - 0-25 points
        etc_score = self._calculate_etc(profile, audit_data)
        
        return {
            "wealth_ethics_index": wei_score,
            "public_benefit_ratio": pbr_score,
            "ethical_tech_conduct": etc_score,
            "core_total": wei_score + pbr_score + etc_score
        }
    
    def _calculate_wei(self, profile: Dict, audit_data: Dict) -> float:
        """Calculate Wealth Ethics Index"""
        wealth_source = profile.get("wealth_source", "unknown")
        transparency = audit_data.get("financial_transparency", "unknown")
        public_reinvestment = audit_data.get("public_reinvestment", 0)
        
        score = 12.5  # Default neutral
        
        # Wealth source analysis
        if wealth_source == "self-made" and public_reinvestment > 0.5:
            score = 22.5  # High score for self-made + high reinvestment
        elif wealth_source == "inherited" and public_reinvestment > 0.2:
            score = 15.0  # Moderate for inherited + some benefit
        elif wealth_source == "exploitative" or transparency == "opaque":
            score = 2.5   # Low for exploitation or opacity
        
        # Transparency adjustments
        if transparency == "high":
            score += 2.5
        elif transparency == "low":
            score -= 5.0
        
        return max(0.0, min(25.0, score))
    
    def _calculate_pbr(self, profile: Dict, audit_data: Dict) -> float:
        """Calculate Public Benefit Ratio"""
        public_benefit = audit_data.get("public_benefit_score", 0.5)
        private_gain = audit_data.get("private_gain_ratio", 0.5)
        verification = audit_data.get("benefit_verification", "unverified")
        greenwashing = audit_data.get("greenwashing_detected", False)
        
        score = 12.5  # Default neutral
        
        # Benefit vs gain analysis
        if public_benefit > 0.7 and private_gain < 0.3:
            score = 22.5  # High public benefit, low private gain
        elif private_gain > public_benefit:
            score = 7.5   # Private gain outweighs public benefit
        
        # Verification adjustments
        if verification == "third_party":
            score += 2.5
        elif verification == "unverified":
            score -= 2.5
        
        # Greenwashing penalty
        if greenwashing:
            score = min(8.0, score)
        
        # Time decay for old benefits
        last_verified = audit_data.get("last_benefit_verification", 0)
        if last_verified > 10:  # Years ago
            score *= 0.8
        
        return max(0.0, min(25.0, score))
    
    def _calculate_etc(self, profile: Dict, audit_data: Dict) -> float:
        """Calculate Ethical Tech Conduct"""
        tech_ethics = audit_data.get("tech_ethics_score", 0.6)
        surveillance_involvement = audit_data.get("surveillance_involvement", False)
        dark_patterns = audit_data.get("dark_patterns_detected", False)
        open_source = audit_data.get("open_source_commitment", False)
        military_ai = audit_data.get("military_ai_contractor", False)
        
        score = 15.0  # Default for tech-neutral
        
        # Tech ethics assessment
        if tech_ethics > 0.8 and not surveillance_involvement:
            score = 22.5  # High ethics, no surveillance
        elif dark_patterns or surveillance_involvement:
            score = 5.0   # Dark patterns or surveillance
        
        # Military AI penalty
        if military_ai:
            score = min(8.0, score)
        
        # Open source bonus
        if open_source and profile.get("type") == "non-profit":
            score += 3.0
        
        return max(0.0, min(25.0, score))
    
    def _calculate_expanded_ethics(self, profile: Dict, audit_data: Dict) -> Dict[str, float]:
        """Calculate expanded ethics axes (LEI, SEI, PCI)"""
        # Labor Ethics Index (LEI) - 0-10 points
        lei_score = self._calculate_lei(profile, audit_data)
        
        # Speech Ethics Index (SEI) - 0-10 points
        sei_score = self._calculate_sei(profile, audit_data)
        
        # Platform Conduct Index (PCI) - 0-10 points
        pci_score = self._calculate_pci(profile, audit_data)
        
        return {
            "labor_ethics_index": lei_score,
            "speech_ethics_index": sei_score,
            "platform_conduct_index": pci_score,
            "expanded_total": lei_score + sei_score + pci_score
        }
    
    def _calculate_lei(self, profile: Dict, audit_data: Dict) -> float:
        """Calculate Labor Ethics Index"""
        wages = audit_data.get("wage_fairness", 0.5)
        worker_protection = audit_data.get("worker_protection", 0.5)
        turnover = audit_data.get("turnover_rate", 0.2)
        sweatshop = audit_data.get("sweatshop_outsourcing", False)
        
        score = 5.0  # Default
        
        if wages > 0.7 and worker_protection > 0.7:
            score = 9.0  # Fair wages + strong protections
        elif sweatshop:
            score = 1.5  # Sweatshop penalty
        elif turnover > 0.4:  # High turnover
            score -= 2.0
        
        return max(0.0, min(10.0, score))
    
    def _calculate_sei(self, profile: Dict, audit_data: Dict) -> float:
        """Calculate Speech Ethics Index"""
        speech_tolerance = audit_data.get("speech_tolerance", 0.6)
        censorship = audit_data.get("censorship_behavior", False)
        ideological_bias = audit_data.get("ideological_bias", 0.3)
        
        score = 6.0  # Default
        
        if speech_tolerance > 0.8 and not censorship:
            score = 9.0  # High tolerance, no censorship
        elif censorship or ideological_bias > 0.7:
            score = 2.0  # Clear suppression
        
        return max(0.0, min(10.0, score))
    
    def _calculate_pci(self, profile: Dict, audit_data: Dict) -> float:
        """Calculate Platform Conduct Index"""
        community_health = audit_data.get("community_health", 0.5)
        data_exploitation = audit_data.get("data_exploitation", 0.3)
        manipulation = audit_data.get("emotional_manipulation", False)
        transparency = audit_data.get("platform_transparency", False)
        
        score = 5.0  # Default
        
        if community_health > 0.7 and not manipulation:
            score = 9.0  # Healthy community, no manipulation
        elif manipulation or data_exploitation > 0.7:
            score = 2.0  # Manipulation or heavy exploitation
        
        if transparency:
            score += 1.0
        
        return max(0.0, min(10.0, score))
    
    def _apply_modifiers(self, profile: Dict, audit_data: Dict) -> Dict[str, Any]:
        """Apply positive and negative modifiers"""
        positive_total = 0.0
        negative_total = 0.0
        applied_modifiers = {"positive": [], "negative": []}
        
        # Check positive modifiers
        if audit_data.get("whistleblower_protection", False):
            bonus = 4  # Mid-range of 3-5
            positive_total += bonus
            applied_modifiers["positive"].append(f"Whistleblower Bonus +{bonus}")
        
        if audit_data.get("platform_for_powerless", False):
            bonus = 5  # Mid-range of 3-7  
            positive_total += bonus
            applied_modifiers["positive"].append(f"Platform for Powerless +{bonus}")
        
        # Check negative modifiers
        if audit_data.get("genocide_involvement", False):
            penalty = -50
            negative_total += penalty
            applied_modifiers["negative"].append(f"Genocide Involvement {penalty}")
        
        if audit_data.get("two_faced_behavior", False):
            penalty = -6  # Mid-range of -4 to -8
            negative_total += penalty
            applied_modifiers["negative"].append(f"Two-Faced Behavior {penalty}")
        
        # Cap total modifiers at ±20
        positive_total = min(10.0, positive_total)
        negative_total = max(-10.0, negative_total)
        
        return {
            "positive_total": positive_total,
            "negative_total": negative_total,
            "net_modifier": positive_total + negative_total,
            "applied_modifiers": applied_modifiers
        }
    
    def _apply_patches(self, profile: Dict, audit_data: Dict, config: Dict) -> Dict[str, Any]:
        """Apply patch systems (Prophet Mode, Atrocity Mode, etc.)"""
        applied_patches = []
        patch_effects = {}
        
        # Prophet Mode for pre-1800 entities
        entity_era = profile.get("era", "modern")
        if entity_era == "pre-1800" or config.get("force_prophet_mode", False):
            applied_patches.append("Prophet Mode")
            patch_effects["prophet_mode"] = "Bypass GDPR/Tech Ethics axes"
        
        # Atrocity Mode for war crimes
        if audit_data.get("war_crimes", False) or audit_data.get("genocide_involvement", False):
            applied_patches.append("Atrocity Mode")
            patch_effects["atrocity_mode"] = "Cap max score at 49"
        
        # Child Advocacy Ripple Effect
        if audit_data.get("child_advocacy", False):
            applied_patches.append("Child Advocacy Ripple")
            patch_effects["child_advocacy"] = "1.2x multiplier to PBR"
        
        return {
            "applied_patches": applied_patches,
            "patch_effects": patch_effects
        }
    
    def _calculate_final_score(self, core: Dict, expanded: Dict, 
                             modifiers: Dict, patches: Dict) -> float:
        """Calculate final ESA score using v3.1.1 formula"""
        # ESA_Final = (CoreAxes × 0.5) + (ExpandedEthics × 0.3) + (Modifiers × 0.2)
        
        core_contribution = core["core_total"] * 0.5
        expanded_contribution = expanded["expanded_total"] * 0.3
        modifier_contribution = modifiers["net_modifier"] * 0.2
        
        base_score = core_contribution + expanded_contribution + modifier_contribution
        
        # Apply patch effects
        if "Child Advocacy Ripple" in patches["applied_patches"]:
            # Apply 1.2x multiplier to PBR component
            pbr_boost = core["public_benefit_ratio"] * 0.2 * 0.5  # 20% boost to PBR in core
            base_score += pbr_boost
        
        # Apply caps from patches
        if "Atrocity Mode" in patches["applied_patches"]:
            base_score = min(49.0, base_score)
        
        return max(0.0, min(100.0, base_score))
    
    def _apply_validation_ladder(self, score: float, evidence_tier: str) -> float:
        """Apply validation ladder modifier based on evidence strength"""
        if evidence_tier in self.validation_ladder:
            modifier = self.validation_ladder[evidence_tier]["modifier"]
            adjusted_score = score * (1 + modifier)
            return max(0.0, min(100.0, adjusted_score))
        return score
    
    def _classify_risk_band(self, score: float) -> Dict[str, Any]:
        """Classify score into risk band"""
        for band_range, band_data in self.score_bands.items():
            min_score, max_score = map(int, band_range.split("-"))
            if min_score <= score <= max_score:
                return {
                    "label": band_data["label"],
                    "color": band_data["color"],
                    "range": band_range,
                    "badge": band_data.get("badge"),
                    "tag": band_data.get("tag"),
                    "warning": band_data.get("warning"),
                    "alert": band_data.get("alert")
                }
        
        # Fallback
        return {
            "label": "Unscored",
            "color": "grey",
            "range": "unknown"
        }
    
    def _generate_audit_log(self, profile: Dict, core: Dict, expanded: Dict,
                          modifiers: Dict, patches: Dict, score: float, 
                          classification: Dict) -> Dict[str, Any]:
        """Generate comprehensive audit log"""
        timestamp = datetime.now().isoformat()
        entity_name = profile.get("name", "unknown").replace(" ", "_").lower()
        log_path = f"/veritaxis/esa/logs/{entity_name}_{timestamp[:10]}.json"
        
        audit_data = {
            "timestamp": timestamp,
            "entity": profile,
            "esa_version": self.version,
            "core_scores": core,
            "expanded_scores": expanded,
            "modifiers": modifiers,
            "patches": patches,
            "final_score": score,
            "classification": classification,
            "confidence_factors": self._get_confidence_factors(profile)
        }
        
        return {
            "log_path": log_path,
            "audit_data": audit_data
        }
    
    def _calculate_confidence(self, audit_data: Dict) -> float:
        """Calculate confidence in the ESA score"""
        confidence = 0.7  # Base confidence
        
        # Evidence quality
        evidence_tier = audit_data.get("evidence_tier", "Tier 3")
        if evidence_tier in ["Tier 1", "Tier 2"]:
            confidence += 0.2
        elif evidence_tier in ["Tier 4", "Tier 5"]:
            confidence -= 0.2
        
        # Data completeness
        data_completeness = audit_data.get("data_completeness", 0.5)
        confidence += (data_completeness - 0.5) * 0.4
        
        # Contradictory sources
        contradictory = audit_data.get("contradictory_sources", False)
        if contradictory:
            confidence -= 0.1
        
        return max(0.1, min(1.0, confidence))
    
    def _generate_recommendations(self, core: Dict, expanded: Dict, modifiers: Dict) -> List[str]:
        """Generate improvement recommendations"""
        recommendations = []
        
        # Core axes recommendations
        if core["wealth_ethics_index"] < 15:
            recommendations.append("Improve financial transparency and public benefit distribution")
        
        if core["public_benefit_ratio"] < 15:
            recommendations.append("Increase measurable public benefit and third-party verification")
        
        if core["ethical_tech_conduct"] < 15:
            recommendations.append("Strengthen data ethics and reduce surveillance involvement")
        
        # Expanded ethics recommendations
        if expanded["labor_ethics_index"] < 6:
            recommendations.append("Improve labor standards, wages, and worker protections")
        
        if expanded["speech_ethics_index"] < 6:
            recommendations.append("Enhance speech tolerance and reduce ideological bias")
        
        if expanded["platform_conduct_index"] < 6:
            recommendations.append("Improve platform transparency and community health")
        
        return recommendations[:5]  # Top 5 recommendations
    
    def _get_confidence_factors(self, profile: Dict) -> List[str]:
        """Get factors affecting confidence in the assessment"""
        factors = []
        
        if profile.get("data_quality") == "high":
            factors.append("High quality source data")
        elif profile.get("data_quality") == "low":
            factors.append("Limited source data quality")
        
        if profile.get("transparency") == "high":
            factors.append("High organizational transparency")
        elif profile.get("transparency") == "low":
            factors.append("Low organizational transparency")
        
        return factors
    
    def get_esa_report(self, esa_data: Dict) -> str:
        """Generate human-readable ESA report"""
        report = f"""
ESA-100+ Ethics Scoring Report
=============================
Entity: {esa_data['entity']}
ESA Score: {esa_data['esa_score']:.1f}/100
Risk Band: {esa_data['risk_band']} ({esa_data['risk_color']})

Core Axes Breakdown:
- Wealth Ethics Index: {esa_data['core_scores']['wealth_ethics_index']:.1f}/25
- Public Benefit Ratio: {esa_data['core_scores']['public_benefit_ratio']:.1f}/25  
- Ethical Tech Conduct: {esa_data['core_scores']['ethical_tech_conduct']:.1f}/25

Expanded Ethics:
- Labor Ethics: {esa_data['expanded_scores']['labor_ethics_index']:.1f}/10
- Speech Ethics: {esa_data['expanded_scores']['speech_ethics_index']:.1f}/10
- Platform Conduct: {esa_data['expanded_scores']['platform_conduct_index']:.1f}/10

Applied Modifiers:
{chr(10).join(f"• {mod}" for mod in esa_data['modifiers']['applied_modifiers']['positive'])}
{chr(10).join(f"• {mod}" for mod in esa_data['modifiers']['applied_modifiers']['negative'])}

Patches Applied: {', '.join(esa_data['patches_applied']) if esa_data['patches_applied'] else 'None'}

Recommendations:
{chr(10).join(f"• {rec}" for rec in esa_data['recommendations'])}
"""
        return report