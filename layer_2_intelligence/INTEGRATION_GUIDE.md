# Layer 2 Intelligence — Integration Guide

## CISS + CDES Integration with Veritaxis Stack

**Version**: 1.0  
**Last Updated**: 2026-03-22

---

## Overview

This guide documents how **CISS** (Civilizational Intelligence & Stewardship System) and **CDES** (Civilizational Dynamics & Evolution System) integrate with the broader Veritaxis intelligence stack.

### System Positioning

```
┌─────────────────────────────────────────────────────────────────┐
│ LAYER 3: Decision & Action (What to do about it)               │
├─────────────────────────────────────────────────────────────────┤
│ ▸ CISS (observe → forecast → safeguard → inform)               │
│   └─ Non-coercive intervention recommendations                  │
│   └─ Public-interest intelligence briefs                        │
├─────────────────────────────────────────────────────────────────┤
│ LAYER 2: Intelligence & Synthesis (What does it mean)          │
├─────────────────────────────────────────────────────────────────┤
│ ▸ CDES (temporal modeling + trajectory forecasting)            │
│   └─ 6-month / 12-month / 24-month civilizational evolution    │
│   └─ Feedback loop dynamics + phase detection                  │
│                                                                 │
│ ▸ RCCES (Reality Convergence & Consensus Evaluation)           │
│   └─ Short-term convergence paths from fractured realities     │
│                                                                 │
│ ▸ CIVWS (Collective Intelligence Validation & Weighting)       │
│   └─ Crowd signal validation against ground truth              │
├─────────────────────────────────────────────────────────────────┤
│ LAYER 1: Signal Collection (What's happening)                  │
├─────────────────────────────────────────────────────────────────┤
│ RFPWS  → Fractured realities mapping                           │
│ CMES   → Narrative instability detection                        │
│ BSEWS  → Belief system early warning                            │
│ DCDS   → Economic stress clustering                             │
│ FMGS   → Financial market signals                               │
│ IPMSIS → Institutional trust tracking                           │
│ MTCDS  → Media trust & credibility                              │
│ CIBFS  → Cognitive influence & belief formation                 │
│ AIDDS  → Deception detection                                    │
│ CNDFIS → Conspiracy network forensics                           │
│ CSIADS → Crowd signal ingestion                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## Data Flow Architecture

### CISS Integration Pattern

**Input Sources** (Layer 1 → CISS):
```python
from layer_2_intelligence.ciss import CISSSystem
from layer_2_intelligence.rfpws import RFPWSSystem  # Fracture data
from layer_2_intelligence.cmes import CMESSystem    # Narrative instability
from layer_2_intelligence.dcds import DCDSSystem    # Economic stress

# CISS pulls from multiple Layer 1 systems
ciss = CISSSystem.load()

# Example: Feed RFPWS fracture data into CISS domain health
rfpws = RFPWSSystem.load()
fracture_index = rfpws.compute_fracture_index()

# Map fracture_index → CISS Social Cohesion score
# (This is where cross-system integration happens)
cohesion_score = 100 - fracture_index  # Inverse relationship
```

**Data Flow**:
```
RFPWS (fracture)  ─┐
CIBFS (belief)    ─┤
CMES (narrative)  ─┼──→ CISS Domain Health Records
DCDS (economic)   ─┤
IPMSIS (trust)    ─┤
AIDDS (deception) ─┘
                    ↓
                CISS Engine
                    ↓
        ┌───────────┴──────────┐
        │                      │
    CHI / RSI / ICI       EBIG Briefs
        │                      │
        └──────────┬───────────┘
                   ↓
              NCIL Recommendations
```

### CDES Integration Pattern

**Input Sources** (Layer 1 + CISS → CDES):
```python
from layer_2_intelligence.cdes import CDESSystem
from layer_2_intelligence.ciss import CISSSystem

