"""
Module 146: Proxy Networks Domain (R75-R79)
===========================================

Source: "The Chinese Information War" - Chapter on Front Companies and State-Business Fusion

Detection of state-sponsored proxy networks including:
- Front companies operated by intelligence services and military
- State-business fusion patterns (Chinese model)
- Commercial covers for government operations
- Supply chain infiltration vectors
- Dual-use technology export networks

Key Findings from Research:
- FBI estimate: 2,000-3,000 Chinese front companies operating in U.S. (2006)
- Canadian estimate: 300-500 front companies in Canada
- PLA operates 8,000-10,000 businesses globally
- Purpose: Technology acquisition, espionage, influence operations

Detection Rules: R75-R79
------------------------
R75: Front Company Indicators - Identify shell companies and commercial covers
R76: State Ownership Obfuscation - Detect hidden government/military ownership
R77: Dual-Use Exports - Track technology transfer through commercial channels
R78: Supply Chain Compromise - Identify infiltration of supply chains
R79: Consortium Mapping - Map state-controlled business networks

Proxy Network Suspicion Score (PNSS): 0-100
"""

from typing import Dict, List, Optional, Set, Tuple
from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class ProxyType(Enum):
    """Types of proxy operations."""
    FRONT_COMPANY = "front_company"
    STATE_ENTERPRISE = "state_enterprise"
    JOINT_VENTURE = "joint_venture"
    SHELL_CORPORATION = "shell_corporation"
    TRADING_COMPANY = "trading_company"
    RESEARCH_INSTITUTE = "research_institute"


class OwnershipType(Enum):
    """Ownership structure types."""
    DIRECT_STATE = "direct_state_owned"
    INDIRECT_STATE = "indirect_state_owned"
    MILITARY = "military_owned"
    INTELLIGENCE = "intelligence_front"
    NOMINALLY_PRIVATE = "nominally_private"
    OBFUSCATED = "ownership_obfuscated"


@dataclass
class FrontCompanyIndicator:
    """Indicators that a company may be a front operation."""
    company_name: str
    registration_country: str
    parent_entities: List[str]
    
    # Behavioral indicators
    profit_orientation: float  # 0.0-1.0 (0.0 = not profit-oriented)
    business_operations_reality: float  # 0.0-1.0 (1.0 = legitimate operations)
    compliance_perfection: float  # 0.0-1.0 (1.0 = suspiciously perfect)
    
    # Structural indicators
    management_anomalies: List[str]  # Missing executives, rank changes, name changes
    minimal_footprint: bool  # Small office, few employees
    rapid_formation: bool  # Recently established
    
    # Activity indicators
    trade_delegation_hosting: int  # Number of delegations hosted
    technology_focus: List[str]  # Technologies of interest
    government_contract_seeking: bool
    
    # Financial indicators
    funding_opacity: float  # 0.0-1.0 (1.0 = completely opaque)
    revenue_to_activity_mismatch: bool
    loss_tolerance: bool  # Operates at loss without concern


@dataclass
class StateOwnershipLink:
    """Evidence of state/military ownership."""
    target_company: str
    ownership_type: OwnershipType
    confidence: float  # 0.0-1.0
    
    # Direct evidence
    government_filings: List[str]
    military_rank_indicators: List[str]  # Officers in management
    state_agency_connections: List[str]
    
    # Indirect evidence
    parent_company_chain: List[str]
    name_similarity_to_state_entities: float  # 0.0-1.0
    shared_infrastructure: List[str]  # Addresses, phones, networks
    
    # Obfuscation attempts
    name_changes: List[Tuple[str, datetime]]  # (old_name, change_date)
    rank_removal: bool  # Dropped military ranks from leadership
    holding_company_layers: int  # Depth of ownership obfuscation


@dataclass
class DualUseExport:
    """Dual-use technology export transaction."""
    exporter: str
    importer: str
    technology_category: str
    export_date: datetime
    
    # Classification
    civilian_application: str
    military_application: str
    dual_use_rating: float  # 0.0-1.0 (1.0 = clearly dual-use)
    
    # Licensing
    export_license_required: bool
    license_obtained: bool
    end_use_certificate: bool
    
    # Red flags
    end_user_verification_failed: bool
    destination_diversion_risk: float  # 0.0-1.0
    transshipment_indicators: List[str]


