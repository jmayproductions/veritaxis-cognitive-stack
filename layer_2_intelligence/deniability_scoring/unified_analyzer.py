"""
Unified Plausible Deniability Analyzer
======================================

Multi-domain analyzer that integrates all PD detection domains into
a comprehensive analysis framework.

Supported Domains:
- Assassination (DSS)
- Corporate (CDSS)
- Government (GDSS)
- Authoritarian (ADSS)
- False Flag (FFPD)
- Black Swan (BSPD)

Integration Features:
- Multi-domain scoring
- Cross-domain correlation
- Unified reporting
- Confidence aggregation
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any, Set
from enum import Enum
import hashlib
import json


class AnalysisDomain(Enum):
    """Available analysis domains"""
    ASSASSINATION = "assassination"
    CORPORATE = "corporate"
    GOVERNMENT = "government"
    AUTHORITARIAN = "authoritarian"
    FALSE_FLAG = "false_flag"
    BLACK_SWAN = "black_swan"


class OverallAssessment(Enum):
    """Overall plausible deniability assessment"""
    HIGHLY_LEGITIMATE = "highly_legitimate"
    LIKELY_LEGITIMATE = "likely_legitimate"
    AMBIGUOUS = "ambiguous"
    LIKELY_COVER_UP = "likely_cover_up"
    HIGH_DENIABILITY = "high_deniability"


@dataclass
class DomainResult:
    """Result from individual domain analysis"""
    domain: AnalysisDomain
    score: float  # 0-100
    category: str  # low, moderate, high, critical
    components: Dict[str, float]
    rules_triggered: List[str]
    patterns_detected: Optional[Dict[str, float]] = None
    dominant_pattern: Optional[str] = None
    confidence: float = 1.0  # 0-1


@dataclass
class CrossDomainCorrelation:
    """Cross-domain correlation analysis"""
    domain_a: AnalysisDomain
    domain_b: AnalysisDomain
    correlation_score: float  # 0-100
    shared_indicators: List[str]
    reinforcing_patterns: List[str]


class UnifiedPDAnalyzer:
    """
    Unified Plausible Deniability Analyzer
    
    Orchestrates multi-domain analysis and generates comprehensive reports.
    """
    
    def __init__(self):
        self.domain_results: Dict[AnalysisDomain, DomainResult] = {}
        self.legitimacy_score: Optional[float] = None
        self.overall_assessment: Optional[OverallAssessment] = None
        self.cross_domain_correlations: List[CrossDomainCorrelation] = []
    
    def add_domain_result(self, result: DomainResult):
        """Register result from domain-specific analysis"""
        self.domain_results[result.domain] = result
    
    def calculate_composite_deniability_score(self) -> float:
        """
        Calculate composite deniability score across all analyzed domains
        
        Weighted average based on domain relevance and confidence.
        """
        if not self.domain_results:
            return 0.0
        
        total_weighted_score = 0.0
        total_weight = 0.0
        
        for domain, result in self.domain_results.items():
            weight = result.confidence
            total_weighted_score += result.score * weight
            total_weight += weight
        
        if total_weight == 0:
            return 0.0
        
        return total_weighted_score / total_weight
    
    def detect_cross_domain_correlations(self):
        """
        Detect correlations between different domains
        
        Example: Government proxy operation + False flag evidence
                 Corporate contractor firewall + Government proxy overlap
        """
        self.cross_domain_correlations = []
        
        domains = list(self.domain_results.keys())
        
        for i, domain_a in enumerate(domains):
            for domain_b in domains[i+1:]:
                result_a = self.domain_results[domain_a]
                result_b = self.domain_results[domain_b]
                
                # Find shared triggered rules
                rules_a = set(result_a.rules_triggered)
                rules_b = set(result_b.rules_triggered)
                shared_rules = rules_a.intersection(rules_b)
                
                # Calculate correlation score
                if result_a.score > 50 and result_b.score > 50:
                    correlation_score = min(result_a.score, result_b.score)
                    
                    # Check for reinforcing patterns
                    reinforcing = []
                    
                    # Government + Corporate (proxy contractors)
                    if {domain_a, domain_b} == {AnalysisDomain.GOVERNMENT, AnalysisDomain.CORPORATE}:
                        if "R13" in rules_a or "R13" in rules_b:  # Proxy overlap
                            reinforcing.append("proxy_contractor_overlap")
                    
                    # False Flag + Government (state false flag)
                    if {domain_a, domain_b} == {AnalysisDomain.FALSE_FLAG, AnalysisDomain.GOVERNMENT}:
                        reinforcing.append("state_sponsored_false_flag")
                    
                    # Assassination + False Flag
                    if {domain_a, domain_b} == {AnalysisDomain.ASSASSINATION, AnalysisDomain.FALSE_FLAG}:
                        reinforcing.append("false_flag_assassination")
                    
                    # Authoritarian + Black Swan (crisis exploitation)
                    if {domain_a, domain_b} == {AnalysisDomain.AUTHORITARIAN, AnalysisDomain.BLACK_SWAN}:
                        if "R29" in rules_b:  # Crisis exploitation
                            reinforcing.append("authoritarian_crisis_exploitation")
                    
                    if shared_rules or reinforcing:
                        self.cross_domain_correlations.append(
                            CrossDomainCorrelation(
                                domain_a=domain_a,
                                domain_b=domain_b,
                                correlation_score=correlation_score,
                                shared_indicators=list(shared_rules),
                                reinforcing_patterns=reinforcing
                            )
                        )
    
    def calculate_overall_assessment(self) -> OverallAssessment:
        """
        Calculate overall assessment based on composite score and
        cross-domain correlations.
        """
        composite_score = self.calculate_composite_deniability_score()
        
        # Adjust for cross-domain correlations
        correlation_bonus = len(self.cross_domain_correlations) * 5
        adjusted_score = min(composite_score + correlation_bonus, 100.0)
        
        # Categorize
        if adjusted_score >= 75:
            assessment = OverallAssessment.HIGH_DENIABILITY
        elif adjusted_score >= 55:
            assessment = OverallAssessment.LIKELY_COVER_UP
        elif adjusted_score >= 35:
            assessment = OverallAssessment.AMBIGUOUS
        elif adjusted_score >= 20:
            assessment = OverallAssessment.LIKELY_LEGITIMATE
        else:
            assessment = OverallAssessment.HIGHLY_LEGITIMATE
        
        self.overall_assessment = assessment
        return assessment
    
    def generate_comprehensive_report(self) -> Dict[str, Any]:
        """
        Generate comprehensive multi-domain report
        
        Returns complete analysis with provenance hash for audit trail.
        """
        # Calculate assessments
        composite_score = self.calculate_composite_deniability_score()
        self.detect_cross_domain_correlations()
        overall_assessment = self.calculate_overall_assessment()
        
        # Build report
        report = {
            "analysis_timestamp": datetime.now().isoformat(),
            "composite_deniability_score": round(composite_score, 2),
            "overall_assessment": overall_assessment.value,
            "domains_analyzed": len(self.domain_results),
            "domain_results": {},
            "cross_domain_correlations": [],
            "highest_suspicion_domain": None,
            "triggered_rules_summary": {},
            "confidence_level": "high"
        }
        
        # Add domain results
        for domain, result in self.domain_results.items():
            report["domain_results"][domain.value] = {
                "score": round(result.score, 2),
                "category": result.category,
                "components": {k: round(v, 2) for k, v in result.components.items()},
                "rules_triggered": result.rules_triggered,
                "patterns_detected": result.patterns_detected,
                "dominant_pattern": result.dominant_pattern,
                "confidence": round(result.confidence, 2)
            }
        
        # Find highest suspicion domain
        if self.domain_results:
            highest = max(self.domain_results.items(), key=lambda x: x[1].score)
            report["highest_suspicion_domain"] = {
                "domain": highest[0].value,
                "score": round(highest[1].score, 2),
                "category": highest[1].category
            }
        
        # Add cross-domain correlations
        for correlation in self.cross_domain_correlations:
            report["cross_domain_correlations"].append({
                "domain_a": correlation.domain_a.value,
                "domain_b": correlation.domain_b.value,
                "correlation_score": round(correlation.correlation_score, 2),
                "shared_indicators": correlation.shared_indicators,
                "reinforcing_patterns": correlation.reinforcing_patterns
            })
        
        # Triggered rules summary
        all_rules = set()
        for result in self.domain_results.values():
            all_rules.update(result.rules_triggered)
        
        report["triggered_rules_summary"] = {
            "total_rules_triggered": len(all_rules),
            "rules": sorted(list(all_rules))
        }
        
        # Overall confidence
        if self.domain_results:
            avg_confidence = sum(r.confidence for r in self.domain_results.values()) / len(self.domain_results)
            if avg_confidence > 0.8:
                report["confidence_level"] = "high"
            elif avg_confidence > 0.6:
                report["confidence_level"] = "moderate"
            else:
                report["confidence_level"] = "low"
        
        # Generate provenance hash
        report["provenance_hash"] = self._generate_provenance_hash(report)
        
        return report
    
    def _generate_provenance_hash(self, report: Dict[str, Any]) -> str:
        """Generate SHA-512 hash for audit trail"""
        # Create deterministic string from report (excluding hash itself)
        report_copy = {k: v for k, v in report.items() if k != "provenance_hash"}
        report_str = json.dumps(report_copy, sort_keys=True)
        
        hash_obj = hashlib.sha512(report_str.encode('utf-8'))
        return f"sha512:{hash_obj.hexdigest()}"
    
    def get_human_review_recommendation(self) -> str:
        """
        Determine human review level required
        
        Based on composite score and cross-domain correlations.
        """
        composite_score = self.calculate_composite_deniability_score()
        correlations = len(self.cross_domain_correlations)
        
        if composite_score >= 75 or correlations >= 3:
            return "ESCALATE_URGENT"
        elif composite_score >= 55 or correlations >= 2:
            return "DUAL_ANALYST"
        elif composite_score >= 35:
            return "SENIOR_ANALYST"
        else:
            return "JUNIOR_ANALYST"
    
    def export_json(self, filepath: str):
        """Export comprehensive report to JSON file"""
        report = self.generate_comprehensive_report()
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
    
    def generate_summary_text(self) -> str:
        """Generate human-readable summary"""
        report = self.generate_comprehensive_report()
        
        summary = []
        summary.append("=" * 60)
        summary.append("PLAUSIBLE DENIABILITY ANALYSIS SUMMARY")
        summary.append("=" * 60)
        summary.append("")
        summary.append(f"Analysis Timestamp: {report['analysis_timestamp']}")
        summary.append(f"Composite Deniability Score: {report['composite_deniability_score']}/100")
        summary.append(f"Overall Assessment: {report['overall_assessment'].upper()}")
        summary.append(f"Confidence Level: {report['confidence_level'].upper()}")
        summary.append("")
        
        # Domain breakdown
        summary.append("Domain-Specific Scores:")
        summary.append("-" * 60)
        for domain, result in report["domain_results"].items():
            summary.append(f"  {domain.upper()}: {result['score']}/100 ({result['category']})")
            if result['dominant_pattern']:
                summary.append(f"    → Dominant Pattern: {result['dominant_pattern']}")
        summary.append("")
        
        # Cross-domain correlations
        if report["cross_domain_correlations"]:
            summary.append("Cross-Domain Correlations:")
            summary.append("-" * 60)
            for corr in report["cross_domain_correlations"]:
                summary.append(f"  {corr['domain_a']} ↔ {corr['domain_b']}")
                summary.append(f"    Score: {corr['correlation_score']}/100")
                if corr['reinforcing_patterns']:
                    summary.append(f"    Patterns: {', '.join(corr['reinforcing_patterns'])}")
            summary.append("")
        
        # Rules triggered
        summary.append(f"Total Detection Rules Triggered: {report['triggered_rules_summary']['total_rules_triggered']}")
        summary.append(f"Rules: {', '.join(report['triggered_rules_summary']['rules'])}")
        summary.append("")
        
        # Human review recommendation
        review_level = self.get_human_review_recommendation()
        summary.append(f"Human Review Recommendation: {review_level}")
        summary.append("")
        
        # Provenance
        summary.append(f"Provenance Hash: {report['provenance_hash'][:40]}...")
        summary.append("=" * 60)
        
        return "\n".join(summary)


class MultiDomainScorer:
    """
    Helper class for quick multi-domain scoring
    """
    
    @staticmethod
    def quick_score(
        assassination_score: Optional[float] = None,
        corporate_score: Optional[float] = None,
        government_score: Optional[float] = None,
        authoritarian_score: Optional[float] = None,
        false_flag_score: Optional[float] = None,
        black_swan_score: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Quick multi-domain scoring without full analysis
        
        Returns composite score and assessment.
        """
        analyzer = UnifiedPDAnalyzer()
        
        # Add domain results
        if assassination_score is not None:
            analyzer.add_domain_result(DomainResult(
                domain=AnalysisDomain.ASSASSINATION,
                score=assassination_score,
                category=_categorize_score(assassination_score),
                components={},
                rules_triggered=[]
            ))
        
        if corporate_score is not None:
            analyzer.add_domain_result(DomainResult(
                domain=AnalysisDomain.CORPORATE,
                score=corporate_score,
                category=_categorize_score(corporate_score),
                components={},
                rules_triggered=[]
            ))
        
        if government_score is not None:
            analyzer.add_domain_result(DomainResult(
                domain=AnalysisDomain.GOVERNMENT,
                score=government_score,
                category=_categorize_score(government_score),
                components={},
                rules_triggered=[]
            ))
        
        if authoritarian_score is not None:
            analyzer.add_domain_result(DomainResult(
                domain=AnalysisDomain.AUTHORITARIAN,
                score=authoritarian_score,
                category=_categorize_score(authoritarian_score),
                components={},
                rules_triggered=[]
            ))
        
        if false_flag_score is not None:
            analyzer.add_domain_result(DomainResult(
                domain=AnalysisDomain.FALSE_FLAG,
                score=false_flag_score,
                category=_categorize_score(false_flag_score),
                components={},
                rules_triggered=[]
            ))
        
        if black_swan_score is not None:
            analyzer.add_domain_result(DomainResult(
                domain=AnalysisDomain.BLACK_SWAN,
                score=black_swan_score,
                category=_categorize_score(black_swan_score),
                components={},
                rules_triggered=[]
            ))
        
        composite = analyzer.calculate_composite_deniability_score()
        assessment = analyzer.calculate_overall_assessment()
        
        return {
            "composite_score": round(composite, 2),
            "overall_assessment": assessment.value,
            "domains_analyzed": len(analyzer.domain_results)
        }


def _categorize_score(score: float) -> str:
    """Helper to categorize score"""
    if score >= 80:
        return "critical"
    elif score >= 60:
        return "high"
    elif score >= 30:
        return "moderate"
    else:
        return "low"