# CDES extends CISS with temporal dimension
ciss_report = CISSSystem.load().report()
cdes = CDESSystem.load()

# CDES snapshots track CISS metrics over time
# Each CISS CHI becomes a CDES state snapshot dimension
snapshot = {
    "Economic Stability": ciss_report.chi.domain_scores["Economic Stability"],
    "Institutional Trust": ciss_report.chi.domain_scores["Institutional Trust"],
    "Information Integrity": ciss_report.ici.score,
    # ... etc
}
```

**Data Flow**:
```
CISS (t₀) ─┐
CISS (t₁) ─┤
CISS (t₂) ─┼──→ CDES State Snapshots
CISS (t₃) ─┤        ↓
CISS (t₄) ─┘   Trajectory Vectors (CTV)
                     ↓
        ┌────────────┴────────────┐
        │                         │
   Feedback Loops          Phase Detection
        │                         │
        └───────────┬─────────────┘
                    ↓
            Forecast Scenarios
```

---

## Cross-System Wiring Examples

### 1. RFPWS → CISS (Fracture to Cohesion)

```python
from layer_2_intelligence.rfpws import RFPWSSystem
from layer_2_intelligence.ciss import CISSSystem, DomainHealthRecord, HealthDomain

def integrate_rfpws_to_ciss():
    """Wire RFPWS fracture data into CISS Social Cohesion domain."""
    rfpws = RFPWSSystem.load()
    ciss = CISSSystem.load()
    
    # Get current fracture state
    fracture_index = rfpws.compute_fracture_index()  # 0-100 (high = fractured)
    
    # Map to CISS cohesion (inverse)
    cohesion_score = 100 - fracture_index
    
    # Update CISS registry
    cohesion_record = ciss.registry.domain_records.get(
        HealthDomain.SOCIAL_COHESION.value
    )
    if cohesion_record:
        cohesion_record.score = cohesion_score
        cohesion_record.evidence_sources.append("RFPWS")
    
    return ciss.report()
```

### 2. CMES → CISS (Narrative Instability to Information Integrity)

```python
from layer_2_intelligence.cmes import CMESSystem
from layer_2_intelligence.ciss import CISSSystem, HealthDomain

def integrate_cmes_to_ciss():
    """Wire CMES narrative instability into CISS Information Integrity."""
    cmes = CMESSystem.load()
    ciss = CISSSystem.load()
    
    # Get narrative divergence score
    narrative_stress = cmes.compute_narrative_stress()  # 0-100 (high = unstable)
    
    # Map to CISS information integrity (inverse)
    integrity_score = 100 - narrative_stress
    
    # Update CISS
    integrity_record = ciss.registry.domain_records.get(
        HealthDomain.INFORMATION_INTEGRITY.value
    )
    if integrity_record:
        integrity_record.score = integrity_score
        integrity_record.evidence_sources.append("CMES")
    
    return ciss.report()
```

### 3. DCDS → CISS (Economic Stress to Economic Stability)

```python
from layer_2_intelligence.dcds import DCDSSystem
from layer_2_intelligence.ciss import CISSSystem, HealthDomain

def integrate_dcds_to_ciss():
    """Wire DCDS economic stress into CISS Economic Stability."""
    dcds = DCDSSystem.load()
    ciss = CISSSystem.load()
    
    # Get regional stress index
    stress_index = dcds.compute_regional_stress()  # 0-100 (high = stressed)
    
    # Map to CISS stability (inverse)
    stability_score = 100 - stress_index
    
    # Update CISS
    econ_record = ciss.registry.domain_records.get(
        HealthDomain.ECONOMIC_STABILITY.value
    )
    if econ_record:
        econ_record.score = stability_score
        econ_record.evidence_sources.append("DCDS")
    
    return ciss.report()
```

### 4. CISS → CDES (Snapshot Aggregation)

```python
from layer_2_intelligence.ciss import CISSSystem
from layer_2_intelligence.cdes import CDESSystem, CivilizationalStateSnapshot

