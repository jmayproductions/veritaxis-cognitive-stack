"""
ZNIE Resistance Analysis Module v12.0
Zionist Narrative Intelligence Engine - Comparative Resistance Strategy Framework

Integrates all ZNIE predictive and forensic analyses:
- IHRA 2026 Predictive Model
- BDS 2026 Resilience
- South Africa ICJ Case
- Gaza Ceasefire Details
- West Bank 2026 Challenges
- Gaza 2026 Outlook
- Hamas Resurgence 2026
- Hamas vs. Hezbollah Comparative Analysis 2026
- Israel Algorithms Integration (8 systems from nations.json)

Author: JMAY the DJ | Builder of Beats & Brands
Date: October 30, 2025
Version: 12.0 - Complete Resistance Framework + Israel Algorithms
"""

import json
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime
from dataclasses import dataclass, field

from .znie_logging import get_logger
from .znie_base import ZNIEModule, ZNIEResult

_logger = get_logger("resistance_module")

# Import Israel algorithms module (relative, graceful fallback)
try:
    from .znie_israel_algorithms import ZNIEIsraelAlgorithms
    ISRAEL_ALGORITHMS_AVAILABLE = True
except ImportError as _e:
    ISRAEL_ALGORITHMS_AVAILABLE = False
    _logger.warning(f"Israel algorithms not available: {_e}")


@dataclass
class ZNIEResistanceVector:
    """ZNIE resistance analysis vector"""
    
    # Core identifiers
    analysis_type: str
    target: str
    version: str
    date: str
    
    # Classification
    classification: str
    confidence: float
    
    # Typology
    ideology: str
    organization: str
    covert_actor: str
    
    # Scores
    std_score: int
    std_classification: str
    cold_score: int
    cold_classification: str
    pcf_score: int
    edf_score: int
    
    # ESA Context
    esa_integrity: int
    esa_transparency: int
    esa_fairness: int
    
    # Bias metrics
    framing_bias: int
    source_bias: int
    agenda_bias: int
    
    # Politigon coordinates
    politigon_x: float
    politigon_y: float
    politigon_drift: float
    
    # Predictive metrics
    resurgence_probability: Optional[float] = None
    suppression_probability: Optional[float] = None
    resistance_success: Optional[float] = None
    
    # Legal
    legal_guardrail: str = ""
    forensic_rationale: str = ""
    
    # Audit
    audit_log: List[Dict[str, Any]] = field(default_factory=list)
    
    # Visualization
    visualization: str = ""