@dataclass
class SupplyChainNode:
    """Node in supply chain analysis."""
    company_name: str
    position: str  # "tier1_supplier", "tier2_supplier", "manufacturer", etc.
    country: str
    
    # Compromise indicators
    state_control_level: float  # 0.0-1.0
    access_to_critical_components: List[str]
    modification_capability: bool
    
    # Dependencies
    upstream_dependencies: List[str]
    downstream_dependencies: List[str]
    single_point_of_failure: bool


class FrontCompanyDetector:
    """
    R75: Front Company Indicators Detection
    
    Identifies shell companies and commercial covers for state operations.
    Based on FBI/Canadian intelligence estimates and defector testimony.
    
    Scoring: 0-20 points
    - <5: Appears to be legitimate business
    - 5-10: Some front company indicators
    - 10-15: Multiple indicators, likely front
    - 15-20: High confidence front company
    """
    
    def __init__(self):
        # Key indicators from research
        self.front_company_patterns = {
            "perfect_compliance": 1.0,  # "If it looks perfect, spend more time there"
            "not_profit_oriented": 0.9,
            "minimal_operations": 0.8,
            "technology_acquisition_focus": 0.9,
            "trade_delegation_hosting": 0.7,
            "loss_tolerance": 0.8
        }
    
    def analyze_front_company_indicators(
        self,
        indicator: FrontCompanyIndicator
    ) -> Dict:
        """
        Analyze company for front operation indicators.
        
        Args:
            indicator: FrontCompanyIndicator with company data
        
        Returns:
            Dictionary with front company score and evidence
        """
        front_score = 0.0
        evidence = []
        
        # R75.1: Compliance perfection (defector testimony: "perfect = suspicious")
        if indicator.compliance_perfection >= 0.95:
            points = 5.0
            front_score += points
            evidence.append({
                "indicator": "perfect_compliance",
                "value": indicator.compliance_perfection,
                "points": points,
                "note": "Suspiciously perfect regulatory compliance"
            })
        
        # R75.2: Not profit-oriented (purpose is acquisition, not revenue)
        if indicator.profit_orientation <= 0.3:
            points = 4.0
            front_score += points
            evidence.append({
                "indicator": "low_profit_orientation",
                "value": indicator.profit_orientation,
                "points": points,
                "note": "Company operates without profit motive"
            })
        
        # R75.3: Minimal real business operations
        if indicator.business_operations_reality <= 0.4:
            points = 3.0
            front_score += points
            evidence.append({
                "indicator": "minimal_operations",
                "value": indicator.business_operations_reality,
                "points": points,
                "note": "Limited genuine business activity"
            })
        
        # R75.4: Technology acquisition focus
        if len(indicator.technology_focus) >= 3:
            points = 2.0
            front_score += points
            evidence.append({
                "indicator": "technology_focus",
                "technologies": indicator.technology_focus,
                "points": points,
                "note": "Multiple technology acquisition interests"
            })
        
        # R75.5: Trade delegation hosting (common front company activity)
        if indicator.trade_delegation_hosting >= 3:
            points = 2.0
            front_score += points
            evidence.append({
                "indicator": "delegation_hosting",
                "count": indicator.trade_delegation_hosting,
                "points": points,
                "note": "Frequent trade delegation hosting"
            })
        
        # R75.6: Management anomalies
        if len(indicator.management_anomalies) >= 2:
            points = 2.0
            front_score += points
            evidence.append({
                "indicator": "management_anomalies",
                "anomalies": indicator.management_anomalies,
                "points": points,
                "note": "Unusual management structure"
            })
        
        # R75.7: Loss tolerance (operates at loss without concern)
        if indicator.loss_tolerance and indicator.revenue_to_activity_mismatch:
            points = 2.0
            front_score += points
            evidence.append({
                "indicator": "loss_tolerance",
                "points": points,
                "note": "Operates at sustained loss without apparent concern"
            })
        
        # Cap at 20 points
        front_score = min(20.0, front_score)
        
        return {
            "R75_front_company_score": round(front_score, 2),
            "evidence_count": len(evidence),
            "evidence": evidence,
            "classification": self._classify_front_risk(front_score),
            "confidence": self._calculate_confidence(indicator, len(evidence))
        }
    
    def _classify_front_risk(self, score: float) -> str:
        """Classify front company risk level."""
        if score < 5:
            return "LEGITIMATE_BUSINESS"
        elif score < 10:
            return "SOME_INDICATORS"
        elif score < 15:
            return "LIKELY_FRONT"
        else:
            return "HIGH_CONFIDENCE_FRONT"
    
    def _calculate_confidence(self, indicator: FrontCompanyIndicator, evidence_count: int) -> float:
        """Calculate confidence in front company assessment."""
        confidence = 0.5  # Base confidence
        
        # More evidence = higher confidence
        confidence += min(0.3, evidence_count * 0.05)
        
        # Perfect compliance is strong signal (defector testimony)
        if indicator.compliance_perfection >= 0.95:
            confidence += 0.15
        
        # Multiple management anomalies
        if len(indicator.management_anomalies) >= 3:
            confidence += 0.1
        
        return min(0.95, confidence)