def integrate_ciss_to_cdes():
    """Aggregate CISS reports into CDES temporal snapshots."""
    ciss = CISSSystem.load()
    cdes = CDESSystem.load()
    
    # Get current CISS state
    ciss_report = ciss.report()
    
    # Create CDES snapshot
    snapshot = CivilizationalStateSnapshot(
        timestamp=datetime.now().isoformat()[:10],
        dimension_scores=ciss_report.chi.domain_scores,
        aggregate_health=ciss_report.chi.composite,
        phase=infer_phase_from_chi(ciss_report.chi),
        dominant_narratives=extract_narratives_from_briefs(ciss_report.ebig_briefs),
        key_institutions=["Central banks", "Tech platforms"],  # From IPMSIS
        power_centers=["Financial capital", "Tech oligopolies"],
        technological_markers=["AI deployment", "Post-truth environment"],
    )
    
    # Add to CDES registry
    cdes.registry.snapshots.append(snapshot)
    
    # CDES now has temporal data for trajectory computation
    return cdes.report()
```

---

## Integrated Workflows

### Workflow 1: Real-Time Monitoring → Long-Term Forecasting

```python
from layer_2_intelligence import ciss, cdes, rfpws, cmes, dcds

def full_stack_analysis():
    """End-to-end: signal collection → risk assessment → trajectory forecast."""
    
    # STEP 1: Collect Layer 1 signals
    rfpws_data = rfpws.RFPWSSystem.load()
    cmes_data = cmes.CMESSystem.load()
    dcds_data = dcds.DCDSSystem.load()
    
    # STEP 2: Synthesize into CISS (Layer 2 intelligence)
    ciss_system = ciss.CISSSystem.load()
    # (Integration functions from above would wire Layer 1 → CISS)
    ciss_report = ciss_system.report()
    
    # STEP 3: Feed into CDES for temporal modeling
    cdes_system = cdes.CDESSystem.load()
    # (Snapshot aggregation from CISS → CDES)
    cdes_report = cdes_system.report()
    
    # STEP 4: Synthesize final intelligence product
    return {
        "current_health": ciss_report.chi,
        "current_risks": ciss_report.rsi,
        "trajectory_6mo": cdes_report.forecast_scenarios[0],  # Baseline
        "phase_transition_risk": cdes_report.phase_analysis.transition_risk,
        "interventions": ciss_report.interventions,
        "historical_analog": cdes_report.historical_match,
    }
```

### Workflow 2: Intervention Planning with Temporal Validation

```python
def plan_intervention_with_forecast():
    """Use CDES forecasts to validate CISS intervention recommendations."""
    
    ciss_system = ciss.CISSSystem.load()
    cdes_system = cdes.CDESSystem.load()
    
    # Get CISS interventions
    ciss_report = ciss_system.report()
    primary_intervention = ciss_report.interventions[0]
    
    # Get CDES baseline forecast (no intervention)
    cdes_report = cdes_system.report()
    baseline_scenario = next(s for s in cdes_report.forecast_scenarios if "Baseline" in s.label)
    
    # Simulate intervention impact on trajectory
    # (This would require a CDES intervention simulator — future enhancement)
    projected_impact = simulate_intervention_on_trajectory(
        intervention=primary_intervention,
        baseline=baseline_scenario,
    )
    
    return {
        "intervention": primary_intervention.label,
        "target_domain": primary_intervention.target_domain.value,
        "without_intervention": baseline_scenario.predicted_state,
        "with_intervention": projected_impact,
        "recommendation": "Proceed" if projected_impact["improvement"] > 5 else "Monitor",
    }
