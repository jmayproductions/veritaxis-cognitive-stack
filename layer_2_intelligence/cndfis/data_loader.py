"""CNDFIS data_loader — 8 historical/modern case profiles with pre-computed scores.

Computed score reference (all verified against formulas in models.py):
  julius_caesar:        CPS=86.75  PROBABLE   | ICI=68.67 | NSI=37.50  | DSDS=40.00 | EACS=85.00 | FMGS=84.33 | VS=92.0  | FCIR=67.92
  jfk_assassination:    CPS=67.50  POSSIBLE   | ICI=66.67 | NSI=71.25  | DSDS=78.00 | EACS=82.67 | FMGS=69.00 | VS=67.6  | FCIR=48.51
  gracchi_brothers:     CPS=76.25  PROBABLE   | ICI=62.50 | NSI=39.25  | DSDS=46.25 | EACS=77.33 | FMGS=75.00 | VS=86.8  | FCIR=58.63
  jesus_nazareth:       CPS=26.75  POSSIBLE   | ICI=34.67 | NSI=63.75  | DSDS=61.75 | EACS=55.00 | FMGS=28.33 | VS=39.6  | FCIR=16.01
  joseph_smith:         CPS=31.50  POSSIBLE   | ICI=31.33 | NSI=67.50  | DSDS=68.00 | EACS=51.67 | FMGS=35.67 | VS=48.6  | FCIR=21.68
  mlk_assassination:    CPS=61.75  POSSIBLE   | ICI=70.00 | NSI=78.75  | DSDS=80.00 | EACS=78.33 | FMGS=61.67 | VS=67.0  | FCIR=45.96
  operation_mockingbird:CPS=79.00  PROBABLE   | ICI=69.50 | NSI=83.25  | DSDS=73.75 | EACS=70.00 | FMGS=79.00 | VS=83.0  | FCIR=64.54
  epstein_network:      CPS=68.25  POSSIBLE   | ICI=65.00 | NSI=73.00  | DSDS=70.75 | EACS=83.67 | FMGS=81.67 | VS=77.0  | FCIR=57.66
"""
from .models import (
    CNDFISRegistry, CaseRecord, ConspiracyArchetype,
    CPSRecord, ICIRecord, NSIRecord, DSDSRecord,
    EACSRecord, FMGSRecord, ValidationRecord,
)


def _seed_julius_caesar(r: CNDFISRegistry) -> None:
    case = CaseRecord(
        case_id="julius_caesar",
        name="Assassination of Julius Caesar",
        period="44 BCE",
        primary_archetype=ConspiracyArchetype.POLITICAL_ASSASSINATION,
        secondary_archetype=ConspiracyArchetype.ELITE_POWER_CONSOLIDATION,
        alleged_actors=["Brutus", "Cassius", "Senate Optimates", "Casca"],
        description=(
            "Documented senatorial conspiracy to prevent monarchical consolidation. "
            "Multiple surviving accounts, testimony chain, clear political motive."
        ),
    )
    cps = CPSRecord(
        verified_evidence=92.0, signal_convergence=88.0,
        actor_capability=95.0, incentive_strength=90.0,
        coincidence_penalty=8.0, contradiction_penalty=10.0,
    )
    ici = ICIRecord(media=55.0, courts=65.0, legislature=82.0,
                    executive=78.0, finance=72.0, intelligence=60.0)
    nsi = NSIRecord(coverage_drop=30.0, deplatforming_events=20.0,
                    discredit_campaigns=45.0, legal_pressure=55.0)
    dsds = DSDSRecord(coordinated_labeling=35.0, character_attacks=60.0,
                      narrative_ridicule=25.0, selective_amplification=40.0)
    eacs = EACSRecord(statistical_improbability=75.0, timing_clustering=88.0,
                      actor_overlap=92.0)
    fmgs = FMGSRecord(flow_density=85.0, beneficiary_clarity=90.0,
                      cross_event_linking=78.0)
    val = ValidationRecord(source_diversity=95.0, documentation_quality=92.0,
                           financial_linkage=85.0, physics_consistency=98.0,
                           narrative_independence=90.0)
    r.add(case, cps, ici, nsi, dsds, eacs, fmgs, val)


