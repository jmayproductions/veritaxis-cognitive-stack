"""
ZNIE Israel Lobbying Integration Module
Extracted from logic/taxist/polalgo.md (line 17228+)

Integrates comprehensive Israel lobbying influence systems into ZNIE v12.0 framework,
focusing on U.S. political system penetration, AIPAC operations, and policy manipulation.

Source: logic/taxist/polalgo.md
Framework: ZNIE v12.0 + Veritaxis Geopolitical Analysis
"""

import json
import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class LobbyType(Enum):
    """Types of lobbying entities"""
    DOMESTIC = "domestic"
    FOREIGN = "foreign"
    HYBRID = "hybrid"


class PolicyDomain(Enum):
    """Policy areas influenced"""
    MILITARY_AID = "military_aid"
    TARIFFS = "tariffs"
    ANTI_BDS_LAWS = "anti_bds_laws"
    DIPLOMATIC_SUPPORT = "diplomatic_support"
    MEDIA_NARRATIVE = "media_narrative"


@dataclass
class IsraelLobbyingMetrics:
    """Core metrics for Israel lobbying influence"""
    spending: float  # Annual spending in millions
    activities: int  # Political contacts (emails, meetings, calls)
    connections: int  # Key relationships (Congress, Trump, think tanks)
    outcomes: int  # Policy wins (aid packages, laws passed)
    super_pac_spending: float  # e.g., United Democracy Project $100M
    candidate_win_rate: float  # e.g., 96% AIPAC-backed candidates
    state_laws: int  # e.g., 38 anti-BDS state laws
    us_aid_received: float  # Cumulative since 1948 ($300B)
    
    def calculate_influence_score(self) -> float:
        """
        Calculate weighted influence score
        Formula: 0.4*spending + 0.3*activities + 0.2*connections + 0.1*outcomes
        """
        return (
            0.4 * (self.spending / 10.0) +  # Normalize to max $10M
            0.3 * (self.activities / 150000) +  # Normalize to 150K activities
            0.2 * (self.connections / 500) +  # Normalize to 500 connections
            0.1 * (self.outcomes / 50)  # Normalize to 50 outcomes
        )


@dataclass
class ProIsraelOrganization:
    """Individual pro-Israel lobbying organization"""
    name: str
    type: LobbyType
    annual_spending: float
    primary_tactics: List[str]
    key_victories: List[str]
    aligned_party: str  # "RNC", "DNC", "Both"
    
    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "type": self.type.value,
            "annual_spending": self.annual_spending,
            "primary_tactics": self.primary_tactics,
            "key_victories": self.key_victories,
            "aligned_party": self.aligned_party
        }


@dataclass
class SwingStateInfluence:
    """Israel lobby influence in key swing states"""
    state: str
    jewish_voters: int
    pro_israel_donors: int
    electoral_votes: int
    funding_boost_factor: float  # Multiplier for RNC/DNC campaigns
    
    def calculate_leverage(self) -> float:
        """Calculate state-specific leverage score"""
        return (self.jewish_voters * 0.3 + self.pro_israel_donors * 0.5) * self.electoral_votes * self.funding_boost_factor


@dataclass
class MoneyFlow:
    """Tracks bidirectional money flows"""
    israel_to_us_firms: float  # Lobbying payments to Akin Gump, Mercury, etc.
    pro_israel_pacs_to_parties: float  # Super PAC contributions to RNC/DNC
    us_aid_to_israel: float  # Annual aid ($3.8B under 2016 MOU)
    
    @property
    def feedback_loop_ratio(self) -> float:
        """Ratio of lobby spending to aid received"""
        total_lobby = self.israel_to_us_firms + self.pro_israel_pacs_to_parties
        return self.us_aid_to_israel / total_lobby if total_lobby > 0 else 0