class StateOwnershipDetector:
    """
    R76: State Ownership Obfuscation Detection
    
    Detects hidden government/military ownership through various obfuscation techniques.
    PLA operates 8,000-10,000 businesses with obfuscated ownership.
    
    Scoring: 0-20 points
    - <5: Appears privately owned
    - 5-10: Possible state connections
    - 10-15: Likely state-controlled
    - 15-20: High confidence state ownership
    """
    
    def __init__(self):
        self.obfuscation_techniques = [
            "name_changes",
            "rank_removal",
            "holding_company_layers",
            "nominee_directors",
            "offshore_registration"
        ]
    
    def analyze_state_ownership(
        self,
        ownership_link: StateOwnershipLink
    ) -> Dict:
        """
        Analyze state ownership obfuscation patterns.
        
        Args:
            ownership_link: StateOwnershipLink with ownership data
        
        Returns:
            Dictionary with state ownership score and evidence
        """
        ownership_score = 0.0
        evidence = []
        
        # R76.1: Direct government filings (strongest evidence)
        if len(ownership_link.government_filings) > 0:
            points = 8.0
            ownership_score += points
            evidence.append({
                "indicator": "government_filings",
                "filings": ownership_link.government_filings[:3],
                "points": points,
                "note": "Direct evidence in government records"
            })
        
        # R76.2: Military rank indicators (officers in management)
        if len(ownership_link.military_rank_indicators) > 0:
            points = 6.0
            ownership_score += points
            evidence.append({
                "indicator": "military_officers",
                "ranks": ownership_link.military_rank_indicators,
                "points": points,
                "note": "Military officers in leadership roles"
            })
        
        # R76.3: Rank removal obfuscation (research finding: dropped ranks to hide association)
        if ownership_link.rank_removal and len(ownership_link.name_changes) > 0:
            points = 4.0
            ownership_score += points
            evidence.append({
                "indicator": "rank_removal_obfuscation",
                "name_changes": len(ownership_link.name_changes),
                "points": points,
                "note": "Removed military ranks and changed company names"
            })
        
        # R76.4: Holding company layers (obfuscation depth)
        if ownership_link.holding_company_layers >= 3:
            points = 3.0
            ownership_score += points
            evidence.append({
                "indicator": "holding_company_layers",
                "layers": ownership_link.holding_company_layers,
                "points": points,
                "note": f"{ownership_link.holding_company_layers}-layer ownership structure"
            })
        
        # R76.5: Name similarity to state entities
        if ownership_link.name_similarity_to_state_entities >= 0.7:
            points = 2.0
            ownership_score += points
            evidence.append({
                "indicator": "name_similarity",
                "similarity": ownership_link.name_similarity_to_state_entities,
                "points": points,
                "note": "Company name similar to state entities"
            })
        
        # R76.6: Shared infrastructure (common addresses, phones, networks)
        if len(ownership_link.shared_infrastructure) >= 2:
            points = 2.0
            ownership_score += points
            evidence.append({
                "indicator": "shared_infrastructure",
                "shared_items": ownership_link.shared_infrastructure,
                "points": points,
                "note": "Shares infrastructure with known state entities"
            })
        
        # Cap at 20 points
        ownership_score = min(20.0, ownership_score)
        
        return {
            "R76_state_ownership_score": round(ownership_score, 2),
            "ownership_type": ownership_link.ownership_type.value,
            "evidence_count": len(evidence),
            "evidence": evidence,
            "obfuscation_level": self._calculate_obfuscation_level(ownership_link),
            "classification": self._classify_ownership(ownership_score),
            "confidence": ownership_link.confidence
        }
    
    def _calculate_obfuscation_level(self, link: StateOwnershipLink) -> str:
        """Calculate level of ownership obfuscation."""
        obfuscation_score = 0
        
        if link.rank_removal:
            obfuscation_score += 2
        if len(link.name_changes) > 0:
            obfuscation_score += len(link.name_changes)
        if link.holding_company_layers >= 3:
            obfuscation_score += link.holding_company_layers
        
        if obfuscation_score == 0:
            return "TRANSPARENT"
        elif obfuscation_score <= 3:
            return "LOW_OBFUSCATION"
        elif obfuscation_score <= 6:
            return "MODERATE_OBFUSCATION"
        else:
            return "HIGH_OBFUSCATION"
    
    def _classify_ownership(self, score: float) -> str:
        """Classify ownership likelihood."""
        if score < 5:
            return "APPEARS_PRIVATE"
        elif score < 10:
            return "POSSIBLE_STATE_CONNECTION"
        elif score < 15:
            return "LIKELY_STATE_CONTROLLED"
        else:
            return "HIGH_CONFIDENCE_STATE_OWNED"


