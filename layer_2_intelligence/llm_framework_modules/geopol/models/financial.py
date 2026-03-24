"""
Financial Data Models
====================

Models for financial analysis, banking networks, and illicit flows.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any
from enum import Enum


class FinancialRiskLevel(Enum):
    """Financial risk classification"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class FlowType(Enum):
    """Types of financial flows"""
    LEGITIMATE = "legitimate"
    SUSPICIOUS = "suspicious"
    ILLICIT = "illicit"
    SANCTIONED = "sanctioned"


@dataclass
class BankingInstitution:
    """Banking institution data"""
    name: str
    country: str
    swift_code: Optional[str] = None
    institution_type: str = "commercial"  # commercial, central, investment, offshore
    risk_rating: FinancialRiskLevel = FinancialRiskLevel.MEDIUM
    aml_compliance_score: Optional[float] = None  # 0-100
    sanctions_violations: int = 0
    correspondent_banks: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "country": self.country,
            "swift_code": self.swift_code,
            "institution_type": self.institution_type,
            "risk_rating": self.risk_rating.value,
            "aml_compliance_score": self.aml_compliance_score,
            "sanctions_violations": self.sanctions_violations,
            "correspondent_banks": self.correspondent_banks
        }


@dataclass
class BankingNetwork:
    """Network of banking institutions and relationships"""
    entity_name: str
    institutions: List[BankingInstitution] = field(default_factory=list)
    correspondent_relationships: Dict[str, List[str]] = field(default_factory=dict)
    offshore_presence: List[str] = field(default_factory=list)  # Jurisdictions
    
    # Network metrics
    network_centrality: Optional[float] = None
    connectivity_score: Optional[float] = None
    offshore_exposure: float = 0.0
    
    def add_institution(self, institution: BankingInstitution):
        """Add banking institution to network"""
        self.institutions.append(institution)
    
    def get_high_risk_institutions(self) -> List[BankingInstitution]:
        """Get institutions with high/critical risk"""
        return [
            inst for inst in self.institutions
            if inst.risk_rating in [FinancialRiskLevel.HIGH, FinancialRiskLevel.CRITICAL]
        ]
    
    def calculate_network_risk(self) -> float:
        """Calculate overall network risk score (0-100)"""
        if not self.institutions:
            return 0.0
        
        risk_scores = {
            FinancialRiskLevel.LOW: 20,
            FinancialRiskLevel.MEDIUM: 50,
            FinancialRiskLevel.HIGH: 75,
            FinancialRiskLevel.CRITICAL: 95
        }
        
        total_risk = sum(risk_scores[inst.risk_rating] for inst in self.institutions)
        avg_risk = total_risk / len(self.institutions)
        
        # Adjust for offshore presence
        offshore_factor = min(len(self.offshore_presence) * 5, 20)
        
        return min(avg_risk + offshore_factor, 100)
    
    def to_dict(self) -> Dict:
        return {
            "entity_name": self.entity_name,
            "institutions": [inst.to_dict() for inst in self.institutions],
            "correspondent_relationships": self.correspondent_relationships,
            "offshore_presence": self.offshore_presence,
            "network_centrality": self.network_centrality,
            "connectivity_score": self.connectivity_score,
            "offshore_exposure": self.offshore_exposure,
            "network_risk_score": self.calculate_network_risk()
        }


@dataclass
class IllicitFlow:
    """Illicit financial flow detection"""
    flow_id: str
    source: str
    destination: str
    amount: float
    currency: str = "USD"
    flow_type: FlowType = FlowType.SUSPICIOUS
    
    detection_method: str = ""
    confidence: float = 0.0
    timestamp: datetime = field(default_factory=datetime.now)
    
    # Classification
    categories: List[str] = field(default_factory=list)  # money_laundering, tax_evasion, corruption, etc.
    jurisdictions_involved: List[str] = field(default_factory=list)
    
    # Evidence
    evidence: Dict[str, Any] = field(default_factory=dict)
    sources: List[str] = field(default_factory=list)
    
    # Blockchain specific
    blockchain: Optional[str] = None
    transaction_hash: Optional[str] = None
    wallet_addresses: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        return {
            "flow_id": self.flow_id,
            "source": self.source,
            "destination": self.destination,
            "amount": self.amount,
            "currency": self.currency,
            "flow_type": self.flow_type.value,
            "detection_method": self.detection_method,
            "confidence": self.confidence,
            "timestamp": self.timestamp.isoformat(),
            "categories": self.categories,
            "jurisdictions_involved": self.jurisdictions_involved,
            "evidence": self.evidence,
            "sources": self.sources,
            "blockchain": self.blockchain,
            "transaction_hash": self.transaction_hash,
            "wallet_addresses": self.wallet_addresses
        }


