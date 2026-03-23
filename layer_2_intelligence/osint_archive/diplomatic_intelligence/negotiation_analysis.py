"""
Negotiation Analysis - Diplomatic Intelligence Module

Analyzes diplomatic negotiations including:
- Bargaining tactics and strategies
- Power dynamics between negotiating parties
- Protocol compliance and violations
- Negotiation outcomes and assessment
- Tactical pattern recognition

Based on SAGE Handbook of Diplomacy (43 negotiation mentions, 21 statecraft)
"""

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import List, Dict, Optional, Set
import json


class NegotiationType(Enum):
    """Types of diplomatic negotiations"""
    BILATERAL = "bilateral"
    MULTILATERAL = "multilateral"
    SUMMIT = "summit"
    TREATY = "treaty"
    TRADE = "trade"
    SECURITY = "security"
    CRISIS = "crisis"
    PROTOCOL = "protocol"


class BargainingStrategy(Enum):
    """Bargaining strategies used in negotiations"""
    COMPETITIVE = "competitive"
    COLLABORATIVE = "collaborative"
    COMPROMISE = "compromise"
    DELAY = "delay"
    LINKAGE = "linkage"
    COERCION = "coercion"
    PERSUASION = "persuasion"
    THREAT = "threat"


class PowerBalance(Enum):
    """Power dynamics between negotiating parties"""
    EQUAL = "equal"
    ASYMMETRIC_MAJOR = "asymmetric_major"
    ASYMMETRIC_MINOR = "asymmetric_minor"
    HEGEMONIC = "hegemonic"
    MULTIPOWER = "multipower"


class OutcomeType(Enum):
    """Types of negotiation outcomes"""
    AGREEMENT = "agreement"
    STALEMATE = "stalemate"
    BREAKDOWN = "breakdown"
    PARTIAL = "partial"
    DEFERRED = "deferred"


class ComplianceLevel(Enum):
    """Protocol compliance levels"""
    FULL = "full"
    SUBSTANTIAL = "substantial"
    PARTIAL = "partial"
    MINIMAL = "minimal"
    VIOLATION = "violation"


@dataclass
class BargainingTactic:
    """Individual bargaining tactic used in negotiation"""
    tactic_type: BargainingStrategy
    timestamp: datetime
    actor: str
    target: Optional[str]
    description: str
    effectiveness: Decimal  # 0-100%
    response: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            'tactic_type': self.tactic_type.value,
            'timestamp': self.timestamp.isoformat(),
            'actor': self.actor,
            'target': self.target,
            'description': self.description,
            'effectiveness': float(self.effectiveness),
            'response': self.response
        }


@dataclass
class PowerDynamics:
    """Power dynamics analysis in negotiation"""
    balance: PowerBalance
    power_sources: Dict[str, List[str]]  # Actor -> power sources
    leverage_points: List[str]
    dependency_map: Dict[str, str]  # Weaker -> Stronger
    power_shift_moments: List[Dict]
    asymmetry_score: Decimal  # 0-100, higher = more asymmetric
    
    def identify_leverage(self, actor: str) -> List[str]:
        """Identify leverage points for specific actor"""
        return self.power_sources.get(actor, [])
    
    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            'balance': self.balance.value,
            'power_sources': self.power_sources,
            'leverage_points': self.leverage_points,
            'dependency_map': self.dependency_map,
            'power_shift_moments': self.power_shift_moments,
            'asymmetry_score': float(self.asymmetry_score)
        }


@dataclass
class ProtocolCompliance:
    """Protocol compliance analysis"""
    compliance_level: ComplianceLevel
    violations: List[str]
    protocol_type: str
    timestamp: datetime
    severity: Decimal  # 0-100
    diplomatic_cost: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            'compliance_level': self.compliance_level.value,
            'violations': self.violations,
            'protocol_type': self.protocol_type,
            'timestamp': self.timestamp.isoformat(),
            'severity': float(self.severity),
            'diplomatic_cost': self.diplomatic_cost
        }