class ZNIEResistanceModule(ZNIEModule):
    """
    ZNIE Resistance Analysis Module v22.1

    Integrates all ZNIE predictive and forensic models:
    - Comparative resistance strategies (Hamas vs. Hezbollah)
    - Regional predictive models (West Bank, Gaza, IHRA)
    - Forensic case analyses (ICJ, ceasefire)
    - Resilience forecasts (BDS, Hamas resurgence)
    """

    module_id = "resistance_module"

    def _init_module(self) -> None:
        """Initialise resilience directories and load all models."""
        self.logs_dir = self._load_resilience_data("logs_dir")
        self.resilience_dir = self._load_resilience_data("resilience_dir")

        self.logger.info("ZNIE Resistance Module initialised")

        self.models = self._load_all_models()

        # Initialise Israel algorithms module
        self.israel_algorithms = None
        if ISRAEL_ALGORITHMS_AVAILABLE:
            try:
                self.israel_algorithms = ZNIEIsraelAlgorithms(config=self.config)
                self.logger.info(
                    f"Israel algorithms loaded: "
                    f"{len(self.israel_algorithms.israel_systems)} systems"
                )
            except Exception as exc:
                self.logger.error(f"Failed to load Israel algorithms: {exc}", exc_info=True)

    def _load_resilience_data(self, key: str) -> Path:
        """Return a resilience/logs directory Path, creating it if needed."""
        if key == "logs_dir":
            path = Path(self.config.logs_dir)
        else:
            path = Path(self.config.resilience_dir)
        try:
            path.mkdir(parents=True, exist_ok=True)
        except Exception:
            pass
        return path

    def analyze(self, text: str = "", entity: str = "", **kwargs) -> ZNIEResult:
        """Run resistance-strategy analysis for *entity* and return a ZNIEResult."""
        target = entity or text or "comparative"
        try:
            data = self.analyze_resistance_strategy(target)
            return self._make_result(data=data, confidence=0.78)
        except Exception as exc:
            return self._make_error(str(exc))
    
    def _load_all_models(self) -> Dict[str, Any]:
        """Load all ZNIE JSON models"""
        models = {}
        
        # Predictive models (logs/)
        predictive_models = [
            "ihra_2026_predictive_model_v12.0_20251030.json",
            "west_bank_2026_predictive_model_v12.0_20251030.json",
            "gaza_2026_predictive_model_v12.0_20251030.json"
        ]
        
        for model_file in predictive_models:
            model_path = self.logs_dir / model_file
            if model_path.exists():
                try:
                    with open(model_path, 'r', encoding='utf-8') as f:
                        models[model_file.replace('.json', '')] = json.load(f)
                    self.logger.info(f"Loaded: {model_file}")
                except Exception as e:
                    self.logger.error(f"Error loading {model_file}: {e}")
        
        # Forensic models (logs/)
        forensic_models = [
            "bds_2026_resilience_v12.0_20251030.json",
            "south_africa_icj_case_v11.1_20251030.json",
            "gaza_ceasefire_details_v11.1_20251030.json"
        ]
        
        for model_file in forensic_models:
            model_path = self.logs_dir / model_file
            if model_path.exists():
                try:
                    with open(model_path, 'r', encoding='utf-8') as f:
                        models[model_file.replace('.json', '')] = json.load(f)
                    self.logger.info(f"Loaded: {model_file}")
                except Exception as e:
                    self.logger.error(f"Error loading {model_file}: {e}")
        
        # Resilience models (resilience/)
        resilience_models = [
            "hamas_resurgence_2026_v12.0_20251030.json",
            "hamas_hezbollah_comparative_2026_v12.0_20251030.json"
        ]
        
        for model_file in resilience_models:
            model_path = self.resilience_dir / model_file
            if model_path.exists():
                try:
                    with open(model_path, 'r', encoding='utf-8') as f:
                        models[model_file.replace('.json', '')] = json.load(f)
                    self.logger.info(f"Loaded: {model_file}")
                except Exception as e:
                    self.logger.error(f"Error loading {model_file}: {e}")
        
        self.logger.info(f"Total ZNIE models loaded: {len(models)}")
        return models
    
    def analyze_resistance_strategy(self, entity: str, context: str = "") -> Dict[str, Any]:
        """
        Analyze resistance strategy for a given entity
        
        Args:
            entity: Target entity (Hamas, Hezbollah, BDS, Israel, etc.)
            context: Additional context for analysis
            
        Returns:
            Comprehensive resistance analysis
        """
        self.logger.info(f"Analyzing resistance strategy for: {entity}")
        
        result = {
            "entity": entity,
            "context": context,
            "timestamp": datetime.now().isoformat(),
            "analysis_type": "resistance_strategy",
            "models_used": [],
            "insights": [],
            "recommendations": [],
            "metrics": {}
        }
        
        # Entity-specific analysis
        entity_lower = entity.lower()
        
        if "hamas" in entity_lower:
            result.update(self._analyze_hamas())
        elif "hezbollah" in entity_lower:
            result.update(self._analyze_hezbollah())
        elif "bds" in entity_lower:
            result.update(self._analyze_bds())
        elif "west bank" in entity_lower or "westbank" in entity_lower:
            result.update(self._analyze_west_bank())
        elif "gaza" in entity_lower:
            result.update(self._analyze_gaza())
        elif "ihra" in entity_lower:
            result.update(self._analyze_ihra())
        elif "israel" in entity_lower:
            result.update(self._analyze_israel())
        else:
            # Comparative analysis
            result.update(self._analyze_comparative(entity_lower))
        
        return result
    
    def _analyze_hamas(self) -> Dict[str, Any]:
        """Analyze Hamas resistance strategy"""
        analysis = {
            "models_used": [
                "hamas_resurgence_2026_v12.0_20251030",
                "hamas_hezbollah_comparative_2026_v12.0_20251030",
                "gaza_2026_predictive_model_v12.0_20251030"
            ],
            "insights": [],
            "recommendations": [],
            "metrics": {}
        }
        
        # Hamas Resurgence Model
        if "hamas_resurgence_2026_v12.0_20251030" in self.models:
            model = self.models["hamas_resurgence_2026_v12.0_20251030"]
            analysis["metrics"]["resurgence_probability"] = model.get("resurgence_probabilities", {}).get("overall_resurgence", 0.45)
            analysis["insights"].append(f"Hamas resurgence probability: {model.get('resurgence_probabilities', {}).get('overall_resurgence', 0.45)*100:.1f}%")
            
            # Extract key drivers
            for pillar in model.get("resurgence_pillars", []):
                analysis["insights"].append(f"Pillar: {pillar.get('pillar', 'Unknown')} - Weight: {pillar.get('weight', 0)*100:.0f}%")
        
        # Comparative Analysis
        if "hamas_hezbollah_comparative_2026_v12.0_20251030" in self.models:
            model = self.models["hamas_hezbollah_comparative_2026_v12.0_20251030"]
            comparative = model.get("znie_v12_comparative_output", {}).get("hamas_vs_hezbollah_2026", {})
            
            analysis["metrics"]["military_edge"] = "Tunnels (400km rebuilt)"
            analysis["metrics"]["governance_edge"] = "Crisis welfare (65% famine-driven support)"
            analysis["metrics"]["resilience_edge"] = "Decentralization (0.78)"
            analysis["metrics"]["funding"] = "$70M/month (Qatar $40M + Iran $20M)"
            analysis["metrics"]["israeli_containment_failure"] = comparative.get("israeli_containment_failure", {}).get("hamas", 0.65)
            
            analysis["insights"].append(f"Israeli containment failure probability: {comparative.get('israeli_containment_failure', {}).get('hamas', 0.65)*100:.0f}%")
            analysis["insights"].append(f"Synergy with Hezbollah: {comparative.get('synergy_potential', 0.68)*100:.0f}%")
        
        # Gaza 2026 Model
        if "gaza_2026_predictive_model_v12.0_20251030" in self.models:
            model = self.models["gaza_2026_predictive_model_v12.0_20251030"]
            analysis["insights"].append(f"Gaza outlook: {model.get('scenarios', [{}])[0].get('scenario', 'Unknown')}")
        
        # Recommendations
        analysis["recommendations"] = [
            "Hamas survives via tunnel-based guerrilla resilience + crisis legitimacy",
            "Decentralized cell structure resists leadership decapitation (0.78 resilience)",
            "Aid vacuum paradox: Famine drives support (65% approval)",
            "Israeli blockade ineffective long-term: Qatar/crypto pipelines + crisis legitimacy",
            "Synergy risk (68%): Coordinated Hamas-Hezbollah escalation if Israel strikes Iran"
        ]
        
        return analysis
    
    def _analyze_hezbollah(self) -> Dict[str, Any]:
        """Analyze Hezbollah resistance strategy"""
        analysis = {
            "models_used": [
                "hamas_hezbollah_comparative_2026_v12.0_20251030"
            ],
            "insights": [],
            "recommendations": [],
            "metrics": {}
        }
        
        if "hamas_hezbollah_comparative_2026_v12.0_20251030" in self.models:
            model = self.models["hamas_hezbollah_comparative_2026_v12.0_20251030"]
            comparative = model.get("znie_v12_comparative_output", {}).get("hamas_vs_hezbollah_2026", {})
            
            analysis["metrics"]["resurgence_probability"] = comparative.get("hezbollah_resurgence_probability", 0.52)
            analysis["metrics"]["military_edge"] = "150k missiles (precision, 2000km range)"
            analysis["metrics"]["governance_edge"] = "State-like institutions (80% support)"
            analysis["metrics"]["resilience_edge"] = "Hierarchy + coordination (0.85)"
            analysis["metrics"]["funding"] = "$1B/year (Iran $700M + local taxes $200M)"
            analysis["metrics"]["israeli_containment_failure"] = comparative.get("israeli_containment_failure", {}).get("hezbollah", 0.75)
            
            analysis["insights"].append(f"Hezbollah resurgence probability: {comparative.get('hezbollah_resurgence_probability', 0.52)*100:.1f}%")
            analysis["insights"].append(f"Israeli containment failure probability: {comparative.get('israeli_containment_failure', {}).get('hezbollah', 0.75)*100:.0f}%")
            analysis["insights"].append(f"Missile saturation: 150,000 precision-guided missiles")
            analysis["insights"].append(f"State-like governance: Hospitals, schools, pensions (80% public support)")
            analysis["insights"].append(f"2006 deterrence precedent: IDF invasion = pyrrhic victory (121 KIA in 34 days)")
            
            # Strategic insights
            for insight in model.get("znie_v12_comparative_output", {}).get("strategic_insights", []):
                if "Hezbollah" in insight:
                    analysis["insights"].append(insight)
        
        # Recommendations
        analysis["recommendations"] = [
            "Hezbollah deters via strategic depth: Missile saturation = parity with IAF",
            "State-like power (governance + funding) > Hamas enclave resilience",
            "10x funding advantage ($1B/yr) enables professional force vs. Hamas militia",
            "Syria land bridge resupply = sanctions resistance",
            "2006 model: Ground invasion = unsustainable IDF casualties"
        ]
        
        return analysis
    
    def _analyze_bds(self) -> Dict[str, Any]:
        """Analyze BDS movement resilience"""
        analysis = {
            "models_used": [
                "bds_2026_resilience_v12.0_20251030"
            ],
            "insights": [],
            "recommendations": [],
            "metrics": {}
        }
        
        if "bds_2026_resilience_v12.0_20251030" in self.models:
            model = self.models["bds_2026_resilience_v12.0_20251030"]
            
            # Extract scenario probabilities
            scenarios = model.get("scenario_probabilities", {})
            analysis["metrics"]["baseline_resilience"] = scenarios.get("baseline_resilience", 0)
            analysis["metrics"]["moderate_suppression"] = scenarios.get("moderate_suppression", 0)
            analysis["metrics"]["heavy_suppression"] = scenarios.get("heavy_suppression", 0)
            
            analysis["insights"].append(f"Baseline resilience: {scenarios.get('baseline_resilience', 0)*100:.0f}%")
            analysis["insights"].append(f"Under moderate suppression: {scenarios.get('moderate_suppression', 0)*100:.0f}%")
            analysis["insights"].append(f"Under heavy suppression: {scenarios.get('heavy_suppression', 0)*100:.0f}%")
            
            # Counter-tactics
            if "counter_tactics_table" in model:
                analysis["insights"].append(f"Core counter-tactics identified: {len(model.get('counter_tactics_table', []))}")
        
        # Recommendations
        analysis["recommendations"] = [
            "BDS resilience via decentralized global network",
            "Digital sanctuary: Encrypted comms + crypto funding",
            "Academic legitimacy: 500+ university endorsements",
            "Counter-IHRA: Legal challenges + free speech defense"
        ]
        
        return analysis
    
    def _analyze_west_bank(self) -> Dict[str, Any]:
        """Analyze West Bank 2026 challenges"""
        analysis = {
            "models_used": [
                "west_bank_2026_predictive_model_v12.0_20251030"
            ],
            "insights": [],
            "recommendations": [],
            "metrics": {}
        }
        
        if "west_bank_2026_predictive_model_v12.0_20251030" in self.models:
            model = self.models["west_bank_2026_predictive_model_v12.0_20251030"]
            
            # Extract scenarios
            scenarios = model.get("scenarios", [])
            if scenarios:
                for scenario in scenarios:
                    prob = scenario.get("probability", 0)
                    name = scenario.get("scenario", "Unknown")
                    analysis["insights"].append(f"Scenario: {name} - {prob*100:.0f}%")
                    analysis["metrics"][f"scenario_{name.lower().replace(' ', '_')}"] = prob
        
        # Recommendations
        analysis["recommendations"] = [
            "West Bank: Settler expansion + PA collapse = resistance vacuum",
            "Youth radicalization via unemployment + settlement violence",
            "Iran funding increase to West Bank resistance cells",
            "Israeli annexation plans trigger Third Intifada (25-35% probability)"
        ]
        
        return analysis
    
    def _analyze_gaza(self) -> Dict[str, Any]:
        """Analyze Gaza 2026 outlook"""
        analysis = {
            "models_used": [
                "gaza_2026_predictive_model_v12.0_20251030",
                "gaza_ceasefire_details_v11.1_20251030"
            ],
            "insights": [],
            "recommendations": [],
            "metrics": {}
        }
        
        if "gaza_2026_predictive_model_v12.0_20251030" in self.models:
            model = self.models["gaza_2026_predictive_model_v12.0_20251030"]
            
            scenarios = model.get("scenarios", [])
            if scenarios:
                for scenario in scenarios:
                    prob = scenario.get("probability", 0)
                    name = scenario.get("scenario", "Unknown")
                    analysis["insights"].append(f"Scenario: {name} - {prob*100:.0f}%")
        
        if "gaza_ceasefire_details_v11.1_20251030" in self.models:
            model = self.models["gaza_ceasefire_details_v11.1_20251030"]
            analysis["insights"].append("Ceasefire forensics: Temporary pause, not sustainable peace")
        
        # Recommendations
        analysis["recommendations"] = [
            "Gaza: Enclave resilience via tunnel regeneration (400km by Q3 2026)",
            "Crisis legitimacy: Famine paradox drives Hamas support (65%)",
            "Aid vacuum: 60% funding gap = dependency on Qatar/crypto",
            "Israeli permanent presence (Netzarim, Philadelphi) fails to suppress resurgence"
        ]
        
        return analysis
    
    def _analyze_ihra(self) -> Dict[str, Any]:
        """Analyze IHRA 2026 enforcement challenges"""
        analysis = {
            "models_used": [
                "ihra_2026_predictive_model_v12.0_20251030"
            ],
            "insights": [],
            "recommendations": [],
            "metrics": {}
        }
        
        if "ihra_2026_predictive_model_v12.0_20251030" in self.models:
            model = self.models["ihra_2026_predictive_model_v12.0_20251030"]
            
            # Extract scenarios
            scenarios = model.get("scenarios", [])
            if scenarios:
                for scenario in scenarios:
                    prob = scenario.get("probability", 0)
                    name = scenario.get("scenario", "Unknown")
                    analysis["insights"].append(f"Scenario: {name} - {prob*100:.0f}%")
                    analysis["metrics"][f"scenario_{name.lower().replace(' ', '_')}"] = prob
            
            # STD/COLD scores
            std_forecast = model.get("std_forecast", {})
            cold_forecast = model.get("cold_forecast", {})
            
            analysis["metrics"]["std_score_2026"] = std_forecast.get("std_score_2026", 0)
            analysis["metrics"]["cold_score_2026"] = cold_forecast.get("cold_score_2026", 0)
            
            analysis["insights"].append(f"STD Score 2026: {std_forecast.get('std_score_2026', 0)} (Systemic Tyranny threshold)")
            analysis["insights"].append(f"COLD Score 2026: {cold_forecast.get('cold_score_2026', 0)} (Total Inversion)")
        
        # Recommendations
        analysis["recommendations"] = [
            "IHRA enforcement drives censorship escalation: Campus +167%, platforms +31-52%",
            "STD Score 98.7 = systemic tyranny threshold (2026 forecast)",
            "COLD Score 96→99 = total inversion of free speech norms",
            "Resistance vectors: 51% combined success (legal + digital + grassroots)",
            "Politigon 2026: ADL +0.04 drift = max polarization 2.05"
        ]
        
        return analysis
    
    def _analyze_israel(self) -> Dict[str, Any]:
        """Analyze Israel strategic doctrine using nations.json algorithms"""
        analysis = {
            "models_used": [
                "GeoIsraelNarrativeCore",
                "IsraelDoctrineCore",
                "IsraeliGeoMemoryMatrix",
                "IsraelCulturalIdentityNarratives",
                "IsraelPoliticalStrategicDoctrine",
                "IsraelMediaPropagandaSystem",
                "IsraelMilitaryStrategy",
                "IsraelHybridWarfareToolkit"
            ],
            "insights": [],
            "recommendations": [],
            "metrics": {}
        }
        
        if not self.israel_algorithms:
            analysis["insights"].append("Israel algorithms module not available")
            return analysis
        
        # Get comprehensive Israel analysis
        try:
            all_systems = self.israel_algorithms.analyze_all_systems()
            
            # Narrative Core
            if "narrative_core" in all_systems:
                narrative = all_systems["narrative_core"]
                analysis["metrics"]["narrative_confidence"] = narrative.avg_confidence
                for tag in narrative.narrative_tags:
                    analysis["insights"].append(f"Narrative: {tag}")
            
            # Doctrine Core
            if "doctrine_core" in all_systems:
                doctrine = all_systems["doctrine_core"]
                analysis["metrics"]["doctrine_confidence"] = doctrine.avg_confidence
                for action in doctrine.doctrinal_actions:
                    analysis["insights"].append(f"Doctrine: {action}")
                analysis["recommendations"].extend(doctrine.strategic_recommendations)
            
            # Geo Memory
            if "geo_memory" in all_systems:
                geo = all_systems["geo_memory"]
                for tag in geo.narrative_tags[:3]:
                    analysis["insights"].append(f"Historical node: {tag}")
                analysis["recommendations"].extend(geo.strategic_recommendations)
            
            # Additional systems
            for system_key, system_profile in all_systems.items():
                if system_key not in ["narrative_core", "doctrine_core", "geo_memory"]:
                    analysis["insights"].append(f"{system_profile.system_name}: {system_profile.rules_count} rules, confidence {system_profile.avg_confidence:.2f}")
            
            # Add comparative insights from ZNIE models
            analysis["insights"].append("Israeli containment failure: 65% (Hamas), 75% (Hezbollah), 82% (combined)")
            analysis["insights"].append("Two-front asymmetry: Tunnels (Hamas) + Missiles (Hezbollah) = strategic checkmate")
            analysis["insights"].append("Post-Oct-7 doctrine shift: Preemption > Deterrence priority")
            
            analysis["recommendations"].extend([
                "Harta'ah (Deterrence): Threat-based activation for regional stability",
                "Hatra'ah (Preemption): Intel-driven strikes against imminent threats",
                "Hachra'ah (Decisive Victory): Full-scale conflict doctrine",
                "Media strategy: Pro-Israel bias → Security-first framing",
                "Hybrid warfare: Proxy networks + Cyber offense + Information ops",
                "Military capability: High readiness (>0.8) + AI/cyber integration"
            ])
            
            analysis["metrics"]["systems_analyzed"] = len(all_systems)
            analysis["metrics"]["avg_confidence"] = sum(s.avg_confidence for s in all_systems.values()) / len(all_systems)
            
        except Exception as e:
            self.logger.error(f"Error analyzing Israel algorithms: {e}")
            analysis["insights"].append(f"Analysis error: {str(e)}")
        
        return analysis
    
    def _analyze_comparative(self, query: str) -> Dict[str, Any]:
        """Perform comparative analysis across entities"""
        analysis = {
            "models_used": [
                "hamas_hezbollah_comparative_2026_v12.0_20251030"
            ],
            "insights": [],
            "recommendations": [],
            "metrics": {}
        }
        
        if "hamas_hezbollah_comparative_2026_v12.0_20251030" in self.models:
            model = self.models["hamas_hezbollah_comparative_2026_v12.0_20251030"]
            
            comparative = model.get("znie_v12_comparative_output", {}).get("hamas_vs_hezbollah_2026", {})
            
            analysis["metrics"]["hamas_resurgence"] = comparative.get("hamas_resurgence_probability", 0.45)
            analysis["metrics"]["hezbollah_resurgence"] = comparative.get("hezbollah_resurgence_probability", 0.52)
            analysis["metrics"]["military_edge"] = comparative.get("military_edge", "Unknown")
            analysis["metrics"]["governance_edge"] = comparative.get("governance_edge", "Unknown")
            analysis["metrics"]["resilience_edge"] = comparative.get("resilience_edge", "Unknown")
            analysis["metrics"]["funding_edge"] = comparative.get("funding_edge", "Unknown")
            analysis["metrics"]["synergy_potential"] = comparative.get("synergy_potential", 0.68)
            
            # Strategic insights
            for insight in model.get("znie_v12_comparative_output", {}).get("strategic_insights", []):
                analysis["insights"].append(insight)
        
        # Recommendations
        analysis["recommendations"] = [
            "Two-front asymmetry: Tunnels (Hamas) + Missiles (Hezbollah) = strategic checkmate",
            "Israel cannot eliminate either without unsustainable casualties",
            "Axis of Resistance synergy: 68% coordinated escalation probability (2026)",
            "Hezbollah state-like power > Hamas enclave resilience (institutional vs. crisis legitimacy)",
            "LSTM Forecast: Hezbollah rebuilds Q2 2026 (faster) than Hamas Q3 2026"
        ]
        
        return analysis
    
    def get_all_metrics(self) -> Dict[str, Any]:
        """Get comprehensive metrics across all ZNIE models"""
        metrics = {
            "timestamp": datetime.now().isoformat(),
            "models_loaded": len(self.models),
            "resistance_entities": [],
            "comparative_analyses": [],
            "predictive_models": [],
            "forensic_models": []
        }
        
        # Categorize models
        for model_name in self.models.keys():
            if "comparative" in model_name:
                metrics["comparative_analyses"].append(model_name)
            elif "predictive" in model_name:
                metrics["predictive_models"].append(model_name)
            elif "resilience" in model_name or "resurgence" in model_name:
                metrics["resistance_entities"].append(model_name)
            else:
                metrics["forensic_models"].append(model_name)
        
        return metrics
    
    def export_unified_report(self, output_path: Optional[Path] = None) -> Dict[str, Any]:
        """Export unified ZNIE report combining all models + Israel algorithms"""
        report = {
            "metadata": {
                "title": "ZNIE Unified Resistance Analysis Report v12.0",
                "date_generated": datetime.now().isoformat(),
                "version": "12.0",
                "models_included": len(self.models),
                "israel_algorithms": "Integrated" if self.israel_algorithms else "Not available"
            },
            "models": list(self.models.keys()),
            "comprehensive_metrics": self.get_all_metrics(),
            "entity_analyses": {
                "hamas": self._analyze_hamas(),
                "hezbollah": self._analyze_hezbollah(),
                "bds": self._analyze_bds(),
                "west_bank": self._analyze_west_bank(),
                "gaza": self._analyze_gaza(),
                "ihra": self._analyze_ihra(),
                "israel": self._analyze_israel()
            },
            "comparative_analysis": self._analyze_comparative("hamas hezbollah"),
            "strategic_conclusions": [
                "Both Hamas and Hezbollah achieve asymmetric deterrence parity with Israel",
                "Hezbollah military edge (150k missiles) + Hamas tunnel resilience = two-front checkmate",
                "Israeli containment fails: 65% (Hamas), 75% (Hezbollah), 82% (combined)",
                "Axis of Resistance cohesion 94% > Western coalition on Palestine 62%",
                "IHRA enforcement drives systemic tyranny: STD 98.7, COLD 96→99",
                "BDS resilience via decentralized global network survives heavy suppression",
                "West Bank: Settler expansion + PA collapse = Third Intifada risk 25-35%",
                "Gaza: Crisis legitimacy paradox (famine = support) enables Hamas resurgence 45%",
                "Synergy potential 68%: Coordinated Axis escalation if Israel strikes Iran 2026",
                "Israel strategic doctrines: Harta'ah (Deterrence) → Hatra'ah (Preemption) → Hachra'ah (Victory)",
                "Post-Oct-7 shift: Israel prioritizes preemption over deterrence",
                "Israeli narrative core: Jewish Homeland + Survival/Security + Democratic Beacon + Siege Mentality"
            ]
        }
        
        # Export to file if path provided
        if output_path:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
            self.logger.info(f"Unified report exported to: {output_path}")
        
        return report