```

### Workflow 3: Historical Pattern Matching for Risk Assessment

```python
def assess_risk_with_historical_context():
    """Combine CISS risk detection with CDES historical pattern matching."""
    
    ciss_system = ciss.CISSSystem.load()
    cdes_system = cdes.CDESSystem.load()
    
    ciss_report = ciss_system.report()
    cdes_report = cdes_system.report()
    
    # Current risk state
    current_risks = ciss_report.rsi
    
    # Historical analog
    historical = cdes_report.historical_match
    
    if historical:
        return {
            "current_rsi": current_risks.composite,
            "historical_parallel": historical.label,
            "historical_outcome": historical.outcome,
            "lessons": historical.lessons,
            "divergence_from_analog": compute_divergence(
                ciss_report.chi.domain_scores,
                historical.state_signature,
            ),
            "risk_interpretation": (
                f"Current state resembles {historical.label}. "
                f"Historical outcome: {historical.outcome}. "
                f"Key lesson: {historical.lessons[0]}"
            ),
        }
```

---

## API Interfaces for Cross-System Communication

### Standard Integration Interface

```python
from typing import Protocol, Dict, Any

class IntelligenceSystemProtocol(Protocol):
    """Standard interface for all Layer 2 intelligence systems."""
    
    def load(cls) -> "IntelligenceSystemProtocol":
        """Load system with baseline data."""
        ...
    
    def report(self) -> Any:
        """Generate full system report."""
        ...
    
    def export_signals(self) -> Dict[str, float]:
        """Export key signals for downstream systems."""
        ...
    
    def import_signals(self, signals: Dict[str, float]) -> None:
        """Import signals from upstream systems."""
        ...
```

### CISS Export Signals

```python
class CISSSystem:
    def export_signals(self) -> Dict[str, float]:
        """Export CISS metrics for CDES temporal tracking."""
        report = self.report()
        return {
            "chi_composite": report.chi.composite,
            "rsi_composite": report.rsi.composite,
            "ici_score": report.ici.score,
            "tci_score": report.tci.score,
            "iri_score": report.iri.score,
            **report.chi.domain_scores,
        }
```

### CDES Import from CISS

```python
class CDESSystem:
    def import_ciss_snapshot(self, ciss_signals: Dict[str, float], timestamp: str) -> None:
        """Import CISS signals as a new CDES temporal snapshot."""
        from .models import CivilizationalStateSnapshot, CivilizationalDimension
        
        snapshot = CivilizationalStateSnapshot(
            timestamp=timestamp,
            dimension_scores={
                dim.value: ciss_signals.get(dim.value, 50.0)
                for dim in CivilizationalDimension
            },
            aggregate_health=ciss_signals["chi_composite"],
            phase=self._infer_phase(ciss_signals),
            dominant_narratives=[],  # Populated from CMES
            key_institutions=[],     # Populated from IPMSIS
            power_centers=[],
            technological_markers=[],
        )
        
        self.registry.snapshots.append(snapshot)
```

---

## Integration Checklist

### Phase 1: Core Integration (Complete)
- [x] CISS standalone system
- [x] CDES standalone system
- [x] Module imports work (`from layer_2_intelligence.ciss import CISSSystem`)
- [x] All agents validated

### Phase 2: Cross-System Wiring (Next Steps)
- [ ] Implement `export_signals()` / `import_signals()` on all systems
- [ ] Create integration adapters for RFPWS → CISS
- [ ] Create integration adapters for CMES → CISS
- [ ] Create integration adapters for DCDS → CISS
- [ ] Create integration adapters for CISS → CDES
- [ ] Build unified orchestrator that runs full stack

### Phase 3: Automation (Future)
- [ ] Scheduled CISS report generation (daily)
- [ ] Scheduled CDES snapshot aggregation (monthly)
- [ ] Real-time signal ingestion from Layer 1 systems
- [ ] Alert generation on threshold crossings
- [ ] Intervention tracking and outcome measurement

---

## Example: End-to-End Orchestrator

```python
"""
orchestrator.py — Full stack intelligence pipeline
"""
from datetime import datetime
from layer_2_intelligence.ciss import CISSSystem
from layer_2_intelligence.cdes import CDESSystem
# Import Layer 1 systems as they become available
# from layer_2_intelligence.rfpws import RFPWSSystem
# from layer_2_intelligence.cmes import CMESSystem
# from layer_2_intelligence.dcds import DCDSSystem