@dataclass
class NegotiationOutcome:
    """Negotiation outcome assessment"""
    outcome_type: OutcomeType
    agreement_text: Optional[str]
    winners: List[str]
    losers: List[str]
    concessions: Dict[str, List[str]]  # Actor -> concessions made
    gains: Dict[str, List[str]]  # Actor -> gains achieved
    overall_success: Decimal  # 0-100%
    durability_assessment: str
    implementation_likelihood: Decimal  # 0-100%
    
    def calculate_win_loss_ratio(self, actor: str) -> Decimal:
        """Calculate win/loss ratio for specific actor"""
        wins = len(self.gains.get(actor, []))
        losses = len(self.concessions.get(actor, []))
        if losses == 0:
            return Decimal('100.0')
        return Decimal(str(wins / losses * 100))
    
    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            'outcome_type': self.outcome_type.value,
            'agreement_text': self.agreement_text,
            'winners': self.winners,
            'losers': self.losers,
            'concessions': self.concessions,
            'gains': self.gains,
            'overall_success': float(self.overall_success),
            'durability_assessment': self.durability_assessment,
            'implementation_likelihood': float(self.implementation_likelihood)
        }


@dataclass
class NegotiationContext:
    """Complete negotiation context and analysis"""
    negotiation_id: str
    negotiation_type: NegotiationType
    participants: List[str]
    topic: str
    start_time: datetime
    end_time: Optional[datetime]
    location: str
    tactics: List[BargainingTactic] = field(default_factory=list)
    power_dynamics: Optional[PowerDynamics] = None
    protocol_compliance: List[ProtocolCompliance] = field(default_factory=list)
    outcome: Optional[NegotiationOutcome] = None
    
    def add_tactic(self, tactic: BargainingTactic):
        """Add observed bargaining tactic"""
        self.tactics.append(tactic)
    
    def get_tactic_frequency(self) -> Dict[str, int]:
        """Get frequency of different tactics used"""
        freq = {}
        for tactic in self.tactics:
            tactic_name = tactic.tactic_type.value
            freq[tactic_name] = freq.get(tactic_name, 0) + 1
        return freq
    
    def get_most_effective_tactics(self, top_n: int = 3) -> List[BargainingTactic]:
        """Get most effective tactics used"""
        sorted_tactics = sorted(self.tactics, key=lambda t: t.effectiveness, reverse=True)
        return sorted_tactics[:top_n]
    
    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            'negotiation_id': self.negotiation_id,
            'negotiation_type': self.negotiation_type.value,
            'participants': self.participants,
            'topic': self.topic,
            'start_time': self.start_time.isoformat(),
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'location': self.location,
            'tactics': [t.to_dict() for t in self.tactics],
            'power_dynamics': self.power_dynamics.to_dict() if self.power_dynamics else None,
            'protocol_compliance': [p.to_dict() for p in self.protocol_compliance],
            'outcome': self.outcome.to_dict() if self.outcome else None
        }


