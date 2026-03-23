"""
Module 145 - Synthetic Scenario Generator
==========================================

Generates realistic training/testing scenarios for PD detection calibration:
- Monte-Carlo simulation of plausible deniability scenarios
- Noise injection for realistic data
- Threshold calibration engine
- Test vector validation
- Ground-truth scenario library

Used for:
- Training analysts on detection patterns
- Validating detection rules
- Calibrating suspicion thresholds
- Benchmarking performance
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple, Callable
from datetime import datetime, timedelta
from enum import Enum
import random
import hashlib
import json
import math


# ============================================================================
# SCENARIO TEMPLATES
# ============================================================================

class ScenarioType(Enum):
    """Types of synthetic scenarios"""
    ASSASSINATION = "assassination"
    CORPORATE_FRAUD = "corporate_fraud"
    GOVERNMENT_COVERT = "government_covert"
    FALSE_FLAG = "false_flag"
    PROXY_WARFARE = "proxy_warfare"
    ESPIONAGE = "espionage"
    BLACK_SWAN = "black_swan"
    MILITARY_CONTRACTOR = "military_contractor"
    FINANCIAL_INFLUENCE = "financial_influence"
    OSINT_MANIPULATION = "osint_manipulation"


class GroundTruth(Enum):
    """Ground truth classification"""
    LEGITIMATE = "legitimate"  # No plausible deniability
    SUSPICIOUS = "suspicious"  # Some PD indicators
    HIGHLY_SUSPICIOUS = "highly_suspicious"  # Strong PD pattern
    ORCHESTRATED = "orchestrated"  # Clear coordinated PD operation


@dataclass
class ScenarioParameters:
    """Parameters defining a synthetic scenario"""
    scenario_type: ScenarioType
    ground_truth: GroundTruth
    
    # Core parameters
    noise_level: float = 0.1  # 0-1, amount of random noise
    evidence_strength: float = 0.5  # 0-1, quality of evidence
    narrative_coordination: float = 0.3  # 0-1, narrative uniformity
    timeline_compression: float = 0.5  # 0-1, how rushed the operation
    
    # Domain-specific parameters
    domain_params: Dict[str, float] = field(default_factory=dict)
    
    # Metadata
    seed: Optional[int] = None
    description: str = ""
    

@dataclass
class SyntheticScenario:
    """A complete synthetic scenario with ground truth"""
    scenario_id: str
    scenario_type: ScenarioType
    ground_truth: GroundTruth
    parameters: ScenarioParameters
    
    # Generated data
    evidence_data: Dict
    narrative_data: Dict
    timeline_data: Dict
    osint_data: Dict
    
    # Expected scores (for validation)
    expected_dss: Optional[float] = None
    expected_ls: Optional[float] = None
    expected_domain_score: Optional[float] = None
    
    # Generation metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)
    generator_version: str = "1.0.0"
    provenance_hash: str = ""
    

# ============================================================================
# MONTE-CARLO SCENARIO GENERATOR
# ============================================================================

class MonteCarloScenarioGenerator:
    """
    Monte-Carlo simulation for realistic scenario generation.
    
    Generates scenarios across the PD suspicion spectrum:
    - Legitimate events (low DSS, high LS)
    - Suspicious events (moderate DSS)
    - Orchestrated operations (high DSS, low LS)
    """
    
    def __init__(self, seed: Optional[int] = None):
        self.seed = seed
        if seed is not None:
            random.seed(seed)
            
    def generate_assassination_scenario(self, ground_truth: GroundTruth, noise: float = 0.1) -> SyntheticScenario:
        """
        Generate assassination scenario.
        
        Ground truth influences:
        - LEGITIMATE: Clear evidence, single actor, transparent investigation
        - SUSPICIOUS: Some gaps, timing coincidences, moderate benefit alignment
        - HIGHLY_SUSPICIOUS: Evidence gaps, preemptive narratives, strong benefits
        - ORCHESTRATED: Complete PD pattern, coordinated messaging, state-level benefits
        """
        params = ScenarioParameters(
            scenario_type=ScenarioType.ASSASSINATION,
            ground_truth=ground_truth,
            noise_level=noise,
            seed=self.seed
        )
        
        # Generate based on ground truth
        if ground_truth == GroundTruth.LEGITIMATE:
            evidence_gap = self._sample(5, 15, noise)  # Low gap
            narrative_anomaly = self._sample(0, 10, noise)
            tradecraft = self._sample(0, 8, noise)
            benefit = self._sample(0, 10, noise)
            expected_dss = evidence_gap + narrative_anomaly + tradecraft + benefit
            expected_ls = self._sample(75, 95, noise)
            
        elif ground_truth == GroundTruth.SUSPICIOUS:
            evidence_gap = self._sample(15, 25, noise)
            narrative_anomaly = self._sample(8, 15, noise)
            tradecraft = self._sample(5, 12, noise)
            benefit = self._sample(8, 15, noise)
            expected_dss = evidence_gap + narrative_anomaly + tradecraft + benefit
            expected_ls = self._sample(40, 65, noise)
            
        elif ground_truth == GroundTruth.HIGHLY_SUSPICIOUS:
            evidence_gap = self._sample(25, 35, noise)
            narrative_anomaly = self._sample(12, 18, noise)
            tradecraft = self._sample(10, 18, noise)
            benefit = self._sample(12, 18, noise)
            expected_dss = evidence_gap + narrative_anomaly + tradecraft + benefit
            expected_ls = self._sample(20, 45, noise)
            
        else:  # ORCHESTRATED
            evidence_gap = self._sample(30, 40, noise)
            narrative_anomaly = self._sample(15, 20, noise)
            tradecraft = self._sample(15, 20, noise)
            benefit = self._sample(15, 20, noise)
            expected_dss = evidence_gap + narrative_anomaly + tradecraft + benefit
            expected_ls = self._sample(5, 25, noise)
            
        # Generate synthetic data
        evidence_data = {
            "forensic_evidence": self._generate_forensic_evidence(evidence_gap, noise),
            "witness_statements": self._generate_witness_data(evidence_gap, noise),
            "digital_trail": self._generate_digital_trail(evidence_gap, noise)
        }
        
        narrative_data = {
            "media_coverage": self._generate_media_coverage(narrative_anomaly, noise),
            "official_statements": self._generate_official_statements(narrative_anomaly, noise)
        }
        
        timeline_data = {
            "event_sequence": self._generate_timeline(ground_truth, noise),
            "investigation_milestones": self._generate_investigation_timeline(ground_truth, noise)
        }
        
        osint_data = {
            "social_media": self._generate_social_media(ground_truth, noise),
            "news_coverage": self._generate_news_timeline(ground_truth, noise)
        }
        
        scenario = SyntheticScenario(
            scenario_id=self._generate_id("ASS"),
            scenario_type=ScenarioType.ASSASSINATION,
            ground_truth=ground_truth,
            parameters=params,
            evidence_data=evidence_data,
            narrative_data=narrative_data,
            timeline_data=timeline_data,
            osint_data=osint_data,
            expected_dss=expected_dss,
            expected_ls=expected_ls
        )
        
        scenario.provenance_hash = self._hash_scenario(scenario)
        return scenario
        
    def generate_corporate_scenario(self, ground_truth: GroundTruth, noise: float = 0.1) -> SyntheticScenario:
        """Generate corporate fraud scenario"""
        params = ScenarioParameters(
            scenario_type=ScenarioType.CORPORATE_FRAUD,
            ground_truth=ground_truth,
            noise_level=noise,
            seed=self.seed
        )
        
        # CDSS components based on ground truth
        if ground_truth == GroundTruth.LEGITIMATE:
            structural_opacity = self._sample(0, 10, noise)
            narrative_deflection = self._sample(0, 8, noise)
            audit_conflict = self._sample(0, 8, noise)
            knowledge_gap = self._sample(0, 6, noise)
            benefit = self._sample(0, 6, noise)
        elif ground_truth == GroundTruth.SUSPICIOUS:
            structural_opacity = self._sample(10, 18, noise)
            narrative_deflection = self._sample(8, 14, noise)
            audit_conflict = self._sample(8, 14, noise)
            knowledge_gap = self._sample(5, 10, noise)
            benefit = self._sample(5, 10, noise)
        elif ground_truth == GroundTruth.HIGHLY_SUSPICIOUS:
            structural_opacity = self._sample(18, 25, noise)
            narrative_deflection = self._sample(12, 18, noise)
            audit_conflict = self._sample(12, 18, noise)
            knowledge_gap = self._sample(8, 13, noise)
            benefit = self._sample(8, 13, noise)
        else:  # ORCHESTRATED
            structural_opacity = self._sample(22, 30, noise)
            narrative_deflection = self._sample(15, 20, noise)
            audit_conflict = self._sample(15, 20, noise)
            knowledge_gap = self._sample(10, 15, noise)
            benefit = self._sample(10, 15, noise)
            
        expected_cdss = structural_opacity + narrative_deflection + audit_conflict + knowledge_gap + benefit
        expected_ls = self._inverse_correlation(expected_cdss, 100, noise)
        
        evidence_data = {
            "corporate_structure": self._generate_corporate_structure(structural_opacity, noise),
            "audit_reports": self._generate_audit_data(audit_conflict, noise),
            "executive_communications": self._generate_exec_comms(knowledge_gap, noise)
        }
        
        narrative_data = {
            "press_releases": self._generate_press_releases(narrative_deflection, noise),
            "investor_calls": self._generate_investor_calls(narrative_deflection, noise)
        }
        
        timeline_data = {
            "incident_timeline": self._generate_timeline(ground_truth, noise),
            "disclosure_timeline": self._generate_disclosure_timeline(ground_truth, noise)
        }
        
        osint_data = {
            "media_coverage": self._generate_media_coverage(narrative_deflection, noise),
            "regulatory_filings": self._generate_filings(structural_opacity, noise)
        }
        
        scenario = SyntheticScenario(
            scenario_id=self._generate_id("CORP"),
            scenario_type=ScenarioType.CORPORATE_FRAUD,
            ground_truth=ground_truth,
            parameters=params,
            evidence_data=evidence_data,
            narrative_data=narrative_data,
            timeline_data=timeline_data,
            osint_data=osint_data,
            expected_domain_score=expected_cdss,
            expected_ls=expected_ls
        )
        
        scenario.provenance_hash = self._hash_scenario(scenario)
        return scenario
        
    def generate_batch(
        self, 
        scenario_type: ScenarioType, 
        count: int, 
        ground_truth_distribution: Optional[Dict[GroundTruth, float]] = None
    ) -> List[SyntheticScenario]:
        """
        Generate batch of scenarios with specified ground truth distribution.
        
        Args:
            scenario_type: Type of scenarios to generate
            count: Number of scenarios
            ground_truth_distribution: Distribution of ground truths 
                (e.g., {LEGITIMATE: 0.4, SUSPICIOUS: 0.3, HIGHLY_SUSPICIOUS: 0.2, ORCHESTRATED: 0.1})
        
        Returns:
            List of synthetic scenarios
        """
        if ground_truth_distribution is None:
            # Default: balanced distribution
            ground_truth_distribution = {
                GroundTruth.LEGITIMATE: 0.25,
                GroundTruth.SUSPICIOUS: 0.35,
                GroundTruth.HIGHLY_SUSPICIOUS: 0.25,
                GroundTruth.ORCHESTRATED: 0.15
            }
            
        scenarios = []
        for i in range(count):
            # Sample ground truth based on distribution
            ground_truth = self._sample_ground_truth(ground_truth_distribution)
            
            # Generate scenario based on type
            if scenario_type == ScenarioType.ASSASSINATION:
                scenario = self.generate_assassination_scenario(ground_truth, noise=0.15)
            elif scenario_type == ScenarioType.CORPORATE_FRAUD:
                scenario = self.generate_corporate_scenario(ground_truth, noise=0.15)
            else:
                # Placeholder for other types
                scenario = self.generate_assassination_scenario(ground_truth, noise=0.15)
                
            scenarios.append(scenario)
            
        return scenarios
        
    # ========================================================================
    # HELPER METHODS
    # ========================================================================
    
    def _sample(self, min_val: float, max_val: float, noise: float) -> float:
        """Sample value from range with noise"""
        base = random.uniform(min_val, max_val)
        noise_factor = random.gauss(0, noise * (max_val - min_val))
        return max(min_val, min(max_val, base + noise_factor))
        
    def _sample_ground_truth(self, distribution: Dict[GroundTruth, float]) -> GroundTruth:
        """Sample ground truth from distribution"""
        rand = random.random()
        cumulative = 0.0
        for gt, prob in distribution.items():
            cumulative += prob
            if rand <= cumulative:
                return gt
        return GroundTruth.SUSPICIOUS  # Fallback
        
    def _inverse_correlation(self, score: float, max_score: float, noise: float) -> float:
        """Generate inversely correlated score"""
        inverse = max_score - score
        noise_factor = random.gauss(0, noise * max_score)
        return max(0, min(max_score, inverse + noise_factor))
        
    def _generate_id(self, prefix: str) -> str:
        """Generate unique scenario ID"""
        timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S%f")
        random_suffix = f"{random.randint(1000, 9999)}"
        return f"{prefix}_{timestamp}_{random_suffix}"
        
    def _hash_scenario(self, scenario: SyntheticScenario) -> str:
        """Generate provenance hash"""
        data = {
            "scenario_id": scenario.scenario_id,
            "type": scenario.scenario_type.value,
            "ground_truth": scenario.ground_truth.value,
            "generated_at": scenario.generated_at.isoformat()
        }
        return hashlib.sha512(json.dumps(data, sort_keys=True).encode()).hexdigest()
        
    def _generate_forensic_evidence(self, gap_score: float, noise: float) -> Dict:
        """Generate forensic evidence with gap"""
        completeness = 1.0 - (gap_score / 40.0)  # Inverse of gap
        return {
            "ballistics_match": completeness > 0.7,
            "dna_evidence": completeness > 0.6,
            "fingerprints": completeness > 0.5,
            "weapon_recovered": completeness > 0.8,
            "completeness_score": completeness + random.gauss(0, noise)
        }
        
    def _generate_witness_data(self, gap_score: float, noise: float) -> Dict:
        """Generate witness statements"""
        reliability = 1.0 - (gap_score / 40.0)
        num_witnesses = int(self._sample(2, 10, noise))
        return {
            "witness_count": num_witnesses,
            "statement_consistency": reliability + random.gauss(0, noise * 0.3),
            "credibility_average": reliability + random.gauss(0, noise * 0.2)
        }
        
    def _generate_digital_trail(self, gap_score: float, noise: float) -> Dict:
        """Generate digital evidence"""
        completeness = 1.0 - (gap_score / 40.0)
        return {
            "phone_records": completeness > 0.6,
            "financial_trail": completeness > 0.5,
            "cctv_footage": completeness > 0.7,
            "metadata_intact": completeness > 0.8
        }
        
    def _generate_media_coverage(self, anomaly_score: float, noise: float) -> List[Dict]:
        """Generate media coverage timeline"""
        coordination = anomaly_score / 20.0  # Normalize to 0-1
        num_articles = int(self._sample(5, 30, noise))
        
        articles = []
        for i in range(num_articles):
            # Coordinated coverage = more uniform narratives
            if coordination > 0.5 and random.random() < coordination:
                narrative = "official_narrative"
            else:
                narrative = random.choice(["official_narrative", "alternative_theory", "skeptical_analysis"])
                
            articles.append({
                "timestamp": datetime.utcnow() - timedelta(hours=random.randint(0, 48)),
                "source": f"source_{random.randint(1, 10)}",
                "narrative": narrative,
                "sentiment": random.gauss(0, 0.3)
            })
            
        return articles
        
    def _generate_official_statements(self, anomaly_score: float, noise: float) -> List[Dict]:
        """Generate official statements"""
        num_statements = int(self._sample(1, 5, noise))
        preemptive = anomaly_score > 15  # High anomaly = preemptive
        
        statements = []
        for i in range(num_statements):
            delay_hours = self._sample(1, 48, noise) if not preemptive else self._sample(0, 2, noise)
            statements.append({
                "timestamp_hours": delay_hours,
                "attribution_provided": anomaly_score < 10,
                "confidence_level": "high" if anomaly_score > 15 else "moderate"
            })
            
        return statements
        
    def _generate_timeline(self, ground_truth: GroundTruth, noise: float) -> List[Dict]:
        """Generate event timeline"""
        num_events = int(self._sample(5, 15, noise))
        events = []
        
        for i in range(num_events):
            events.append({
                "event": f"event_{i}",
                "timestamp": datetime.utcnow() - timedelta(hours=random.randint(0, 72)),
                "evidence_quality": 0.8 if ground_truth == GroundTruth.LEGITIMATE else self._sample(0.2, 0.6, noise)
            })
            
        return sorted(events, key=lambda e: e["timestamp"])
        
    def _generate_investigation_timeline(self, ground_truth: GroundTruth, noise: float) -> List[Dict]:
        """Generate investigation milestones"""
        milestones = ["initial_report", "crime_scene_secured", "autopsy_complete", "suspects_identified", "arrests_made"]
        
        timeline = []
        for i, milestone in enumerate(milestones):
            # Legitimate = proper timelines, orchestrated = compressed
            if ground_truth == GroundTruth.LEGITIMATE:
                delay_hours = self._sample(i * 24, (i + 1) * 24, noise)
            else:
                delay_hours = self._sample(i * 6, (i + 1) * 12, noise)
                
            timeline.append({
                "milestone": milestone,
                "hours_from_event": delay_hours
            })
            
        return timeline
        
    def _generate_social_media(self, ground_truth: GroundTruth, noise: float) -> Dict:
        """Generate social media activity"""
        if ground_truth == GroundTruth.ORCHESTRATED:
            bot_score = self._sample(0.4, 0.7, noise)
            coordinated_burst = True
        elif ground_truth == GroundTruth.HIGHLY_SUSPICIOUS:
            bot_score = self._sample(0.2, 0.4, noise)
            coordinated_burst = random.random() < 0.5
        else:
            bot_score = self._sample(0.05, 0.2, noise)
            coordinated_burst = False
            
        return {
            "bot_score": bot_score,
            "coordinated_burst": coordinated_burst,
            "total_posts": int(self._sample(100, 10000, noise)),
            "amplification_rate": self._sample(10, 1000, noise) if coordinated_burst else self._sample(1, 50, noise)
        }
        
    def _generate_news_timeline(self, ground_truth: GroundTruth, noise: float) -> List[Dict]:
        """Generate news coverage timeline"""
        num_articles = int(self._sample(3, 20, noise))
        articles = []
        
        for i in range(num_articles):
            # Orchestrated = rapid attribution
            if ground_truth == GroundTruth.ORCHESTRATED:
                hours_from_event = self._sample(0, 6, noise)
                contains_attribution = True
            else:
                hours_from_event = self._sample(6, 48, noise)
                contains_attribution = random.random() < 0.3
                
            articles.append({
                "hours_from_event": hours_from_event,
                "contains_attribution": contains_attribution,
                "source_type": random.choice(["wire_service", "national", "local", "online"])
            })
            
        return sorted(articles, key=lambda a: a["hours_from_event"])
        
    def _generate_corporate_structure(self, opacity: float, noise: float) -> Dict:
        """Generate corporate structure data"""
        num_shells = int((opacity / 30.0) * 10)  # More opacity = more shells
        return {
            "shell_companies": num_shells,
            "ownership_transparency": 1.0 - (opacity / 30.0),
            "jurisdictions": int(self._sample(1, 15, noise * opacity / 30))
        }
        
    def _generate_audit_data(self, conflict: float, noise: float) -> Dict:
        """Generate audit conflict data"""
        return {
            "independent_audit": conflict < 10,
            "auditor_relationship": "conflicted" if conflict > 15 else "independent",
            "findings_disclosed": conflict < 12
        }
        
    def _generate_exec_comms(self, gap: float, noise: float) -> Dict:
        """Generate executive communications"""
        return {
            "knowledge_documented": gap < 8,
            "plausible_ignorance": gap > 10,
            "compartmentation_level": int((gap / 15.0) * 5)
        }
        
    def _generate_press_releases(self, deflection: float, noise: float) -> List[Dict]:
        """Generate press releases"""
        num_releases = int(self._sample(1, 5, noise))
        return [
            {
                "timestamp_hours": self._sample(0, 48, noise),
                "deflection_tactics": deflection > 12,
                "scapegoat_mentioned": deflection > 15
            }
            for _ in range(num_releases)
        ]
        
    def _generate_investor_calls(self, deflection: float, noise: float) -> List[Dict]:
        """Generate investor call data"""
        return [
            {
                "questions_evaded": int((deflection / 20.0) * 10),
                "narrative_consistency": 1.0 - (deflection / 20.0)
            }
        ]
        
    def _generate_disclosure_timeline(self, ground_truth: GroundTruth, noise: float) -> List[Dict]:
        """Generate disclosure timeline"""
        milestones = ["internal_discovery", "board_notification", "regulatory_filing", "public_disclosure"]
        
        timeline = []
        for i, milestone in enumerate(milestones):
            if ground_truth == GroundTruth.LEGITIMATE:
                delay_days = self._sample(i * 5, (i + 1) * 7, noise)
            else:
                delay_days = self._sample(i * 20, (i + 1) * 45, noise)
                
            timeline.append({
                "milestone": milestone,
                "days_from_incident": delay_days
            })
            
        return timeline
        
    def _generate_filings(self, opacity: float, noise: float) -> List[Dict]:
        """Generate regulatory filings"""
        num_filings = int(self._sample(2, 10, noise))
        return [
            {
                "filing_type": random.choice(["10-K", "10-Q", "8-K", "proxy"]),
                "disclosure_quality": 1.0 - (opacity / 30.0),
                "redactions": int((opacity / 30.0) * 20)
            }
            for _ in range(num_filings)
        ]


# ============================================================================
# THRESHOLD CALIBRATION ENGINE
# ============================================================================

@dataclass
class CalibrationResult:
    """Results from threshold calibration"""
    threshold: float
    true_positives: int
    false_positives: int
    true_negatives: int
    false_negatives: int
    precision: float
    recall: float
    f1_score: float
    optimal_threshold: bool = False


class ThresholdCalibrator:
    """
    Calibrates detection thresholds using synthetic scenarios.
    
    Optimizes thresholds for:
    - Precision (minimize false positives)
    - Recall (maximize true positives)
    - F1-score (balance precision/recall)
    """
    
    def __init__(self, scenarios: List[SyntheticScenario]):
        self.scenarios = scenarios
        
    def calibrate_threshold(
        self, 
        score_extractor: Callable[[SyntheticScenario], float],
        positive_classes: List[GroundTruth] = [GroundTruth.HIGHLY_SUSPICIOUS, GroundTruth.ORCHESTRATED],
        threshold_range: Tuple[float, float] = (20.0, 80.0),
        step: float = 5.0
    ) -> List[CalibrationResult]:
        """
        Calibrate threshold across range.
        
        Args:
            score_extractor: Function to extract score from scenario
            positive_classes: Ground truths considered "positive" (suspicious)
            threshold_range: (min, max) threshold values to test
            step: Step size for threshold sweep
            
        Returns:
            List of CalibrationResult for each threshold
        """
        results = []
        
        thresholds = []
        current = threshold_range[0]
        while current <= threshold_range[1]:
            thresholds.append(current)
            current += step
            
        for threshold in thresholds:
            tp = fp = tn = fn = 0
            
            for scenario in self.scenarios:
                score = score_extractor(scenario)
                predicted_positive = score >= threshold
                actual_positive = scenario.ground_truth in positive_classes
                
                if predicted_positive and actual_positive:
                    tp += 1
                elif predicted_positive and not actual_positive:
                    fp += 1
                elif not predicted_positive and not actual_positive:
                    tn += 1
                else:
                    fn += 1
                    
            # Calculate metrics
            precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
            recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
            f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
            
            results.append(CalibrationResult(
                threshold=threshold,
                true_positives=tp,
                false_positives=fp,
                true_negatives=tn,
                false_negatives=fn,
                precision=precision,
                recall=recall,
                f1_score=f1
            ))
            
        # Mark optimal threshold (highest F1)
        if results:
            optimal = max(results, key=lambda r: r.f1_score)
            optimal.optimal_threshold = True
            
        return results
        
    def generate_calibration_report(self, results: List[CalibrationResult]) -> str:
        """Generate human-readable calibration report"""
        report = []
        report.append("=" * 80)
        report.append("THRESHOLD CALIBRATION REPORT")
        report.append("=" * 80)
        report.append(f"\nTotal Scenarios: {len(self.scenarios)}")
        
        optimal = next((r for r in results if r.optimal_threshold), None)
        
        if optimal:
            report.append(f"\nOPTIMAL THRESHOLD: {optimal.threshold:.1f}")
            report.append(f"  Precision: {optimal.precision:.3f}")
            report.append(f"  Recall: {optimal.recall:.3f}")
            report.append(f"  F1-Score: {optimal.f1_score:.3f}")
            report.append(f"  True Positives: {optimal.true_positives}")
            report.append(f"  False Positives: {optimal.false_positives}")
            report.append(f"  True Negatives: {optimal.true_negatives}")
            report.append(f"  False Negatives: {optimal.false_negatives}")
            
        report.append(f"\n{'='*80}")
        report.append(f"{'Threshold':<12} {'Precision':<12} {'Recall':<12} {'F1-Score':<12} {'TP/FP/TN/FN':<20}")
        report.append(f"{'='*80}")
        
        for result in results:
            marker = " *" if result.optimal_threshold else ""
            report.append(
                f"{result.threshold:<12.1f} {result.precision:<12.3f} {result.recall:<12.3f} "
                f"{result.f1_score:<12.3f} {result.true_positives}/{result.false_positives}/"
                f"{result.true_negatives}/{result.false_negatives}{marker}"
            )
            
        report.append("=" * 80)
        
        return "\n".join(report)


# ============================================================================
# TEST VECTOR LIBRARY
# ============================================================================

class TestVectorLibrary:
    """
    Library of known test vectors for validation.
    
    Contains hand-crafted scenarios with known expected outcomes
    for regression testing and validation.
    """
    
    @staticmethod
    def get_assassination_vectors() -> List[SyntheticScenario]:
        """Get assassination test vectors"""
        vectors = []
        
        # Vector 1: Clear legitimate case
        vectors.append(SyntheticScenario(
            scenario_id="TEST_ASS_001_LEGITIMATE",
            scenario_type=ScenarioType.ASSASSINATION,
            ground_truth=GroundTruth.LEGITIMATE,
            parameters=ScenarioParameters(
                scenario_type=ScenarioType.ASSASSINATION,
                ground_truth=GroundTruth.LEGITIMATE,
                noise_level=0.0
            ),
            evidence_data={"forensic_completeness": 0.95, "witness_reliability": 0.90},
            narrative_data={"media_uniformity": 0.2, "preemptive_attribution": False},
            timeline_data={"investigation_proper": True},
            osint_data={"bot_activity": 0.05},
            expected_dss=15.0,
            expected_ls=85.0
        ))
        
        # Vector 2: Orchestrated operation
        vectors.append(SyntheticScenario(
            scenario_id="TEST_ASS_002_ORCHESTRATED",
            scenario_type=ScenarioType.ASSASSINATION,
            ground_truth=GroundTruth.ORCHESTRATED,
            parameters=ScenarioParameters(
                scenario_type=ScenarioType.ASSASSINATION,
                ground_truth=GroundTruth.ORCHESTRATED,
                noise_level=0.0
            ),
            evidence_data={"forensic_completeness": 0.35, "witness_reliability": 0.40},
            narrative_data={"media_uniformity": 0.85, "preemptive_attribution": True},
            timeline_data={"investigation_proper": False},
            osint_data={"bot_activity": 0.65},
            expected_dss=75.0,
            expected_ls=20.0
        ))
        
        return vectors
        
    @staticmethod
    def validate_scenario(scenario: SyntheticScenario, actual_dss: float, actual_ls: float, tolerance: float = 10.0) -> Dict:
        """
        Validate scenario against expected scores.
        
        Args:
            scenario: Test scenario
            actual_dss: Actual computed DSS
            actual_ls: Actual computed LS
            tolerance: Acceptable deviation
            
        Returns:
            Validation results
        """
        dss_valid = abs(actual_dss - scenario.expected_dss) <= tolerance if scenario.expected_dss else True
        ls_valid = abs(actual_ls - scenario.expected_ls) <= tolerance if scenario.expected_ls else True
        
        return {
            "scenario_id": scenario.scenario_id,
            "dss_expected": scenario.expected_dss,
            "dss_actual": actual_dss,
            "dss_valid": dss_valid,
            "ls_expected": scenario.expected_ls,
            "ls_actual": actual_ls,
            "ls_valid": ls_valid,
            "overall_valid": dss_valid and ls_valid
        }