class DualUseExportAnalyzer:
    """
    R77: Dual-Use Technology Export Detection
    
    Tracks technology transfer through commercial channels.
    Focus on military-applicable civilian technology.
    
    Scoring: 0-20 points
    - <5: Low dual-use concern
    - 5-10: Some dual-use elements
    - 10-15: Significant military applications
    - 15-20: Critical technology transfer
    """
    
    def __init__(self):
        self.critical_technologies = {
            "semiconductor_manufacturing": 0.95,
            "AI_machine_learning": 0.90,
            "quantum_computing": 0.95,
            "advanced_materials": 0.85,
            "aerospace": 0.90,
            "encryption": 0.95,
            "missile_guidance": 1.0,
            "nuclear": 1.0
        }
    
    def analyze_dual_use_export(
        self,
        export: DualUseExport
    ) -> Dict:
        """
        Analyze dual-use technology export.
        
        Args:
            export: DualUseExport transaction data
        
        Returns:
            Dictionary with dual-use risk score
        """
        dual_use_score = 0.0
        risk_factors = []
        
        # R77.1: Technology criticality
        tech_criticality = self.critical_technologies.get(
            export.technology_category.lower(),
            0.5
        )
        if tech_criticality >= 0.8:
            points = tech_criticality * 8.0
            dual_use_score += points
            risk_factors.append({
                "factor": "critical_technology",
                "technology": export.technology_category,
                "criticality": tech_criticality,
                "points": points
            })
        
        # R77.2: Dual-use rating (civilian + military applications)
        if export.dual_use_rating >= 0.7:
            points = export.dual_use_rating * 6.0
            dual_use_score += points
            risk_factors.append({
                "factor": "high_dual_use",
                "rating": export.dual_use_rating,
                "civilian_use": export.civilian_application,
                "military_use": export.military_application,
                "points": points
            })
        
        # R77.3: Export control violations
        if export.export_license_required and not export.license_obtained:
            points = 5.0
            dual_use_score += points
            risk_factors.append({
                "factor": "export_control_violation",
                "points": points,
                "note": "Required export license not obtained"
            })
        
        # R77.4: End-user verification failures
        if export.end_user_verification_failed:
            points = 4.0
            dual_use_score += points
            risk_factors.append({
                "factor": "end_user_verification_failed",
                "points": points,
                "note": "Cannot verify legitimate end-user"
            })
        
        # R77.5: Transshipment / diversion risk
        if export.destination_diversion_risk >= 0.6:
            points = export.destination_diversion_risk * 3.0
            dual_use_score += points
            risk_factors.append({
                "factor": "diversion_risk",
                "risk_level": export.destination_diversion_risk,
                "indicators": export.transshipment_indicators,
                "points": points
            })
        
        # Cap at 20 points
        dual_use_score = min(20.0, dual_use_score)
        
        return {
            "R77_dual_use_score": round(dual_use_score, 2),
            "technology": export.technology_category,
            "risk_factors": risk_factors,
            "classification": self._classify_dual_use_risk(dual_use_score),
            "military_application": export.military_application,
            "export_control_status": "VIOLATION" if export.export_license_required and not export.license_obtained else "COMPLIANT"
        }
    
    def _classify_dual_use_risk(self, score: float) -> str:
        """Classify dual-use export risk."""
        if score < 5:
            return "LOW_CONCERN"
        elif score < 10:
            return "MODERATE_DUAL_USE"
        elif score < 15:
            return "SIGNIFICANT_MILITARY_APPLICATION"
        else:
            return "CRITICAL_TECHNOLOGY_TRANSFER"