class NegotiationAnalyzer:
    """
    Analyzes diplomatic negotiations for tactics, power dynamics, and outcomes
    
    Capabilities:
    - Identify bargaining tactics and strategies
    - Assess power dynamics and leverage
    - Track protocol compliance
    - Evaluate negotiation outcomes
    - Pattern recognition across multiple negotiations
    """
    
    def __init__(self):
        """Initialize negotiation analyzer"""
        self.negotiations: Dict[str, NegotiationContext] = {}
    
    def analyze_negotiation(
        self,
        negotiation_id: str,
        participants: List[str],
        topic: str,
        negotiation_type: NegotiationType,
        location: str,
        transcript: Optional[str] = None
    ) -> NegotiationContext:
        """
        Analyze diplomatic negotiation
        
        Args:
            negotiation_id: Unique identifier
            participants: List of participating entities
            topic: Negotiation topic
            negotiation_type: Type of negotiation
            location: Negotiation location
            transcript: Optional negotiation transcript
        
        Returns:
            NegotiationContext with analysis
        """
        context = NegotiationContext(
            negotiation_id=negotiation_id,
            negotiation_type=negotiation_type,
            participants=participants,
            topic=topic,
            start_time=datetime.now(),
            end_time=None,
            location=location
        )
        
        # Analyze transcript if provided
        if transcript:
            self._analyze_transcript(context, transcript)
        
        # Assess power dynamics
        context.power_dynamics = self._assess_power_dynamics(participants)
        
        self.negotiations[negotiation_id] = context
        return context
    
    def _analyze_transcript(self, context: NegotiationContext, transcript: str):
        """Analyze negotiation transcript for tactics"""
        # Pattern recognition for different tactics
        tactic_patterns = {
            BargainingStrategy.THREAT: ['unless', 'or else', 'consequences', 'warning'],
            BargainingStrategy.PERSUASION: ['benefit', 'mutual', 'cooperation', 'together'],
            BargainingStrategy.DELAY: ['postpone', 'defer', 'more time', 'reconsider'],
            BargainingStrategy.LINKAGE: ['connected', 'package', 'broader', 'related'],
            BargainingStrategy.COERCION: ['must', 'require', 'demand', 'insist'],
        }
        
        transcript_lower = transcript.lower()
        for strategy, keywords in tactic_patterns.items():
            for keyword in keywords:
                if keyword in transcript_lower:
                    # Create tactic entry
                    tactic = BargainingTactic(
                        tactic_type=strategy,
                        timestamp=datetime.now(),
                        actor=context.participants[0],  # Simplified
                        target=context.participants[1] if len(context.participants) > 1 else None,
                        description=f"Used {strategy.value} tactic with keyword '{keyword}'",
                        effectiveness=Decimal('75.0')  # Placeholder
                    )
                    context.add_tactic(tactic)
    
    def _assess_power_dynamics(self, participants: List[str]) -> PowerDynamics:
        """Assess power dynamics between participants"""
        # Simplified power assessment
        power_sources = {
            participants[0]: ['economic leverage', 'military capability', 'diplomatic standing'],
        }
        
        if len(participants) > 1:
            power_sources[participants[1]] = ['regional influence', 'resource control']
        
        return PowerDynamics(
            balance=PowerBalance.ASYMMETRIC_MAJOR if len(participants) == 2 else PowerBalance.MULTIPOWER,
            power_sources=power_sources,
            leverage_points=['trade access', 'security guarantees', 'international recognition'],
            dependency_map={},
            power_shift_moments=[],
            asymmetry_score=Decimal('65.0')
        )
    
    def track_protocol_compliance(
        self,
        negotiation_id: str,
        protocol_type: str,
        violations: List[str],
        severity: Decimal
    ):
        """Track protocol compliance/violations"""
        if negotiation_id not in self.negotiations:
            return
        
        compliance_level = ComplianceLevel.FULL
        if violations:
            if severity > Decimal('70'):
                compliance_level = ComplianceLevel.VIOLATION
            elif severity > Decimal('50'):
                compliance_level = ComplianceLevel.MINIMAL
            elif severity > Decimal('30'):
                compliance_level = ComplianceLevel.PARTIAL
            else:
                compliance_level = ComplianceLevel.SUBSTANTIAL
        
        compliance = ProtocolCompliance(
            compliance_level=compliance_level,
            violations=violations,
            protocol_type=protocol_type,
            timestamp=datetime.now(),
            severity=severity,
            diplomatic_cost="Moderate reputational damage" if violations else None
        )
        
        self.negotiations[negotiation_id].protocol_compliance.append(compliance)
    
    def record_outcome(
        self,
        negotiation_id: str,
        outcome_type: OutcomeType,
        agreement_text: Optional[str] = None,
        winners: Optional[List[str]] = None,
        losers: Optional[List[str]] = None
    ):
        """Record negotiation outcome"""
        if negotiation_id not in self.negotiations:
            return
        
        context = self.negotiations[negotiation_id]
        context.end_time = datetime.now()
        
        outcome = NegotiationOutcome(
            outcome_type=outcome_type,
            agreement_text=agreement_text,
            winners=winners or [],
            losers=losers or [],
            concessions={},
            gains={},
            overall_success=Decimal('80.0') if outcome_type == OutcomeType.AGREEMENT else Decimal('30.0'),
            durability_assessment="High durability expected" if outcome_type == OutcomeType.AGREEMENT else "Uncertain",
            implementation_likelihood=Decimal('85.0') if outcome_type == OutcomeType.AGREEMENT else Decimal('40.0')
        )
        
        context.outcome = outcome
    
    def compare_negotiations(self, negotiation_ids: List[str]) -> Dict:
        """Compare multiple negotiations"""
        negotiations = [self.negotiations[nid] for nid in negotiation_ids if nid in self.negotiations]
        
        if not negotiations:
            return {}
        
        return {
            'total_negotiations': len(negotiations),
            'success_rate': sum(1 for n in negotiations if n.outcome and n.outcome.outcome_type == OutcomeType.AGREEMENT) / len(negotiations),
            'common_tactics': self._identify_common_tactics(negotiations),
            'average_duration': self._calculate_average_duration(negotiations),
            'protocol_violations': sum(len(n.protocol_compliance) for n in negotiations)
        }
    
    def _identify_common_tactics(self, negotiations: List[NegotiationContext]) -> Dict[str, int]:
        """Identify commonly used tactics across negotiations"""
        all_tactics = {}
        for negotiation in negotiations:
            freq = negotiation.get_tactic_frequency()
            for tactic, count in freq.items():
                all_tactics[tactic] = all_tactics.get(tactic, 0) + count
        return all_tactics
    
    def _calculate_average_duration(self, negotiations: List[NegotiationContext]) -> float:
        """Calculate average negotiation duration"""
        durations = []
        for negotiation in negotiations:
            if negotiation.end_time:
                duration = (negotiation.end_time - negotiation.start_time).total_seconds()
                durations.append(duration)
        
        if not durations:
            return 0.0
        
        return sum(durations) / len(durations) / 3600  # Convert to hours
    
    def to_json(self, negotiation_id: str) -> str:
        """Export negotiation analysis to JSON"""
        if negotiation_id not in self.negotiations:
            return "{}"
        
        return json.dumps(self.negotiations[negotiation_id].to_dict(), indent=2)