def _seed_jfk_assassination(r: CNDFISRegistry) -> None:
    case = CaseRecord(
        case_id="jfk_assassination",
        name="Assassination of JFK",
        period="1963",
        primary_archetype=ConspiracyArchetype.POLITICAL_ASSASSINATION,
        secondary_archetype=ConspiracyArchetype.NARRATIVE_SMEAR_CAMPAIGN,
        alleged_actors=["Lee Harvey Oswald", "Possible institutional actors", "CIA splinter groups"],
        description=(
            "HSCA (1979) concluded 'probable conspiracy'. Documented anomalies in "
            "autopsy, ballistics, and witness testimony. Warren Commission contested."
        ),
    )
    cps = CPSRecord(
        verified_evidence=78.0, signal_convergence=82.0,
        actor_capability=85.0, incentive_strength=88.0,
        coincidence_penalty=35.0, contradiction_penalty=28.0,
    )
    ici = ICIRecord(media=72.0, courts=58.0, legislature=65.0,
                    executive=70.0, finance=55.0, intelligence=80.0)
    nsi = NSIRecord(coverage_drop=70.0, deplatforming_events=65.0,
                    discredit_campaigns=82.0, legal_pressure=68.0)
    dsds = DSDSRecord(coordinated_labeling=75.0, character_attacks=80.0,
                      narrative_ridicule=85.0, selective_amplification=72.0)
    eacs = EACSRecord(statistical_improbability=88.0, timing_clustering=82.0,
                      actor_overlap=78.0)
    fmgs = FMGSRecord(flow_density=62.0, beneficiary_clarity=70.0,
                      cross_event_linking=75.0)
    val = ValidationRecord(source_diversity=72.0, documentation_quality=68.0,
                           financial_linkage=58.0, physics_consistency=75.0,
                           narrative_independence=65.0)
    r.add(case, cps, ici, nsi, dsds, eacs, fmgs, val)


def _seed_gracchi_brothers(r: CNDFISRegistry) -> None:
    case = CaseRecord(
        case_id="gracchi_brothers",
        name="Suppression of the Gracchi Brothers",
        period="133–121 BCE",
        primary_archetype=ConspiracyArchetype.ELITE_POWER_CONSOLIDATION,
        alleged_actors=["Scipio Nasica", "Senate Optimates", "Landed aristocracy"],
        description=(
            "Roman Senate orchestrated mob violence against land reformers Tiberius "
            "and Gaius Gracchus. Clear financial motive: preservation of ager publicus holdings."
        ),
    )
    cps = CPSRecord(
        verified_evidence=85.0, signal_convergence=80.0,
        actor_capability=88.0, incentive_strength=82.0,
        coincidence_penalty=12.0, contradiction_penalty=18.0,
    )
    ici = ICIRecord(media=38.0, courts=72.0, legislature=85.0,
                    executive=70.0, finance=68.0, intelligence=42.0)
    nsi = NSIRecord(coverage_drop=25.0, deplatforming_events=15.0,
                    discredit_campaigns=55.0, legal_pressure=62.0)
    dsds = DSDSRecord(coordinated_labeling=45.0, character_attacks=72.0,
                      narrative_ridicule=38.0, selective_amplification=30.0)
    eacs = EACSRecord(statistical_improbability=72.0, timing_clustering=78.0,
                      actor_overlap=82.0)
    fmgs = FMGSRecord(flow_density=75.0, beneficiary_clarity=82.0,
                      cross_event_linking=68.0)
    val = ValidationRecord(source_diversity=88.0, documentation_quality=85.0,
                           financial_linkage=78.0, physics_consistency=95.0,
                           narrative_independence=88.0)
    r.add(case, cps, ici, nsi, dsds, eacs, fmgs, val)


def _seed_jesus_nazareth(r: CNDFISRegistry) -> None:
    case = CaseRecord(
        case_id="jesus_nazareth",
        name="Trial and Execution of Jesus of Nazareth",
        period="~30 CE",
        primary_archetype=ConspiracyArchetype.RELIGIOUS_AUTHORITY_SUPPRESSION,
        alleged_actors=["Caiaphas", "Sanhedrin", "Pontius Pilate", "Roman client state"],
        description=(
            "Collaboration between Jewish temple authorities and Roman administration "
            "to suppress a destabilizing religious movement. Historical record is partial."
        ),
    )
    cps = CPSRecord(
        verified_evidence=35.0, signal_convergence=42.0,
        actor_capability=55.0, incentive_strength=70.0,
        coincidence_penalty=40.0, contradiction_penalty=55.0,
    )
    ici = ICIRecord(media=20.0, courts=45.0, legislature=38.0,
                    executive=50.0, finance=30.0, intelligence=25.0)
    nsi = NSIRecord(coverage_drop=60.0, deplatforming_events=45.0,
                    discredit_campaigns=70.0, legal_pressure=80.0)
    dsds = DSDSRecord(coordinated_labeling=55.0, character_attacks=82.0,
                      narrative_ridicule=68.0, selective_amplification=42.0)
    eacs = EACSRecord(statistical_improbability=52.0, timing_clustering=65.0,
                      actor_overlap=48.0)
    fmgs = FMGSRecord(flow_density=22.0, beneficiary_clarity=35.0,
                      cross_event_linking=28.0)
    val = ValidationRecord(source_diversity=42.0, documentation_quality=38.0,
                           financial_linkage=18.0, physics_consistency=55.0,
                           narrative_independence=45.0)
    r.add(case, cps, ici, nsi, dsds, eacs, fmgs, val)