class SupplyChainAnalyzer:
    """
    R78: Supply Chain Compromise Detection
    
    Identifies infiltration of supply chains by state-controlled entities.
    Focus on critical component access and modification capabilities.
    
    Scoring: 0-20 points
    - <5: Low supply chain risk
    - 5-10: Some exposure
    - 10-15: Significant compromise risk
    - 15-20: Critical supply chain infiltration
    """
    
    def analyze_supply_chain_compromise(
        self,
        supply_chain: List[SupplyChainNode],
        critical_components: List[str]
    ) -> Dict:
        """
        Analyze supply chain for state compromise.
        
        Args:
            supply_chain: List of supply chain nodes
            critical_components: List of critical components in chain
        
        Returns:
            Dictionary with supply chain compromise score
        """
        compromise_score = 0.0
        vulnerabilities = []
        
        # Analyze each node
        state_controlled_nodes = []
        single_points_of_failure = []
        critical_access_nodes = []
        
        for node in supply_chain:
            # R78.1: State control of nodes
            if node.state_control_level >= 0.6:
                state_controlled_nodes.append(node)
                
                # R78.2: Access to critical components
                critical_matches = [
                    comp for comp in node.access_to_critical_components
                    if comp in critical_components
                ]
                
                if critical_matches:
                    points = len(critical_matches) * 3.0
                    compromise_score += points
                    critical_access_nodes.append(node)
                    vulnerabilities.append({
                        "node": node.company_name,
                        "vulnerability": "state_controlled_critical_access",
                        "critical_components": critical_matches,
                        "state_control": node.state_control_level,
                        "points": points
                    })
            
            # R78.3: Single points of failure
            if node.single_point_of_failure:
                points = 5.0
                compromise_score += points
                single_points_of_failure.append(node)
                vulnerabilities.append({
                    "node": node.company_name,
                    "vulnerability": "single_point_of_failure",
                    "position": node.position,
                    "points": points
                })
            
            # R78.4: Modification capability
            if node.modification_capability and node.state_control_level >= 0.5:
                points = 4.0
                compromise_score += points
                vulnerabilities.append({
                    "node": node.company_name,
                    "vulnerability": "modification_capability",
                    "state_control": node.state_control_level,
                    "points": points,
                    "note": "State-controlled node can modify components"
                })
        
        # Cap at 20 points
        compromise_score = min(20.0, compromise_score)
        
        return {
            "R78_supply_chain_score": round(compromise_score, 2),
            "state_controlled_nodes": len(state_controlled_nodes),
            "single_points_of_failure": len(single_points_of_failure),
            "critical_access_nodes": len(critical_access_nodes),
            "vulnerabilities": vulnerabilities,
            "classification": self._classify_supply_chain_risk(compromise_score),
            "mitigation_priority": self._prioritize_mitigation(vulnerabilities)
        }
    
    def _classify_supply_chain_risk(self, score: float) -> str:
        """Classify supply chain compromise risk."""
        if score < 5:
            return "LOW_RISK"
        elif score < 10:
            return "MODERATE_EXPOSURE"
        elif score < 15:
            return "SIGNIFICANT_COMPROMISE_RISK"
        else:
            return "CRITICAL_INFILTRATION"
    
    def _prioritize_mitigation(self, vulnerabilities: List[Dict]) -> List[Dict]:
        """Prioritize vulnerabilities for mitigation."""
        # Sort by points (severity)
        sorted_vulns = sorted(
            vulnerabilities,
            key=lambda x: x['points'],
            reverse=True
        )
        return sorted_vulns[:5]  # Top 5 priorities


