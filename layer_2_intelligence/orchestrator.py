"""
Veritaxis Intelligence Orchestrator — Full Stack Integration

Coordinates CISS (Civilizational Intelligence & Stewardship System) and 
CDES (Civilizational Dynamics & Evolution System) for unified intelligence
production.

Usage:
    >>> from layer_2_intelligence.orchestrator import IntelligenceOrchestrator
    >>> orch = IntelligenceOrchestrator()
    >>> daily_report = orch.run_daily_cycle()
    >>> print(daily_report['summary'])
"""

from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field

from .ciss import CISSSystem
from .cdes import CDESSystem
from layer_3_decision.mrss import MRSSSystem
from layer_4_evolution.seis import SEISSystem


@dataclass
class IntelligenceReport:
    """Unified intelligence report from CISS + CDES."""
    
    timestamp: str
    
    # CISS outputs
    civilizational_health_index: float
    risk_severity_index: float
    information_clarity_index: float
    trust_cohesion_index: float
    intervention_result_index: float
    domain_health: Dict[str, float] = field(default_factory=dict)
    active_risks: List[str] = field(default_factory=list)
    recommended_interventions: List[str] = field(default_factory=list)
    ebig_briefs: List[str] = field(default_factory=list)
    
    # CDES outputs
    current_phase: str = ""
    aggregate_instability: float = 0.0
    system_stability: float = 0.0
    transition_risk: float = 0.0
    forecast_scenarios: List[str] = field(default_factory=list)
    historical_analog: str = ""

    # MRSS outputs (Layer 3 — probabilistic futures)
    mrss_dominant_scenario: str = ""
    mrss_resilience_score: float = 0.0
    mrss_crisis_horizon_months: int = 0
    mrss_top_trigger: str = ""
    mrss_inevitabilities: List[str] = field(default_factory=list)
    mrss_leverage_opportunities: List[str] = field(default_factory=list)

    # SEIS outputs (Layer 4 — self-evolution)
    seis_current_ses: float = 0.0
    seis_performance_tier: str = ""
    seis_adaptation_velocity: float = 0.0
    seis_cycles_completed: int = 0
    seis_system_health: str = ""

    # Integration metrics
    temporal_trend: str = ""  # "Improving", "Stable", "Deteriorating"
    convergence_status: str = ""  # "Converging", "Diverging", "Unstable"
    alert_level: str = "GREEN"  # GREEN, YELLOW, ORANGE, RED
    
    def summary(self) -> str:
        """Generate executive summary."""
        return f"""
╔═══════════════════════════════════════════════════════════════╗
║ VERITAXIS INTELLIGENCE REPORT                                 ║
║ {self.timestamp}                                              ║
╠═══════════════════════════════════════════════════════════════╣
║ ALERT LEVEL: {self.alert_level:^48} ║
╠═══════════════════════════════════════════════════════════════╣
║ CURRENT STATE (CISS)                                          ║
║   • Civilizational Health:  {self.civilizational_health_index:>5.1f}                         ║
║   • Risk Severity:          {self.risk_severity_index:>5.1f}                         ║
║   • Information Clarity:    {self.information_clarity_index:>5.1f}                         ║
║   • Trust & Cohesion:       {self.trust_cohesion_index:>5.1f}                         ║
║   • Intervention Results:   {self.intervention_result_index:>5.1f}                         ║
╠═══════════════════════════════════════════════════════════════╣
║ TRAJECTORY (CDES)                                             ║
║   • Current Phase:          {self.current_phase:<35} ║
║   • Instability Index:      {self.aggregate_instability:>5.1f}                         ║
║   • System Stability:       {self.system_stability:>5.1f}                         ║
║   • Transition Risk:        {self.transition_risk:>5.1f}%                        ║
║   • Historical Analog:      {(self.historical_analog or 'None'):<35} ║
╠═══════════════════════════════════════════════════════════════╣
║ ASSESSMENT                                                    ║
║   • Temporal Trend:         {self.temporal_trend:<35} ║
║   • Convergence Status:     {self.convergence_status:<35} ║
╠═══════════════════════════════════════════════════════════════╣
║ FUTURES (MRSS)                                                ║
║   • Dominant Scenario:      {self.mrss_dominant_scenario:<35} ║
║   • Resilience Score:       {self.mrss_resilience_score:>5.0f}/100                       ║
║   • Crisis Horizon:         month {self.mrss_crisis_horizon_months:>2}                       ║
║   • Top Trigger:            {self.mrss_top_trigger:<35} ║
╠═══════════════════════════════════════════════════════════════╣
║ EVOLUTION (SEIS)                                              ║
║   • SES Score:              {self.seis_current_ses:>5.1f} (vel: +{self.seis_adaptation_velocity:.1f}/cycle)       ║
║   • Performance Tier:      {self.seis_performance_tier:<35} ║
║   • Cycles Complete:       {self.seis_cycles_completed:<35} ║
╠═══════════════════════════════════════════════════════════════╣
║ ACTIVE RISKS: {len(self.active_risks):>2}                                            ║
║ RECOMMENDED INTERVENTIONS: {len(self.recommended_interventions):>2}                           ║
║ EBIG BRIEFS: {len(self.ebig_briefs):>2}                                              ║
║ FORECAST SCENARIOS: {len(self.forecast_scenarios):>2}                                    ║
╚═══════════════════════════════════════════════════════════════╝
"""