def _seed_joseph_smith(r: CNDFISRegistry) -> None:
    case = CaseRecord(
        case_id="joseph_smith",
        name="Assassination of Joseph Smith",
        period="1844",
        primary_archetype=ConspiracyArchetype.RELIGIOUS_AUTHORITY_SUPPRESSION,
        secondary_archetype=ConspiracyArchetype.POLITICAL_ASSASSINATION,
        alleged_actors=["Warsaw Militia", "Anti-Mormon newspaper editors", "Illinois political faction"],
        description=(
            "Founder of Latter-day Saints killed while under state protection. "
            "Evidence of coordinated anti-Mormon political and media campaign precedes event."
        ),
    )
    cps = CPSRecord(
        verified_evidence=52.0, signal_convergence=48.0,
        actor_capability=45.0, incentive_strength=58.0,
        coincidence_penalty=35.0, contradiction_penalty=42.0,
    )
    ici = ICIRecord(media=30.0, courts=40.0, legislature=35.0,
                    executive=38.0, finance=25.0, intelligence=20.0)
    nsi = NSIRecord(coverage_drop=55.0, deplatforming_events=65.0,
                    discredit_campaigns=78.0, legal_pressure=72.0)
    dsds = DSDSRecord(coordinated_labeling=62.0, character_attacks=75.0,
                      narrative_ridicule=80.0, selective_amplification=55.0)
    eacs = EACSRecord(statistical_improbability=45.0, timing_clustering=58.0,
                      actor_overlap=52.0)
    fmgs = FMGSRecord(flow_density=30.0, beneficiary_clarity=42.0,
                      cross_event_linking=35.0)
    val = ValidationRecord(source_diversity=52.0, documentation_quality=48.0,
                           financial_linkage=28.0, physics_consistency=65.0,
                           narrative_independence=50.0)
    r.add(case, cps, ici, nsi, dsds, eacs, fmgs, val)


def _seed_mlk_assassination(r: CNDFISRegistry) -> None:
    case = CaseRecord(
        case_id="mlk_assassination",
        name="Assassination of Martin Luther King Jr.",
        period="1968",
        primary_archetype=ConspiracyArchetype.POLITICAL_ASSASSINATION,
        secondary_archetype=ConspiracyArchetype.NARRATIVE_SMEAR_CAMPAIGN,
        alleged_actors=["James Earl Ray", "Documented FBI COINTELPRO", "Unknown co-conspirators"],
        description=(
            "1999 civil trial (King family v. Jowers) returned verdict of conspiracy. "
            "FBI COINTELPRO documented extensive surveillance and harassment preceding event."
        ),
    )
    cps = CPSRecord(
        verified_evidence=65.0, signal_convergence=72.0,
        actor_capability=82.0, incentive_strength=78.0,
        coincidence_penalty=28.0, contradiction_penalty=22.0,
    )
    ici = ICIRecord(media=75.0, courts=62.0, legislature=68.0,
                    executive=72.0, finance=58.0, intelligence=85.0)
    nsi = NSIRecord(coverage_drop=80.0, deplatforming_events=72.0,
                    discredit_campaigns=88.0, legal_pressure=75.0)
    dsds = DSDSRecord(coordinated_labeling=82.0, character_attacks=85.0,
                      narrative_ridicule=78.0, selective_amplification=75.0)
    eacs = EACSRecord(statistical_improbability=75.0, timing_clustering=82.0,
                      actor_overlap=78.0)
    fmgs = FMGSRecord(flow_density=52.0, beneficiary_clarity=65.0,
                      cross_event_linking=68.0)
    val = ValidationRecord(source_diversity=68.0, documentation_quality=72.0,
                           financial_linkage=55.0, physics_consistency=78.0,
                           narrative_independence=62.0)
    r.add(case, cps, ici, nsi, dsds, eacs, fmgs, val)