class ConsortiumMapper:
    """
    R79: Consortium Mapping
    
    Maps networks of state-controlled businesses operating as consortiums.
    Identifies coordinated business networks serving state objectives.
    
    Scoring: 0-20 points
    - <5: Independent businesses
    - 5-10: Some network connections
    - 10-15: Coordinated consortium
    - 15-20: State-directed business network
    """
    
    def map_consortium(
        self,
        companies: List[str],
        connections: List[Tuple[str, str, str]],  # (company1, company2, connection_type)
        state_links: Dict[str, float]  # company -> state_control_level
    ) -> Dict:
        """
        Map business consortium and state control.
        
        Args:
            companies: List of company names
            connections: List of (company1, company2, connection_type) tuples
            state_links: Dictionary of company -> state control level (0-1)
        
        Returns:
            Dictionary with consortium mapping score
        """
        consortium_score = 0.0
        network_characteristics = []
        
        # R79.1: Network density (how interconnected)
        total_possible_connections = (len(companies) * (len(companies) - 1)) / 2
        network_density = len(connections) / total_possible_connections if total_possible_connections > 0 else 0
        
        if network_density >= 0.4:
            points = network_density * 5.0
            consortium_score += points
            network_characteristics.append({
                "characteristic": "high_network_density",
                "density": network_density,
                "connections": len(connections),
                "points": points
            })
        
        # R79.2: State control concentration
        state_controlled_count = sum(1 for level in state_links.values() if level >= 0.6)
        state_control_ratio = state_controlled_count / len(companies) if companies else 0
        
        if state_control_ratio >= 0.5:
            points = state_control_ratio * 8.0
            consortium_score += points
            network_characteristics.append({
                "characteristic": "high_state_control",
                "ratio": state_control_ratio,
                "state_controlled_companies": state_controlled_count,
                "points": points
            })
        
        # R79.3: Shared infrastructure / resources
        shared_infrastructure_connections = [
            conn for conn in connections
            if conn[2] in ["shared_address", "shared_management", "shared_infrastructure"]
        ]
        
        if len(shared_infrastructure_connections) >= 3:
            points = min(4.0, len(shared_infrastructure_connections) * 0.8)
            consortium_score += points
            network_characteristics.append({
                "characteristic": "shared_infrastructure",
                "count": len(shared_infrastructure_connections),
                "points": points
            })
        
        # R79.4: Coordinated activity patterns
        coordinated_connections = [
            conn for conn in connections
            if conn[2] in ["joint_venture", "coordinated_bidding", "technology_sharing"]
        ]
        
        if len(coordinated_connections) >= 2:
            points = min(3.0, len(coordinated_connections) * 1.0)
            consortium_score += points
            network_characteristics.append({
                "characteristic": "coordinated_activity",
                "count": len(coordinated_connections),
                "points": points
            })
        
        # Cap at 20 points
        consortium_score = min(20.0, consortium_score)
        
        # Identify central nodes (hub companies)
        company_connections = {}
        for company in companies:
            connection_count = sum(
                1 for conn in connections
                if company in [conn[0], conn[1]]
            )
            company_connections[company] = connection_count
        
        hub_companies = sorted(
            company_connections.items(),
            key=lambda x: x[1],
            reverse=True
        )[:5]
        
        return {
            "R79_consortium_score": round(consortium_score, 2),
            "network_size": len(companies),
            "network_density": round(network_density, 3),
            "state_control_ratio": round(state_control_ratio, 3),
            "network_characteristics": network_characteristics,
            "hub_companies": hub_companies,
            "classification": self._classify_consortium(consortium_score, state_control_ratio)
        }
    
    def _classify_consortium(self, score: float, state_ratio: float) -> str:
        """Classify consortium type."""
        if score < 5:
            return "INDEPENDENT_BUSINESSES"
        elif score < 10:
            return "LOOSE_NETWORK"
        elif score < 15 or state_ratio < 0.5:
            return "COORDINATED_CONSORTIUM"
        else:
            return "STATE_DIRECTED_NETWORK"