class VeritaxisIntelligenceOrchestrator:
    """Unified orchestrator for the full Veritaxis intelligence stack."""
    
    def __init__(self):
        self.ciss = CISSSystem.load()
        self.cdes = CDESSystem.load()
        # self.rfpws = RFPWSSystem.load()  # When available
        # self.cmes = CMESSystem.load()
        # self.dcds = DCDSSystem.load()
    
    def run_daily_analysis(self):
        """Daily intelligence cycle: signal → synthesis → report."""
        
        # Step 1: Collect Layer 1 signals (when integrated)
        # rfpws_fracture = self.rfpws.compute_fracture_index()
        # cmes_narrative = self.cmes.compute_narrative_stress()
        # dcds_economic = self.dcds.compute_regional_stress()
        
        # Step 2: Update CISS with new signals
        # self.ciss.update_domain_from_signal(...)
        
        # Step 3: Generate CISS report
        ciss_report = self.ciss.report()
        
        # Step 4: Archive snapshot in CDES
        ciss_signals = self.ciss.export_signals()
        self.cdes.import_ciss_snapshot(
            ciss_signals,
            timestamp=datetime.now().isoformat()[:10]
        )
        
        # Step 5: Generate CDES forecast
        cdes_report = self.cdes.report()
        
        return {
            "timestamp": datetime.now().isoformat(),
            "ciss": ciss_report,
            "cdes": cdes_report,
        }
    
    def run_monthly_forecast(self):
        """Monthly deep analysis with trajectory forecasting."""
        
        # Run CDES agents for comprehensive temporal analysis
        agent_results = self.cdes.run_agents()
        
        # Generate full CDES report
        cdes_report = self.cdes.report()
        
        # Pull CISS interventions for context
        ciss_report = self.ciss.report()
        
        return {
            "timestamp": datetime.now().isoformat(),
            "forecast_scenarios": cdes_report.forecast_scenarios,
            "phase_analysis": cdes_report.phase_analysis,
            "interventions": ciss_report.interventions,
            "agent_intel": agent_results,
        }


# Usage
if __name__ == "__main__":
    orchestrator = VeritaxisIntelligenceOrchestrator()
    
    # Daily run
    daily_intel = orchestrator.run_daily_analysis()
    print(f"CHI: {daily_intel['ciss'].chi.composite}")
    print(f"RSI: {daily_intel['ciss'].rsi.composite}")
    print(f"Phase: {daily_intel['cdes'].phase_analysis.current_phase.value}")
    
    # Monthly deep dive
    monthly_forecast = orchestrator.run_monthly_forecast()
    print(f"Most likely scenario: {monthly_forecast['forecast_scenarios'][0].label}")
```

---

## Next Steps

1. **Implement `export_signals()` / `import_signals()` methods** on CISS and CDES
2. **Build integration adapters** for existing Layer 1 systems (RFPWS, CMES, DCDS, etc.)
3. **Create orchestrator CLI** for automated pipeline execution
4. **Add intervention impact simulation** to CDES
5. **Build real-time dashboard** consuming CISS + CDES outputs
6. **Implement alert system** for threshold crossings

---

## Contact & Maintenance

**System Owner**: Veritaxis Intelligence Stack  
**Module Maintainer**: CISS + CDES Integration Team  
**Last Integration Test**: 2026-03-22 (CISS + CDES standalone validation: PASS)

For questions or integration support, see:
- `layer_2_intelligence/ciss/__init__.py` — CISS documentation
- `layer_2_intelligence/cdes/__init__.py` — CDES documentation
- `layer_2_intelligence/README.md` — Layer 2 overview