def _seed_operation_mockingbird(r: CNDFISRegistry) -> None:
    case = CaseRecord(
        case_id="operation_mockingbird",
        name="Operation Mockingbird — CIA Media Influence",
        period="1950s–1970s",
        primary_archetype=ConspiracyArchetype.NARRATIVE_SMEAR_CAMPAIGN,
        secondary_archetype=ConspiracyArchetype.ELITE_POWER_CONSOLIDATION,
        alleged_actors=["CIA Directorate of Plans", "Allen Dulles", "Cord Meyer", "Media executives"],
        description=(
            "Church Committee (1975) confirmed CIA recruitment of journalists for "
            "domestic and international narrative control. Documented in congressional record."
        ),
    )
    cps = CPSRecord(
        verified_evidence=85.0, signal_convergence=78.0,
        actor_capability=92.0, incentive_strength=88.0,
        coincidence_penalty=12.0, contradiction_penalty=15.0,
    )
    ici = ICIRecord(media=92.0, courts=48.0, legislature=55.0,
                    executive=72.0, finance=62.0, intelligence=88.0)
    nsi = NSIRecord(coverage_drop=88.0, deplatforming_events=82.0,
                    discredit_campaigns=85.0, legal_pressure=78.0)
    dsds = DSDSRecord(coordinated_labeling=72.0, character_attacks=78.0,
                      narrative_ridicule=65.0, selective_amplification=80.0)
    eacs = EACSRecord(statistical_improbability=62.0, timing_clustering=70.0,
                      actor_overlap=78.0)
    fmgs = FMGSRecord(flow_density=80.0, beneficiary_clarity=85.0,
                      cross_event_linking=72.0)
    val = ValidationRecord(source_diversity=82.0, documentation_quality=85.0,
                           financial_linkage=78.0, physics_consistency=90.0,
                           narrative_independence=80.0)
    r.add(case, cps, ici, nsi, dsds, eacs, fmgs, val)


def _seed_epstein_network(r: CNDFISRegistry) -> None:
    case = CaseRecord(
        case_id="epstein_network",
        name="Epstein Intelligence & Financial Network",
        period="1980s–2019",
        primary_archetype=ConspiracyArchetype.FINANCIAL_MANIPULATION,
        secondary_archetype=ConspiracyArchetype.ELITE_POWER_CONSOLIDATION,
        alleged_actors=["Jeffrey Epstein", "Ghislaine Maxwell", "Les Wexner", "Unknown intelligence handlers"],
        description=(
            "Documented financial network with unexplained wealth sourcing, connections "
            "to multiple intelligence communities, and elite socialization structure. "
            "Epstein indicted 2019; died in custody under disputed circumstances."
        ),
    )
    cps = CPSRecord(
        verified_evidence=72.0, signal_convergence=68.0,
        actor_capability=88.0, incentive_strength=85.0,
        coincidence_penalty=22.0, contradiction_penalty=18.0,
    )
    ici = ICIRecord(media=68.0, courts=55.0, legislature=62.0,
                    executive=65.0, finance=82.0, intelligence=58.0)
    nsi = NSIRecord(coverage_drop=72.0, deplatforming_events=75.0,
                    discredit_campaigns=80.0, legal_pressure=65.0)
    dsds = DSDSRecord(coordinated_labeling=68.0, character_attacks=78.0,
                      narrative_ridicule=72.0, selective_amplification=65.0)
    eacs = EACSRecord(statistical_improbability=78.0, timing_clustering=85.0,
                      actor_overlap=88.0)
    fmgs = FMGSRecord(flow_density=85.0, beneficiary_clarity=78.0,
                      cross_event_linking=82.0)
    val = ValidationRecord(source_diversity=72.0, documentation_quality=78.0,
                           financial_linkage=85.0, physics_consistency=82.0,
                           narrative_independence=68.0)
    r.add(case, cps, ici, nsi, dsds, eacs, fmgs, val)


def populate_cndfis_registry(r: CNDFISRegistry) -> None:
    """Seed all 8 case profiles into the registry."""
    _seed_julius_caesar(r)
    _seed_jfk_assassination(r)
    _seed_gracchi_brothers(r)
    _seed_jesus_nazareth(r)
    _seed_joseph_smith(r)
    _seed_mlk_assassination(r)
    _seed_operation_mockingbird(r)
    _seed_epstein_network(r)