@dataclass
class PoliticalFinancing:
    """Political financing and lobbying data"""
    entity_name: str
    
    # Direct financing
    campaign_contributions: Dict[str, float] = field(default_factory=dict)  # candidate: amount
    pac_contributions: Dict[str, float] = field(default_factory=dict)  # PAC: amount
    super_pac_contributions: Dict[str, float] = field(default_factory=dict)
    
    # Lobbying
    lobbying_expenditure: float = 0.0
    lobbying_firms: List[str] = field(default_factory=list)
    lobbying_targets: List[str] = field(default_factory=list)  # legislators, agencies
    
    # Foreign influence
    foreign_agent_registrations: int = 0
    fara_violations: int = 0
    
    # Transparency
    disclosure_compliance: float = 0.0  # 0-100
    
    def get_total_political_spending(self) -> float:
        """Calculate total political spending"""
        campaign_total = sum(self.campaign_contributions.values())
        pac_total = sum(self.pac_contributions.values())
        super_pac_total = sum(self.super_pac_contributions.values())
        
        return campaign_total + pac_total + super_pac_total + self.lobbying_expenditure
    
    def to_dict(self) -> Dict:
        return {
            "entity_name": self.entity_name,
            "campaign_contributions": self.campaign_contributions,
            "pac_contributions": self.pac_contributions,
            "super_pac_contributions": self.super_pac_contributions,
            "lobbying_expenditure": self.lobbying_expenditure,
            "lobbying_firms": self.lobbying_firms,
            "lobbying_targets": self.lobbying_targets,
            "foreign_agent_registrations": self.foreign_agent_registrations,
            "fara_violations": self.fara_violations,
            "disclosure_compliance": self.disclosure_compliance,
            "total_political_spending": self.get_total_political_spending()
        }


@dataclass
class MarketDynamics:
    """Market dynamics and economic indicators"""
    entity_name: str
    
    # Stock market
    stock_indices: Dict[str, float] = field(default_factory=dict)  # index: value
    market_capitalization: Optional[float] = None
    market_volatility: Optional[float] = None  # VIX-like
    
    # Commodities & Resources
    commodity_prices: Dict[str, float] = field(default_factory=dict)  # commodity: price
    resource_exports: Dict[str, float] = field(default_factory=dict)  # resource: volume
    
    # Currency
    exchange_rates: Dict[str, float] = field(default_factory=dict)  # currency: rate
    currency_volatility: Optional[float] = None
    
    # Debt
    sovereign_debt: Optional[float] = None
    debt_to_gdp_ratio: Optional[float] = None
    credit_rating: Optional[str] = None
    credit_default_swaps: Optional[float] = None
    
    # Trade
    trade_balance: Optional[float] = None
    export_volume: Optional[float] = None
    import_volume: Optional[float] = None
    major_trade_partners: List[str] = field(default_factory=list)
    
    # Investment
    fdi_inflows: Optional[float] = None
    fdi_outflows: Optional[float] = None
    
    # Crypto
    crypto_adoption_metrics: Dict[str, Any] = field(default_factory=dict)
    cbdc_implementation_stage: Optional[str] = None
    
    def to_dict(self) -> Dict:
        return {
            "entity_name": self.entity_name,
            "stock_indices": self.stock_indices,
            "market_capitalization": self.market_capitalization,
            "market_volatility": self.market_volatility,
            "commodity_prices": self.commodity_prices,
            "resource_exports": self.resource_exports,
            "exchange_rates": self.exchange_rates,
            "currency_volatility": self.currency_volatility,
            "sovereign_debt": self.sovereign_debt,
            "debt_to_gdp_ratio": self.debt_to_gdp_ratio,
            "credit_rating": self.credit_rating,
            "credit_default_swaps": self.credit_default_swaps,
            "trade_balance": self.trade_balance,
            "export_volume": self.export_volume,
            "import_volume": self.import_volume,
            "major_trade_partners": self.major_trade_partners,
            "fdi_inflows": self.fdi_inflows,
            "fdi_outflows": self.fdi_outflows,
            "crypto_adoption_metrics": self.crypto_adoption_metrics,
            "cbdc_implementation_stage": self.cbdc_implementation_stage
        }


@dataclass
class FinancialProfile:
    """Complete financial profile for entity"""
    entity_name: str
    
    banking_network: Optional[BankingNetwork] = None
    illicit_flows: List[IllicitFlow] = field(default_factory=list)
    political_financing: Optional[PoliticalFinancing] = None
    market_dynamics: Optional[MarketDynamics] = None
    
    # Overall assessments
    financial_risk_score: float = 0.0  # 0-100
    sanctions_exposure: float = 0.0  # 0-100
    aml_risk_level: FinancialRiskLevel = FinancialRiskLevel.MEDIUM
    
    def calculate_financial_risk(self) -> float:
        """Calculate comprehensive financial risk score"""
        risk_components = []
        
        if self.banking_network:
            risk_components.append(self.banking_network.calculate_network_risk())
        
        if self.illicit_flows:
            illicit_risk = min(len(self.illicit_flows) * 10, 100)
            risk_components.append(illicit_risk)
        
        if risk_components:
            self.financial_risk_score = sum(risk_components) / len(risk_components)
        
        return self.financial_risk_score
    
    def to_dict(self) -> Dict:
        return {
            "entity_name": self.entity_name,
            "banking_network": self.banking_network.to_dict() if self.banking_network else None,
            "illicit_flows": [flow.to_dict() for flow in self.illicit_flows],
            "political_financing": self.political_financing.to_dict() if self.political_financing else None,
            "market_dynamics": self.market_dynamics.to_dict() if self.market_dynamics else None,
            "financial_risk_score": self.calculate_financial_risk(),
            "sanctions_exposure": self.sanctions_exposure,
            "aml_risk_level": self.aml_risk_level.value
        }