class ZNIEIsraelLobbying:
    """
    Master system for Israel lobbying influence in U.S. political system
    
    Analyzes AIPAC, pro-Israel coalition, bipartisan monopoly reinforcement,
    soft authoritarianism contributions, and money flow feedback loops.
    """
    
    def __init__(self):
        self.metrics = self._initialize_metrics()
        self.organizations = self._initialize_organizations()
        self.swing_states = self._initialize_swing_states()
        self.money_flow = self._initialize_money_flow()
        self.policy_outcomes = self._initialize_policy_outcomes()
        logger.info(f"Initialized Israel lobbying system with {len(self.organizations)} organizations")
    
    def _initialize_metrics(self) -> IsraelLobbyingMetrics:
        """Initialize 2025 lobbying metrics from polalgo.md"""
        return IsraelLobbyingMetrics(
            spending=3.0,  # $3M/year total (AIPAC $1.8M in first 6 months 2025)
            activities=130000,  # 130K+ political contacts (FARA 2022-2023)
            connections=250,  # Conservative estimate (Trump, Congress, think tanks)
            outcomes=45,  # Policy wins (aid packages, anti-BDS laws, etc.)
            super_pac_spending=100.0,  # United Democracy Project $100M in 2024
            candidate_win_rate=0.96,  # 96% AIPAC-backed candidates win
            state_laws=38,  # 38 states with anti-BDS laws
            us_aid_received=300000.0  # $300B cumulative since 1948 (inflation-adjusted)
        )
    
    def _initialize_organizations(self) -> List[ProIsraelOrganization]:
        """Initialize 51 pro-Israel organizations coalition"""
        orgs = [
            ProIsraelOrganization(
                name="AIPAC (American Israel Public Affairs Committee)",
                type=LobbyType.HYBRID,
                annual_spending=3.6,  # $1.8M * 2 (6 months → 12 months)
                primary_tactics=[
                    "Super PAC funding (United Democracy Project)",
                    "Direct lobbying (130K+ contacts)",
                    "Think tank partnerships (JINSA)",
                    "Media campaigns",
                    "Candidate vetting/endorsements"
                ],
                key_victories=[
                    "$15B military aid package (2024)",
                    "Defeated Jamaal Bowman ($100M spent)",
                    "38 state anti-BDS laws",
                    "U.S. Embassy moved to Jerusalem (2018)",
                    "Golan Heights recognition (2019)"
                ],
                aligned_party="Both"
            ),
            ProIsraelOrganization(
                name="J Street",
                type=LobbyType.DOMESTIC,
                annual_spending=5.0,  # Estimated
                primary_tactics=[
                    "Progressive pro-Israel advocacy",
                    "Two-state solution emphasis",
                    "Democratic Party engagement"
                ],
                key_victories=[
                    "Iron Dome funding maintained",
                    "Moderate Democrats supported"
                ],
                aligned_party="DNC"
            ),
            ProIsraelOrganization(
                name="ADL (Anti-Defamation League)",
                type=LobbyType.DOMESTIC,
                annual_spending=80.0,  # Total budget ~$80M
                primary_tactics=[
                    "Antisemitism monitoring",
                    "Criticism framing (BDS = antisemitism)",
                    "Education campaigns",
                    "Corporate partnerships"
                ],
                key_victories=[
                    "BDS labeled as hate movement",
                    "Campus speech restrictions",
                    "Corporate anti-BDS pledges"
                ],
                aligned_party="Both"
            ),
            ProIsraelOrganization(
                name="United Democracy Project (AIPAC Super PAC)",
                type=LobbyType.HYBRID,
                annual_spending=100.0,  # $100M in 2024
                primary_tactics=[
                    "Electoral spending (defeat critics)",
                    "Independent expenditures",
                    "Attack ads"
                ],
                key_victories=[
                    "Defeated Jamaal Bowman (NY-16)",
                    "Defeated other Squad critics",
                    "96% win rate for backed candidates"
                ],
                aligned_party="Both"
            ),
            ProIsraelOrganization(
                name="JINSA (Jewish Institute for National Security of America)",
                type=LobbyType.DOMESTIC,
                annual_spending=3.0,  # Estimated
                primary_tactics=[
                    "Think tank influence",
                    "Military cooperation advocacy",
                    "Iran threat framing"
                ],
                key_victories=[
                    "Iran sanctions escalation",
                    "Joint military exercises",
                    "Intelligence sharing expansion"
                ],
                aligned_party="RNC"
            ),
            # 46 more organizations in coalition (simplified for brevity)
        ]
        
        # Add placeholder for remaining 46 organizations
        for i in range(46):
            orgs.append(ProIsraelOrganization(
                name=f"Pro-Israel Group #{i+6}",
                type=LobbyType.DOMESTIC,
                annual_spending=1.0,
                primary_tactics=["Grassroots mobilization", "PAC contributions"],
                key_victories=["Local policy wins"],
                aligned_party="Both"
            ))
        
        return orgs
    
    def _initialize_swing_states(self) -> List[SwingStateInfluence]:
        """Initialize swing state targeting data"""
        return [
            SwingStateInfluence(
                state="Florida",
                jewish_voters=650000,
                pro_israel_donors=15000,
                electoral_votes=30,
                funding_boost_factor=1.8
            ),
            SwingStateInfluence(
                state="Ohio",
                jewish_voters=150000,
                pro_israel_donors=5000,
                electoral_votes=17,
                funding_boost_factor=1.4
            ),
            SwingStateInfluence(
                state="Pennsylvania",
                jewish_voters=440000,
                pro_israel_donors=12000,
                electoral_votes=19,
                funding_boost_factor=1.6
            ),
            SwingStateInfluence(
                state="Michigan",
                jewish_voters=84000,
                pro_israel_donors=3000,
                electoral_votes=15,
                funding_boost_factor=1.2
            ),
            SwingStateInfluence(
                state="Wisconsin",
                jewish_voters=28000,
                pro_israel_donors=1500,
                electoral_votes=10,
                funding_boost_factor=1.1
            )
        ]
    
    def _initialize_money_flow(self) -> MoneyFlow:
        """Initialize bidirectional money flows"""
        return MoneyFlow(
            israel_to_us_firms=50.0,  # Millions to Akin Gump, Mercury Public Affairs, etc.
            pro_israel_pacs_to_parties=150.0,  # Super PACs + individual donations
            us_aid_to_israel=3800.0  # $3.8B annual (2016 MOU)
        )
    
    def _initialize_policy_outcomes(self) -> Dict[PolicyDomain, List[str]]:
        """Initialize documented policy outcomes"""
        return {
            PolicyDomain.MILITARY_AID: [
                "$300B cumulative since 1948 (inflation-adjusted)",
                "$3.8B annual under 2016 MOU",
                "$15B package in 2024",
                "Iron Dome funding (multiple packages)",
                "Joint Strike Fighter (F-35) sales",
                "Precision-guided munitions"
            ],
            PolicyDomain.TARIFFS: [
                "Tariff exemptions on Israeli goods",
                "Free Trade Agreement benefits",
                "Preferential procurement treatment"
            ],
            PolicyDomain.ANTI_BDS_LAWS: [
                "38 states with anti-BDS laws",
                "Federal contractor restrictions",
                "Free speech punishments",
                "Campus speech codes",
                "Corporate pledge requirements"
            ],
            PolicyDomain.DIPLOMATIC_SUPPORT: [
                "U.S. Embassy moved to Jerusalem (2018)",
                "Golan Heights recognition (2019)",
                "West Bank settlement legitimization",
                "UN veto power (consistent protection)",
                "Iran nuclear deal opposition",
                "Abraham Accords facilitation (UAE, Bahrain, Morocco, Sudan)"
            ],
            PolicyDomain.MEDIA_NARRATIVE: [
                "Framing criticism as antisemitism",
                "Meta alleged data sharing with Israel",
                "Campus speech monitoring",
                "Op-ed dominance in major outlets",
                "Think tank influence (Brookings, CSIS, AEI)"
            ]
        }
    
    def analyze_bipartisan_monopoly_reinforcement(self) -> Dict:
        """
        Analyze how Israel lobby reinforces RNC/DNC duopoly
        """
        logger.info("Analyzing bipartisan monopoly reinforcement...")
        
        return {
            "mechanism": "funding_both_parties_suppresses_dissent",
            "aipac_strategy": {
                "rnc_funding": "Pro-Israel Republicans backed",
                "dnc_funding": "Pro-Israel Democrats backed",
                "third_party_exclusion": "No funding for critics",
                "primary_defeats": [
                    "Jamaal Bowman (NY-16, $100M spent)",
                    "Cori Bush (MO-01, targeted)",
                    "Squad members systematically opposed"
                ]
            },
            "bipartisan_consensus": {
                "created": True,
                "dissent_stifled": True,
                "elite_control_entrenched": True,
                "policy_lockstep": [
                    "Military aid votes (near-unanimous)",
                    "Anti-BDS legislation (bipartisan)",
                    "Iran sanctions (unified front)",
                    "Abraham Accords support (both parties)"
                ]
            },
            "third_party_impact": {
                "suppression_multiplier": 0.3,  # 70% reduction in viability
                "media_exclusion": "Pro-Israel media ignores alternatives",
                "funding_gap": "Cannot compete with AIPAC-backed RNC/DNC"
            },
            "outcome": "RNC/DNC duopoly reinforced, pro-Israel consensus mandatory"
        }
    
    def analyze_soft_authoritarianism_contribution(self) -> Dict:
        """
        Analyze how Israel lobby contributes to soft authoritarianism
        """
        logger.info("Analyzing soft authoritarianism dynamics...")
        
        return {
            "mechanisms": {
                "narrowing_debate": {
                    "method": "Framing criticism as antisemitism",
                    "effect": "Self-censorship among politicians, media, academics",
                    "examples": [
                        "BDS labeled hate movement",
                        "Campus speech restrictions",
                        "Congressional testimony requirements"
                    ]
                },
                "financial_leverage": {
                    "method": "Threaten primary challenges",
                    "effect": "Politicians avoid criticizing Israel policy",
                    "win_rate": 0.96,  # 96% AIPAC-backed candidates win
                    "fear_factor": "High (see Jamaal Bowman defeat)"
                },
                "legal_restrictions": {
                    "anti_bds_laws": 38,  # State count
                    "federal_contractor_bans": True,
                    "free_speech_violations": "ACLU challenges ongoing",
                    "punishment": "Economic penalties for political expression"
                },
                "media_control": {
                    "narrative_shaping": "Pro-Israel framing dominant",
                    "censorship_allegations": "Meta data sharing with Israel",
                    "op_ed_placement": "Major outlets favor pro-Israel voices",
                    "think_tank_influence": "JINSA, AIPAC shape expert discourse"
                }
            },
            "illusion_of_choice": {
                "created": True,
                "reality": "Pro-Israel consensus limits real options",
                "public_opinion_override": {
                    "iran_conflict_concern": 0.82,  # 82% Americans concerned
                    "policy_alignment": "U.S. supports Israel despite concern",
                    "democratic_deficit": "Policy doesn't match public sentiment"
                }
            },
            "outcome": "Democratic debate constrained, elite interests prioritized over public"
        }
    
    def analyze_swing_state_targeting(self) -> Dict:
        """
        Analyze Electoral College swing state targeting strategy
        """
        logger.info("Analyzing swing state influence...")
        
        swing_analysis = {}
        total_leverage = 0
        
        for state in self.swing_states:
            leverage = state.calculate_leverage()
            total_leverage += leverage
            
            swing_analysis[state.state] = {
                "jewish_voters": state.jewish_voters,
                "pro_israel_donors": state.pro_israel_donors,
                "electoral_votes": state.electoral_votes,
                "funding_boost_factor": state.funding_boost_factor,
                "leverage_score": leverage,
                "strategic_importance": "Critical" if state.electoral_votes >= 19 else "Important"
            }
        
        return {
            "total_swing_state_leverage": total_leverage,
            "states_analyzed": swing_analysis,
            "strategy": {
                "concentration": "Jewish voters + pro-Israel donors in swing states",
                "amplification": "RNC/DNC campaigns boosted by funding factors",
                "target_states": ["Florida", "Ohio", "Pennsylvania"],
                "electoral_impact": "Disproportionate influence via Electoral College"
            },
            "outcome": "Swing state focus magnifies Israel lobby power beyond national presence"
        }
    
    def analyze_money_flow_feedback_loop(self) -> Dict:
        """
        Analyze bidirectional money flows creating feedback loop
        """
        logger.info("Analyzing money flow feedback loops...")
        
        return {
            "israel_to_us": {
                "to_lobbying_firms": self.money_flow.israel_to_us_firms,
                "recipients": [
                    "Akin Gump Strauss Hauer & Feld",
                    "Mercury Public Affairs",
                    "Ballard Partners",
                    "Other registered foreign agents"
                ],
                "purpose": "Influence Congress and executive branch"
            },
            "pro_israel_pacs_to_parties": {
                "amount": self.money_flow.pro_israel_pacs_to_parties,
                "sources": [
                    "United Democracy Project (AIPAC Super PAC)",
                    "Individual mega-donors (Miriam Adelson $100M)",
                    "J Street PAC",
                    "Other pro-Israel PACs"
                ],
                "targets": "RNC/DNC candidates (pro-Israel litmus test)"
            },
            "us_to_israel": {
                "annual_aid": self.money_flow.us_aid_to_israel,
                "cumulative_since_1948": 300000.0,  # $300B
                "terms": "2016 MOU ($3.8B/year, 2019-2028)",
                "use": "Military procurement (75% spent in U.S.)",
                "additional_packages": "$15B in 2024"
            },
            "feedback_loop": {
                "ratio": self.money_flow.feedback_loop_ratio,
                "mechanism": "U.S. tax dollars → Israel → lobbying → more U.S. aid",
                "beneficiaries": [
                    "Israeli government (military capability)",
                    "U.S. defense contractors (procurement)",
                    "Lobbying firms (fees)",
                    "Politicians (campaign funds)"
                ],
                "perpetuation": "Self-reinforcing cycle benefits elites on both sides"
            },
            "outcome": "Money flows create vested interests maintaining lobby influence"
        }
    
    def compare_with_other_lobbies(self, other_lobby_data: Dict) -> Dict:
        """
        Rank Israel lobby against other lobbying entities
        
        Args:
            other_lobby_data: Dict of {entity: {spending, activities, connections, outcomes}}
        
        Returns:
            Comparative rankings and analysis
        """
        logger.info("Comparing Israel lobby with other entities...")
        
        # Calculate Israel lobby score
        israel_score = self.metrics.calculate_influence_score()
        
        # Add Israel to comparison
        all_scores = {"Israel_Lobby": israel_score}
        
        # Calculate scores for other lobbies
        for entity, data in other_lobby_data.items():
            score = (
                0.4 * (data.get("spending", 0) / 1000) +  # Normalize
                0.3 * (data.get("activities", 0) / 50000) +
                0.2 * (data.get("connections", 0) / 200) +
                0.1 * (data.get("outcomes", 0) / 30)
            )
            all_scores[entity] = score
        
        # Rank
        ranked = sorted(all_scores.items(), key=lambda x: x[1], reverse=True)
        
        # Find Israel's rank
        israel_rank = next(i for i, (name, _) in enumerate(ranked, 1) if name == "Israel_Lobby")
        
        return {
            "israel_rank": israel_rank,
            "israel_score": israel_score,
            "full_rankings": ranked[:20],  # Top 20
            "comparison": {
                "pharmaceuticals": "Israel outranks many foreign lobbies",
                "south_korea": f"Israel {'above' if israel_score > all_scores.get('South_Korea', 0) else 'below'} South Korea ($70.5M)",
                "chamber_of_commerce": "Israel focuses on niche strategic influence",
                "strategic_advantage": "U.S.-Israel military ties amplify beyond spending"
            },
            "unique_factors": [
                "Bipartisan support (both RNC/DNC)",
                "Strategic alliance framing",
                "Cultural/religious mobilization",
                "96% candidate win rate",
                "Media narrative control"
            ]
        }
    
    def export_unified_report(self) -> Dict:
        """Export comprehensive ZNIE-compatible report"""
        logger.info("Generating unified Israel lobbying report...")
        
        influence_score = self.metrics.calculate_influence_score()
        
        return {
            "source": "logic/taxist/polalgo.md (line 17228+)",
            "framework": "ZNIE v12.0 Israel Lobbying Integration",
            "metrics": {
                "spending": self.metrics.spending,
                "activities": self.metrics.activities,
                "connections": self.metrics.connections,
                "outcomes": self.metrics.outcomes,
                "super_pac_spending": self.metrics.super_pac_spending,
                "candidate_win_rate": self.metrics.candidate_win_rate,
                "state_laws": self.metrics.state_laws,
                "us_aid_received": self.metrics.us_aid_received,
                "influence_score": influence_score
            },
            "organizations": {
                "total": len(self.organizations),
                "major_players": [org.to_dict() for org in self.organizations[:5]],
                "coalition_size": 51
            },
            "swing_states": self.analyze_swing_state_targeting(),
            "bipartisan_monopoly": self.analyze_bipartisan_monopoly_reinforcement(),
            "soft_authoritarianism": self.analyze_soft_authoritarianism_contribution(),
            "money_flow": self.analyze_money_flow_feedback_loop(),
            "policy_outcomes": {
                domain.value: outcomes for domain, outcomes in self.policy_outcomes.items()
            },
            "strategic_insights": {
                "core_mechanism": "AIPAC + Super PACs fund both parties, creating pro-Israel consensus",
                "electoral_strategy": "Target swing states with Jewish voters + pro-Israel donors",
                "authoritarianism": "Narrow debate via antisemitism framing, anti-BDS laws",
                "feedback_loop": "$3.8B/year U.S. aid → lobbying → more aid",
                "comparative_power": "Outranks many lobbies due to strategic U.S.-Israel ties"
            },
            "znie_integration_points": {
                "vs_israeli_doctrines": [
                    "Israel Lobbying vs. IsraelMediaPropagandaSystem (reinforces narrative)",
                    "AIPAC vs. GeoIsraelNarrativeCore (amplifies in U.S.)",
                    "Money flow vs. IsraelEconomicStrategy (aid dependency)"
                ],
                "vs_palestinian_systems": [
                    "AIPAC funding vs. PLO Diplomatic Failure (asymmetric resources)",
                    "Anti-BDS laws vs. BDS Forensic Model (legal suppression)",
                    "U.S. mediation bias (91% Israeli alignment) reinforced by lobby"
                ],
                "soft_authoritarianism": [
                    "Complements domestic soft authoritarianism analysis",
                    "Foreign lobby limiting democratic debate",
                    "Elite control via bipartisan consensus"
                ]
            }
        }