# Demo function
def demonstrate_negotiation_analysis():
    """Demonstrate negotiation analysis capabilities"""
    print("="*80)
    print("NEGOTIATION ANALYSIS DEMONSTRATION")
    print("="*80)
    
    analyzer = NegotiationAnalyzer()
    
    # Analyze G7 Summit negotiation
    transcript = """
    We must work together on climate policy. Unless we reach agreement, 
    the consequences will be severe. This is connected to broader trade issues.
    We demand immediate action on carbon emissions.
    """
    
    context = analyzer.analyze_negotiation(
        negotiation_id="G7_CLIMATE_2025",
        participants=["United States", "European Union", "China"],
        topic="Climate Policy Framework",
        negotiation_type=NegotiationType.MULTILATERAL,
        location="Brussels",
        transcript=transcript
    )
    
    print(f"\nNegotiation: {context.negotiation_id}")
    print(f"Type: {context.negotiation_type.value}")
    print(f"Participants: {', '.join(context.participants)}")
    print(f"Topic: {context.topic}")
    
    print(f"\nTactics Identified: {len(context.tactics)}")
    for tactic in context.tactics[:3]:
        print(f"  - {tactic.tactic_type.value}: {tactic.description}")
    
    if context.power_dynamics:
        print(f"\nPower Dynamics:")
        print(f"  Balance: {context.power_dynamics.balance.value}")
        print(f"  Asymmetry Score: {context.power_dynamics.asymmetry_score}%")
        print(f"  Leverage Points: {len(context.power_dynamics.leverage_points)}")
    
    # Track protocol compliance
    analyzer.track_protocol_compliance(
        "G7_CLIMATE_2025",
        "Vienna Convention on Diplomatic Relations",
        ["Minor procedural irregularity"],
        Decimal('25.0')
    )
    
    print(f"\nProtocol Compliance: {len(context.protocol_compliance)} checks")
    for compliance in context.protocol_compliance:
        print(f"  - {compliance.protocol_type}: {compliance.compliance_level.value}")
    
    # Record outcome
    analyzer.record_outcome(
        "G7_CLIMATE_2025",
        OutcomeType.AGREEMENT,
        "Brussels Climate Accord 2025",
        winners=["European Union", "United States"],
        losers=[]
    )
    
    if context.outcome:
        print(f"\nOutcome:")
        print(f"  Type: {context.outcome.outcome_type.value}")
        print(f"  Agreement: {context.outcome.agreement_text}")
        print(f"  Success Rate: {context.outcome.overall_success}%")
        print(f"  Implementation Likelihood: {context.outcome.implementation_likelihood}%")
    
    print("\n" + "="*80)
    print("Negotiation analysis operational - diplomatic tactics identified")
    print("="*80)


if __name__ == "__main__":
    demonstrate_negotiation_analysis()