# Test function
def test_znie_module():
    """Test ZNIE Resistance Module"""
    module = ZNIEResistanceModule()
    
    print("=" * 80)
    print("ZNIE RESISTANCE MODULE v12.0 - TEST")
    print("=" * 80)
    print(f"Models loaded: {len(module.models)}")
    print()
    
    # Test Hamas analysis
    print("HAMAS RESISTANCE ANALYSIS:")
    print("-" * 80)
    hamas = module.analyze_resistance_strategy("Hamas")
    print(f"Models used: {', '.join(hamas['models_used'])}")
    print(f"Insights: {len(hamas['insights'])}")
    for insight in hamas['insights'][:5]:
        print(f"  • {insight}")
    print()
    
    # Test Hezbollah analysis
    print("HEZBOLLAH RESISTANCE ANALYSIS:")
    print("-" * 80)
    hezbollah = module.analyze_resistance_strategy("Hezbollah")
    print(f"Models used: {', '.join(hezbollah['models_used'])}")
    print(f"Insights: {len(hezbollah['insights'])}")
    for insight in hezbollah['insights'][:5]:
        print(f"  • {insight}")
    print()
    
    # Test comparative
    print("COMPARATIVE ANALYSIS:")
    print("-" * 80)
    comparative = module.analyze_resistance_strategy("Hamas vs Hezbollah")
    print(f"Synergy Potential: {comparative['metrics'].get('synergy_potential', 0)*100:.0f}%")
    print()
    
    # Export unified report
    print("EXPORTING UNIFIED REPORT...")
    report_path = Path(__file__).parent.parent / "logs" / "znie_unified_report_v12.0.json"
    module.export_unified_report(report_path)
    print(f"✅ Report exported to: {report_path}")
    print("=" * 80)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    test_znie_module()