class ProxyNetworkAnalyzer:
    """
    Main analyzer for Proxy Networks Suspicion Score (PNSS).
    
    PNSS Formula:
    PNSS = 0.25×R75 + 0.25×R76 + 0.20×R77 + 0.15×R78 + 0.15×R79
    
    Where:
    - R75 = Front Company Score (0-20)
    - R76 = State Ownership Score (0-20)
    - R77 = Dual-Use Export Score (0-20)
    - R78 = Supply Chain Compromise Score (0-20)
    - R79 = Consortium Mapping Score (0-20)
    
    PNSS Range: 0-100
    - 0-20: LOW - Appears legitimate
    - 20-40: MODERATE - Some proxy indicators
    - 40-60: SUBSTANTIAL - Likely proxy network
    - 60-80: HIGH - Coordinated proxy operations
    - 80-100: CRITICAL - State-directed proxy network
    """
    
    def __init__(self):
        self.front_detector = FrontCompanyDetector()
        self.ownership_detector = StateOwnershipDetector()
        self.dual_use_analyzer = DualUseExportAnalyzer()
        self.supply_chain_analyzer = SupplyChainAnalyzer()
        self.consortium_mapper = ConsortiumMapper()
    
    def calculate_pnss(
        self,
        front_company_data: FrontCompanyIndicator,
        ownership_data: StateOwnershipLink,
        dual_use_exports: List[DualUseExport],
        supply_chain_data: Tuple[List[SupplyChainNode], List[str]],
        consortium_data: Tuple[List[str], List[Tuple], Dict[str, float]]
    ) -> Dict:
        """
        Calculate Proxy Network Suspicion Score.
        
        Args:
            front_company_data: Front company indicators
            ownership_data: State ownership evidence
            dual_use_exports: List of dual-use export transactions
            supply_chain_data: (supply_chain_nodes, critical_components)
            consortium_data: (companies, connections, state_links)
        
        Returns:
            Complete PNSS analysis with component scores
        """
        # Calculate component scores
        r75_result = self.front_detector.analyze_front_company_indicators(front_company_data)
        r76_result = self.ownership_detector.analyze_state_ownership(ownership_data)
        
        # Aggregate dual-use exports
        r77_scores = [
            self.dual_use_analyzer.analyze_dual_use_export(export)
            for export in dual_use_exports
        ]
        r77_score = max([r['R77_dual_use_score'] for r in r77_scores]) if r77_scores else 0.0
        
        r78_result = self.supply_chain_analyzer.analyze_supply_chain_compromise(*supply_chain_data)
        r79_result = self.consortium_mapper.map_consortium(*consortium_data)
        
        # Extract scores
        r75_score = r75_result["R75_front_company_score"]
        r76_score = r76_result["R76_state_ownership_score"]
        r78_score = r78_result["R78_supply_chain_score"]
        r79_score = r79_result["R79_consortium_score"]
        
        # Calculate PNSS (weighted average)
        pnss = (0.25 * r75_score +
                0.25 * r76_score +
                0.20 * r77_score +
                0.15 * r78_score +
                0.15 * r79_score)
        
        # Overall confidence
        confidence = self._calculate_overall_confidence(
            r75_result, r76_result, len(dual_use_exports), r78_result, r79_result
        )
        
        return {
            "pnss": round(pnss, 2),
            "confidence": round(confidence, 3),
            "interpretation": self._interpret_pnss(pnss),
            "component_scores": {
                "R75_front_company": r75_score,
                "R76_state_ownership": r76_score,
                "R77_dual_use_export": r77_score,
                "R78_supply_chain": r78_score,
                "R79_consortium": r79_score
            },
            "detailed_results": {
                "R75": r75_result,
                "R76": r76_result,
                "R77": r77_scores if r77_scores else [],
                "R78": r78_result,
                "R79": r79_result
            },
            "primary_concerns": self._identify_primary_concerns({
                "front_company": r75_score,
                "state_ownership": r76_score,
                "dual_use_export": r77_score,
                "supply_chain": r78_score,
                "consortium": r79_score
            }),
            "timestamp": datetime.now().isoformat()
        }
    
    def _calculate_overall_confidence(
        self,
        r75_result: Dict,
        r76_result: Dict,
        dual_use_count: int,
        r78_result: Dict,
        r79_result: Dict
    ) -> float:
        """Calculate overall confidence in PNSS assessment."""
        confidence_factors = []
        
        # R75 confidence
        confidence_factors.append(r75_result.get("confidence", 0.5))
        
        # R76 confidence
        confidence_factors.append(r76_result.get("confidence", 0.5))
        
        # R77 confidence (based on data availability)
        confidence_factors.append(0.8 if dual_use_count >= 3 else 0.6)
        
        # R78/R79 data quality
        confidence_factors.append(0.75)
        confidence_factors.append(0.75)
        
        return sum(confidence_factors) / len(confidence_factors)
    
    def _interpret_pnss(self, pnss: float) -> Dict:
        """Interpret PNSS value."""
        if pnss < 20:
            level = "LOW"
            description = "Appears to be legitimate business operations"
            recommendation = "Standard monitoring"
        elif pnss < 40:
            level = "MODERATE"
            description = "Some proxy network indicators present"
            recommendation = "Enhanced due diligence; verify ownership"
        elif pnss < 60:
            level = "SUBSTANTIAL"
            description = "Likely proxy network operation"
            recommendation = "Detailed investigation; restrict sensitive transactions"
        elif pnss < 80:
            level = "HIGH"
            description = "Coordinated proxy network operation detected"
            recommendation = "High scrutiny; limit technology access; human review required"
        else:
            level = "CRITICAL"
            description = "State-directed proxy network identified"
            recommendation = "Maximum restrictions; dual-analyst review; report to authorities"
        
        return {
            "level": level,
            "description": description,
            "recommendation": recommendation,
            "range": self._get_range_description(pnss)
        }
    
    def _get_range_description(self, pnss: float) -> str:
        """Get PNSS range description."""
        if pnss < 20:
            return "0-20 (LOW)"
        elif pnss < 40:
            return "20-40 (MODERATE)"
        elif pnss < 60:
            return "40-60 (SUBSTANTIAL)"
        elif pnss < 80:
            return "60-80 (HIGH)"
        else:
            return "80-100 (CRITICAL)"
    
    def _identify_primary_concerns(self, component_scores: Dict[str, float]) -> List[Dict]:
        """Identify the top 3 proxy network concerns."""
        sorted_components = sorted(
            component_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        return [
            {
                "concern": component,
                "score": score,
                "severity": round((score / 20.0) * 100, 1)
            }
            for component, score in sorted_components[:3]
        ]


# Export all classes
__all__ = [
    "ProxyType",
    "OwnershipType",
    "FrontCompanyIndicator",
    "StateOwnershipLink",
    "DualUseExport",
    "SupplyChainNode",
    "FrontCompanyDetector",
    "StateOwnershipDetector",
    "DualUseExportAnalyzer",
    "SupplyChainAnalyzer",
    "ConsortiumMapper",
    "ProxyNetworkAnalyzer"
]