class IntelligenceOrchestrator:
    """
    Unified orchestrator for Veritaxis intelligence stack.
    
    Coordinates:
    - CISS: Real-time civilizational health monitoring
    - CDES: Long-term trajectory forecasting
    - Integration: Cross-system signal wiring + unified reporting
    
    Example:
        >>> orch = IntelligenceOrchestrator()
        >>> report = orch.run_daily_cycle()
        >>> print(report.summary())
    """
    
    def __init__(self):
        """Initialize orchestrator with CISS, CDES, MRSS, and SEIS systems."""
        self.ciss = CISSSystem.load()
        self.cdes = CDESSystem.load()
        self.mrss = MRSSSystem.load()
        self.seis = SEISSystem.load()
        self.history: List[IntelligenceReport] = []
    
    def run_daily_cycle(self) -> IntelligenceReport:
        """
        Execute daily intelligence cycle:
        1. Generate CISS report (current state)
        2. Archive CISS snapshot in CDES (temporal tracking)
        3. Compute integration metrics
        4. Generate unified report
        
        Returns:
            IntelligenceReport with CISS + CDES data
        """
        timestamp = datetime.now().isoformat()[:10]
        
        # Step 1: Get CISS current state
        ciss_report = self.ciss.report()
        
        # Step 2: Archive in CDES for temporal tracking
        ciss_signals = {
            "chi_composite": ciss_report.chi.composite,
            "rsi_composite": ciss_report.rsi.composite,
            "ici_score": ciss_report.ici.score,
            "tci_score": ciss_report.tci.score,
            "iri_score": ciss_report.iri.score,
            **ciss_report.chi.domain_scores,
        }
        
        # Add CDES snapshot (this would use import_ciss_snapshot when implemented)
        # For now, CDES maintains its own snapshots
        cdes_report = self.cdes.report()

        # Step 3: Run MRSS for probabilistic futures
        mrss_report = self.mrss.report()
        mrss_sim = self.mrss.run_agents()["simulation"]

        # Step 4: Run SEIS for system self-assessment
        seis_report = self.seis.report()

        # Step 5: Compute integration metrics
        temporal_trend = self._compute_temporal_trend(ciss_report.chi.composite)
        convergence_status = self._assess_convergence(ciss_report, cdes_report)
        alert_level = self._compute_alert_level(ciss_report, cdes_report, mrss_report.resilience_score)
        
        # Step 6: Build unified report
        report = IntelligenceReport(
            timestamp=timestamp,
            civilizational_health_index=ciss_report.chi.composite,
            risk_severity_index=ciss_report.rsi.composite,
            information_clarity_index=ciss_report.ici.score,
            trust_cohesion_index=ciss_report.tci.score,
            intervention_result_index=ciss_report.iri.score,
            domain_health=ciss_report.chi.domain_scores,
            active_risks=ciss_report.rsi.top_risks[:5],
            recommended_interventions=[i.label for i in ciss_report.interventions[:3]],
            ebig_briefs=[b["what_is_happening"] for b in ciss_report.ebig_briefs[:5]],
            current_phase=cdes_report.phase_analysis.current_phase.value,
            aggregate_instability=cdes_report.iai.composite,
            system_stability=cdes_report.feedback_analysis.system_stability,
            transition_risk=cdes_report.phase_analysis.transition_risk,
            forecast_scenarios=[s.label for s in cdes_report.forecast_scenarios],
            historical_analog=cdes_report.historical_match.label if cdes_report.historical_match else "",
            temporal_trend=temporal_trend,
            convergence_status=convergence_status,
            alert_level=alert_level,
            mrss_dominant_scenario=mrss_report.baseline_scenario.label,
            mrss_resilience_score=mrss_report.resilience_score,
            mrss_crisis_horizon_months=mrss_sim.get("crisis_threshold_month", 0),
            mrss_top_trigger=mrss_report.top_triggers[0].label if mrss_report.top_triggers else "",
            mrss_inevitabilities=list(mrss_report.inevitabilities),
            mrss_leverage_opportunities=list(mrss_report.leverage_opportunities[:3]),
            seis_current_ses=seis_report.evolution_score.current_ses,
            seis_performance_tier=seis_report.performance_tier.value,
            seis_adaptation_velocity=seis_report.adaptation_velocity,
            seis_cycles_completed=seis_report.cycles_completed,
            seis_system_health=seis_report.system_health_assessment,
        )
        
        # Archive report
        self.history.append(report)
        
        return report
    
    def run_monthly_forecast(self) -> Dict[str, Any]:
        """
        Execute monthly deep analysis:
        1. Run all CDES agents (state, trajectory, feedback, forecast)
        2. Generate long-term scenarios
        3. Match historical analogs
        4. Provide strategic recommendations
        
        Returns:
            Comprehensive forecast analysis
        """
        # Run CDES agents
        agent_results = self.cdes.run_agents()

        # Get full CDES report
        cdes_report = self.cdes.report()

        # Get CISS context
        ciss_report = self.ciss.report()

        # Run MRSS for probabilistic futures
        mrss_report = self.mrss.report()
        mrss_agents = self.mrss.run_agents()

        return {
            "timestamp": datetime.now().isoformat(),
            "forecast_horizon": "6-24 months",
            "baseline_scenario": next(
                (s for s in cdes_report.forecast_scenarios if "Baseline" in s.label), 
                None
            ),
            "scenarios": cdes_report.forecast_scenarios,
            "phase_analysis": {
                "current": cdes_report.phase_analysis.current_phase.value,
                "transition_risk": cdes_report.phase_analysis.transition_risk,
                "likely_next_phase": cdes_report.phase_analysis.likely_next_phase,
            },
            "feedback_loops": {
                "reinforcing": cdes_report.feedback_analysis.reinforcing_count,
                "balancing": cdes_report.feedback_analysis.balancing_count,
                "system_stability": cdes_report.feedback_analysis.system_stability,
            },
            "historical_context": {
                "analog": cdes_report.historical_match.label if cdes_report.historical_match else None,
                "outcome": cdes_report.historical_match.outcome if cdes_report.historical_match else None,
                "lessons": cdes_report.historical_match.lessons if cdes_report.historical_match else [],
            },
            "interventions": [
                {"label": i.label, "domain": i.target_domain.value}
                for i in ciss_report.interventions[:5]
            ],
            "agent_intelligence": agent_results,
            # Layer 3: MRSS probabilistic futures
            "mrss": {
                "dominant_scenario": mrss_report.baseline_scenario.label,
                "scenario_distribution": [
                    {"label": s.label, "probability": s.probability, "outcome": s.outcome_type.value}
                    for s in mrss_report.scenarios
                ],
                "resilience": mrss_report.resilience_score,
                "stress_test_summary": mrss_report.stress_test_summary,
                "top_triggers": [
                    {"label": t.label, "leverage": t.leverage_score, "distance": t.distance_to_threshold}
                    for t in mrss_report.top_triggers[:3]
                ],
                "inevitabilities": list(mrss_report.inevitabilities),
                "blind_spots": list(mrss_report.blind_spots),
                "leverage_opportunities": list(mrss_report.leverage_opportunities),
                "crisis_horizon_months": mrss_agents["simulation"].get("crisis_threshold_month"),
                "trajectory": mrss_agents["simulation"].get("trajectory_direction"),
                "path_lock_in": mrss_agents["divergence"].get("path_lock_in_status"),
                "total_simulations": mrss_report.total_simulations,
            },
        }
    
    def run_evolution_cycle(self) -> Dict[str, Any]:
        """
        Execute full SEIS evolution cycle.

        Runs all 8 SEIS agents and returns the complete self-improvement
        assessment: performance scoring, feedback analysis, learning
        adjustments, mutation testing results, validation, deployments,
        and evolution score — with full cross-stack integration context.

        Returns:
            Structured evolution report with SES metrics and
            recommended next improvements.
        """
        seis_report = self.seis.report()
        agents = self.seis.run_agents()

        return {
            "timestamp": datetime.now().isoformat(),
            # Self-assessment
            "performance_tier": seis_report.performance_tier.value,
            "overall_score": seis_report.current_metrics.overall_score,
            "component_scores": seis_report.current_metrics.component_scores,
            "weak_components": seis_report.current_metrics.weak_components,
            # Feedback loop
            "confirmed_signals": len(seis_report.confirmed_signals),
            "pending_signals": len(seis_report.pending_signals),
            "refuted_signals": len(seis_report.refuted_signals),
            "confirmation_rate": agents["feedback"]["confirmation_rate"],
            "feedback_pressure": agents["feedback"]["feedback_pressure"],
            # Learning
            "adjustments_applied": agents["learning"]["adjustments_applied"],
            "adjustments_pending": agents["learning"]["adjustments_pending"],
            "expected_total_improvement": agents["learning"]["expected_total_improvement"],
            # Mutations
            "mutations_tested": agents["test"]["mutations_tested"],
            "mutations_passed": agents["test"]["passed"],
            "mutations_failed": agents["test"]["failed"],
            "mutation_hit_rate": agents["mutation"]["hit_rate"],
            # Validation
            "safety_score": agents["validation"]["safety_score"],
            "drift_detected": agents["validation"]["drift_detected"],
            # Deployment
            "upgrades_deployed": agents["deployment"]["upgrades_deployed"],
            "cumulative_gain": agents["deployment"]["total_performance_gain"],
            "current_version": agents["deployment"]["current_version"],
            # Evolution
            "current_ses": agents["evolution"]["current_ses"],
            "ses_delta": agents["evolution"]["ses_delta_total"],
            "adaptation_velocity": agents["evolution"]["adaptation_velocity"],
            "projected_ses_30d": agents["evolution"]["projected_ses_30d"],
            "evolution_trend": agents["evolution"]["trend"],
            "breakthrough_risk": agents["evolution"]["breakthrough_risk"],
            # Recommendations
            "top_recommendations": seis_report.top_recommendations,
            "next_evolution_focus": seis_report.next_evolution_focus,
            "system_health": seis_report.system_health_assessment,
        }

    def run_reality_simulation(self) -> Dict[str, Any]:
        """
        Execute full-stack reality simulation via MRSS.

        Runs all 8 MRSS agents and the analytical forward simulation,
        producing a comprehensive probabilistic futures package with
        full CISS + CDES + MRSS integration context.

        Returns:
            Structured simulation output with scenarios, triggers,
            resilience, trajectory, divergence, and insights.
        """
        mrss_report = self.mrss.report()
        agents = self.mrss.run_agents()
        timeline = self.mrss.run_simulation(months=24)

        # Integrated alert factors in all 3 layers
        ciss_report = self.ciss.report()
        cdes_report = self.cdes.report()
        integrated_alert = self._compute_alert_level(
            ciss_report, cdes_report, mrss_report.resilience_score
        )

        return {
            "timestamp": datetime.now().isoformat(),
            "integrated_alert": integrated_alert,
            # World state
            "world_state": {
                "phase": mrss_report.world_state.current_phase,
                "chi": mrss_report.world_state.civilizational_health,
                "iai": mrss_report.world_state.instability_index,
                "pressure_tier": agents["world_builder"]["pressure_tier"],
            },
            # Probabilistic futures
            "dominant_scenario": mrss_report.baseline_scenario.label,
            "dominant_probability": mrss_report.baseline_scenario.probability,
            "scenario_distribution": [
                {
                    "label": s.label,
                    "probability": s.probability,
                    "outcome": s.outcome_type.value,
                    "predicted_health": s.predicted_health,
                }
                for s in mrss_report.scenarios
            ],
            # Trajectory
            "trajectory_direction": agents["simulation"]["trajectory_direction"],
            "crisis_horizon_months": agents["simulation"]["crisis_threshold_month"],
            "health_24mo": timeline[-1]["health"] if timeline else None,
            # Leverage
            "top_triggers": [
                {
                    "label": t.label,
                    "leverage": t.leverage_score,
                    "distance": t.distance_to_threshold,
                    "controllable": t.controllable,
                }
                for t in mrss_report.top_triggers[:3]
            ],
            # Divergence
            "path_lock_in_status": agents["divergence"]["path_lock_in_status"],
            "nearest_divergence": agents["divergence"]["nearest_divergence"],
            # Resilience
            "resilience_score": mrss_report.resilience_score,
            "stress_test_summary": mrss_report.stress_test_summary,
            # Intelligence
            "inevitabilities": list(mrss_report.inevitabilities),
            "blind_spots": list(mrss_report.blind_spots),
            "leverage_opportunities": list(mrss_report.leverage_opportunities),
            "key_insights": [
                {"type": i.insight_type, "title": i.title, "importance": i.importance}
                for i in mrss_report.key_insights
            ],
            # Simulation meta
            "total_simulations": mrss_report.total_simulations,
            "confidence": mrss_report.confidence,
        }

    def get_intervention_impact_projection(self, intervention_id: str) -> Dict[str, Any]:
        """
        Project impact of a CISS intervention on CDES trajectory.
        
        Args:
            intervention_id: ID of intervention from CISS registry
        
        Returns:
            Projected impact analysis
        
        Note:
            This is a placeholder for future implementation.
            Full implementation requires CDES simulation engine.
        """
        ciss_report = self.ciss.report()
        intervention = next(
            (i for i in ciss_report.interventions if i.intervention_id == intervention_id),
            None
        )
        
        if not intervention:
            return {"error": "Intervention not found"}
        
        # Placeholder projection logic
        # Real implementation would simulate intervention impact on CDES trajectories
        
        return {
            "intervention": intervention.label,
            "target_domain": intervention.target_domain.value,
            "projected_chi_delta": "+5.0 (estimated)",  # Placeholder
            "projected_phase_shift_probability": "Low (15%)",  # Placeholder
            "confidence": "Low - simulation engine not yet implemented",
            "recommendation": (
                "Manual analysis required. "
                "Consider historical outcomes from similar interventions."
            ),
        }
    
    def _compute_temporal_trend(self, current_chi: float) -> str:
        """Compute trend from recent history."""
        if len(self.history) < 2:
            return "Insufficient data"
        
        recent_chi = [r.civilizational_health_index for r in self.history[-5:]]
        recent_chi.append(current_chi)
        
        # Simple moving average comparison
        if len(recent_chi) < 3:
            return "Insufficient data"
        
        early_avg = sum(recent_chi[:len(recent_chi)//2]) / (len(recent_chi)//2)
        late_avg = sum(recent_chi[len(recent_chi)//2:]) / (len(recent_chi) - len(recent_chi)//2)
        
        delta = late_avg - early_avg
        
        if delta > 2:
            return "Improving"
        elif delta < -2:
            return "Deteriorating"
        else:
            return "Stable"
    
    def _assess_convergence(self, ciss_report, cdes_report) -> str:
        """Assess whether system is converging or diverging."""
        # Use CDES instability as proxy
        iai = cdes_report.iai.composite
        
        if iai < 40:
            return "Converging"
        elif iai > 70:
            return "Unstable"
        else:
            return "Diverging"
    
    def _compute_alert_level(self, ciss_report, cdes_report, mrss_resilience: float = 50.0) -> str:
        """Compute alert level based on CISS, CDES, and MRSS indicators."""
        chi = ciss_report.chi.composite
        rsi = ciss_report.rsi.composite
        iai = cdes_report.iai.composite
        transition_risk = cdes_report.phase_analysis.transition_risk

        # Critical thresholds (MRSS resilience < 20 → RED)
        if chi < 30 or rsi > 80 or iai > 85 or transition_risk > 70 or mrss_resilience < 20:
            return "RED"

        # Elevated thresholds (MRSS resilience < 35 → ORANGE bump)
        if chi < 45 or rsi > 65 or iai > 70 or transition_risk > 50 or mrss_resilience < 35:
            return "ORANGE"

        # Warning thresholds
        if chi < 60 or rsi > 50 or iai > 55 or transition_risk > 35:
            return "YELLOW"

        # Normal
        return "GREEN"
    
    def export_for_dashboard(self) -> Dict[str, Any]:
        """
        Export data for real-time dashboard consumption.
        
        Returns:
            Dashboard-ready data structure
        """
        if not self.history:
            report = self.run_daily_cycle()
        else:
            report = self.history[-1]
        
        ciss_report = self.ciss.report()
        cdes_report = self.cdes.report()
        
        return {
            "timestamp": report.timestamp,
            "alert_level": report.alert_level,
            "metrics": {
                "chi": report.civilizational_health_index,
                "rsi": report.risk_severity_index,
                "ici": report.information_clarity_index,
                "tci": report.trust_cohesion_index,
                "iri": report.intervention_result_index,
                "iai": report.aggregate_instability,
            },
            "domain_health": report.domain_health,
            "phase": report.current_phase,
            "trend": report.temporal_trend,
            "convergence": report.convergence_status,
            "top_risks": report.active_risks[:3],
            "top_interventions": report.recommended_interventions[:3],
            "forecast_summary": {
                "most_likely": report.forecast_scenarios[0] if report.forecast_scenarios else None,
                "transition_risk": report.transition_risk,
                "historical_analog": report.historical_analog,
            },
            "mrss": {
                "dominant_scenario": report.mrss_dominant_scenario,
                "resilience_score": report.mrss_resilience_score,
                "crisis_horizon_months": report.mrss_crisis_horizon_months,
                "top_trigger": report.mrss_top_trigger,
                "inevitabilities": report.mrss_inevitabilities,
                "leverage_opportunities": report.mrss_leverage_opportunities,
            },
            "seis": {
                "current_ses": report.seis_current_ses,
                "performance_tier": report.seis_performance_tier,
                "adaptation_velocity": report.seis_adaptation_velocity,
                "cycles_completed": report.seis_cycles_completed,
                "system_health": report.seis_system_health,
            },
            "history": [
                {
                    "timestamp": r.timestamp,
                    "chi": r.civilizational_health_index,
                    "rsi": r.risk_severity_index,
                    "iai": r.aggregate_instability,
                }
                for r in self.history[-30:]  # Last 30 days
            ],
        }


# Convenience function
def run_intelligence_cycle():
    """Quick wrapper for daily intelligence cycle."""
    orch = IntelligenceOrchestrator()
    report = orch.run_daily_cycle()
    print(report.summary())
    return report


if __name__ == "__main__":
    # Demo execution
    print("Initializing Veritaxis Intelligence Orchestrator...")
    print("=" * 65)
    
    orchestrator = IntelligenceOrchestrator()
    
    # Daily cycle
    print("\n▸ Running daily intelligence cycle...")
    daily_report = orchestrator.run_daily_cycle()
    print(daily_report.summary())
    
    # Monthly forecast
    print("\n▸ Running monthly deep forecast...")
    monthly = orchestrator.run_monthly_forecast()
    print(f"\nForecast Scenarios ({len(monthly['scenarios'])}):")
    for i, scenario in enumerate(monthly['scenarios'], 1):
        print(f"  {i}. {scenario.label} ({scenario.probability}%)")
    
    print(f"\nHistorical Analog: {monthly['historical_context']['analog']}")
    print(f"Phase: {monthly['phase_analysis']['current']} (transition risk: {monthly['phase_analysis']['transition_risk']:.1f}%)")
    print(f"\nMRSS Futures ({len(monthly['mrss']['scenario_distribution'])} scenarios):")
    for s in monthly['mrss']['scenario_distribution']:
        print(f"  {s['probability']:.0%}  {s['label']} → {s['outcome']}")

    # Reality Simulation (full MRSS)
    print("\n▸ Running reality simulation (MRSS)...")
    reality = orchestrator.run_reality_simulation()
    print(f"  Dominant future:  {reality['dominant_scenario']} ({reality['dominant_probability']:.0%})")
    print(f"  Crisis horizon:   month {reality['crisis_horizon_months']}")
    print(f"  Resilience:       {reality['resilience_score']:.0f}/100")
    print(f"  Alert (full):     {reality['integrated_alert']}")

    # Evolution Cycle (SEIS)
    print("\n▸ Running evolution cycle (SEIS)...")
    evolution = orchestrator.run_evolution_cycle()
    print(f"  SES:              {evolution['current_ses']:.1f} (+{evolution['ses_delta']:.1f} from baseline)")
    print(f"  Tier:             {evolution['performance_tier']}")
    print(f"  Deployed gains:   {evolution['cumulative_gain']:.1f}%")
    print(f"  Trend:            {evolution['evolution_trend']}")

    # Export for dashboard
    print("\n▸ Exporting dashboard data...")
    dashboard_data = orchestrator.export_for_dashboard()
    print(f"Dashboard ready: {len(dashboard_data['history'])} historical data points")
    print(f"Alert Level: {dashboard_data['alert_level']}")
    
    print("\n" + "=" * 65)
    print("Orchestration complete. Systems integrated.")