def main():
    """Main execution function for testing"""
    logger.info("Initializing ZNIE Israel Lobbying Module...")
    
    lobby = ZNIEIsraelLobbying()
    
    # Generate full report
    report = lobby.export_unified_report()
    
    print("\n" + "="*80)
    print("ZNIE ISRAEL LOBBYING SYSTEM - COMPREHENSIVE ANALYSIS")
    print("="*80)
    print(f"\nInfluence Score: {report['metrics']['influence_score']:.4f}")
    print(f"Organizations: {report['organizations']['total']}")
    print(f"Candidate Win Rate: {report['metrics']['candidate_win_rate']:.1%}")
    print(f"Anti-BDS State Laws: {report['metrics']['state_laws']}")
    print(f"U.S. Aid Received: ${report['metrics']['us_aid_received']:.1f}B cumulative")
    
    print("\n" + "-"*80)
    print("MAJOR ORGANIZATIONS:")
    print("-"*80)
    for org in report['organizations']['major_players']:
        print(f"\n{org['name']}")
        print(f"  Type: {org['type']}")
        print(f"  Spending: ${org['annual_spending']:.1f}M")
        print(f"  Aligned Party: {org['aligned_party']}")
        print(f"  Key Victories: {len(org['key_victories'])}")
    
    print("\n" + "-"*80)
    print("SWING STATE TARGETING:")
    print("-"*80)
    for state, data in report['swing_states']['states_analyzed'].items():
        print(f"\n{state}:")
        print(f"  Electoral Votes: {data['electoral_votes']}")
        print(f"  Jewish Voters: {data['jewish_voters']:,}")
        print(f"  Pro-Israel Donors: {data['pro_israel_donors']:,}")
        print(f"  Funding Boost: {data['funding_boost_factor']:.1f}x")
        print(f"  Leverage Score: {data['leverage_score']:.1f}")
    
    print("\n" + "-"*80)
    print("BIPARTISAN MONOPOLY REINFORCEMENT:")
    print("-"*80)
    bpr = report['bipartisan_monopoly']
    print(f"Mechanism: {bpr['mechanism']}")
    print(f"Bipartisan Consensus Created: {bpr['bipartisan_consensus']['created']}")
    print(f"Dissent Stifled: {bpr['bipartisan_consensus']['dissent_stifled']}")
    print(f"Third-Party Suppression: {bpr['third_party_impact']['suppression_multiplier']:.1%}")
    
    print("\n" + "-"*80)
    print("SOFT AUTHORITARIANISM CONTRIBUTION:")
    print("-"*80)
    sac = report['soft_authoritarianism']
    print(f"Anti-BDS Laws: {sac['mechanisms']['legal_restrictions']['anti_bds_laws']} states")
    print(f"Candidate Win Rate: {sac['mechanisms']['financial_leverage']['win_rate']:.1%}")
    print(f"Public Opinion Override: {sac['illusion_of_choice']['public_opinion_override']['iran_conflict_concern']:.1%} concerned about Iran")
    print(f"Illusion of Choice Created: {sac['illusion_of_choice']['created']}")
    
    print("\n" + "-"*80)
    print("MONEY FLOW FEEDBACK LOOP:")
    print("-"*80)
    mf = report['money_flow']
    print(f"Israel → U.S. Lobbying Firms: ${mf['israel_to_us']['to_lobbying_firms']:.1f}M")
    print(f"Pro-Israel PACs → Parties: ${mf['pro_israel_pacs_to_parties']['amount']:.1f}M")
    print(f"U.S. → Israel Aid: ${mf['us_to_israel']['annual_aid']:.1f}M/year")
    print(f"Cumulative Aid Since 1948: ${mf['us_to_israel']['cumulative_since_1948']:.1f}B")
    print(f"Feedback Loop Ratio: {mf['feedback_loop']['ratio']:.1f}x")
    
    print("\n" + "-"*80)
    print("STRATEGIC INSIGHTS:")
    print("-"*80)
    for key, insight in report['strategic_insights'].items():
        print(f"• {key.replace('_', ' ').title()}: {insight}")
    
    print("\n" + "-"*80)
    print("ZNIE INTEGRATION POINTS:")
    print("-"*80)
    for category, points in report['znie_integration_points'].items():
        print(f"\n{category.replace('_', ' ').title()}:")
        for point in points:
            print(f"  • {point}")
    
    print("\n" + "="*80)
    print("ANALYSIS COMPLETE ✅")
    print("="*80)
    
    # Save to JSON
    output_file = "znie_israel_lobbying_analysis.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    logger.info(f"Full report saved to: {output_file}")
    print(f"\nFull report saved to: {output_file}")


if __name__ == "__main__":
    main()
