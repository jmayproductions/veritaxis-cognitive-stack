"""
Confucian Bureaucracy Analyzer Agent

Models patrimonial states, prebendal systems, and ritual legitimacy
based on Weber's analysis of Imperial China.
"""

from typing import List, Dict, Optional
from schemas import (
    BureaucraticSystem, BureaucraticOffice, PrebendSystem,
    BureaucracyResilienceScore, SystemType
)


class ConfucianBureaucracyAnalyzer:
    """
    Analyzes bureaucratic systems using Confucian-Weberian frameworks.
    
    Focuses on:
    - Patrimonial state structures
    - Prebendal income systems
    - Ritual legitimacy mechanisms
    - Office qualification paths
    - Administrative fragmentation
    """
    
    def __init__(self):
        self.name = "ConfucianBureaucracyAnalyzer"
        
    def analyze_system(self, 
                       centralization: float,
                       exam_system: bool = False,
                       ritual_based: bool = True,
                       legal_formalism: bool = False) -> BureaucraticSystem:
        """
        Analyze a bureaucratic system structure.
        
        Args:
            centralization: Degree of central control (0-100)
            exam_system: Merit-based selection via exams
            ritual_based: Legitimacy through ritual
            legal_formalism: Codified law vs patriarchal discretion
            
        Returns:
            BureaucraticSystem model
        """
        # Determine system type
        if centralization > 70 and exam_system:
            system_type = SystemType.BUREAUCRATIC
        elif centralization > 50 and not exam_system:
            system_type = SystemType.PREBENDAL
        elif centralization < 50:
            system_type = SystemType.FEUDAL
        else:
            system_type = SystemType.PATRIMONIAL
        
        # Create sample offices
        offices = self._generate_offices(exam_system, centralization)
        
        # Create prebend system if applicable
        prebend = self._create_prebend_system(centralization) if centralization > 40 else None
        
        system = BureaucraticSystem(
            system_type=system_type,
            centralization_score=centralization,
            offices=offices,
            prebend_system=prebend,
            exam_based_merit=exam_system,
            ritual_legitimacy=ritual_based,
            legal_formalism=legal_formalism,
            administrative_reach=centralization * 0.8  # Real control is less than formal
        )
        
        return system
    
    def _generate_offices(self, exam_based: bool, centralization: float) -> List[BureaucraticOffice]:
        """Generate representative offices"""
        offices = []
        
        if centralization > 60:
            # Central government structure
            offices.append(BureaucraticOffice(
                title="Provincial Governor",
                qualification_path="exam" if exam_based else "favor",
                income_source="prebend" if centralization < 80 else "salary",
                term_duration_years=3,
                rotation_required=True,
                home_province_ban=True
            ))
            
            offices.append(BureaucraticOffice(
                title="District Magistrate",
                qualification_path="exam" if exam_based else "favor",
                income_source="tax_surplus",
                term_duration_years=3,
                rotation_required=True,
                home_province_ban=True
            ))
        
        if centralization < 70:
            # More feudal/prebendal structure
            offices.append(BureaucraticOffice(
                title="Feudal Lord",
                qualification_path="hereditary",
                income_source="prebend",
                term_duration_years=None,  # Hereditary
                rotation_required=False,
                home_province_ban=False
            ))
        
        # Universal positions
        offices.append(BureaucraticOffice(
            title="Court Scholar",
            qualification_path="exam" if exam_based else "favor",
            income_source="fees",
            term_duration_years=None,
            rotation_required=False,
            home_province_ban=False
        ))
        
        return offices
    
    def _create_prebend_system(self, centralization: float) -> PrebendSystem:
        """Create prebendal taxation model"""
        # Higher centralization = lower surplus retention
        surplus_ratio = max(0.1, 1.0 - (centralization / 100))
        
        fixed_quota = 10000.0  # Base quota
        actual_collection = fixed_quota / (1.0 - surplus_ratio)
        surplus_retained = actual_collection - fixed_quota
        
        return PrebendSystem(
            fixed_quota=fixed_quota,
            actual_collection=actual_collection,
            surplus_retained=surplus_retained,
            surtax_multiplier=1.1 + (surplus_ratio * 0.5),  # More corruption = higher surtax
            exchange_arbitrage=centralization < 60,  # Weaker control = more arbitrage
            corruption_normalized=True
        )
    
    def calculate_resilience(self,
                            river_control: float,
                            tax_efficiency: float,
                            guild_cooperation: float,
                            ritual_legitimacy: float) -> BureaucracyResilienceScore:
        """
        Calculate bureaucratic stability using Weber's factors.
        
        Args:
            river_control: Infrastructure control (0-100)
            tax_efficiency: Revenue collection effectiveness (0-100)
            guild_cooperation: Economic actor compliance (0-100)
            ritual_legitimacy: Confucian ritual authority (0-100)
            
        Returns:
            Resilience score with breakdown risk
        """
        # Weighted scoring
        weights = {
            'river': 0.35,  # Most important - irrigation = legitimacy
            'tax': 0.25,
            'guild': 0.20,
            'ritual': 0.20
        }
        
        overall = (
            river_control * weights['river'] +
            tax_efficiency * weights['tax'] +
            guild_cooperation * weights['guild'] +
            ritual_legitimacy * weights['ritual']
        )
        
        # Breakdown risk inversely related to resilience
        # But non-linear: weak systems fail catastrophically
        if overall < 40:
            breakdown_risk = 90.0
        elif overall < 60:
            breakdown_risk = 60.0 - overall * 0.5
        else:
            breakdown_risk = max(5.0, 100.0 - overall * 1.2)
        
        return BureaucracyResilienceScore(
            overall_score=overall,
            river_control=river_control,
            tax_efficiency=tax_efficiency,
            guild_cooperation=guild_cooperation,
            ritual_legitimacy=ritual_legitimacy,
            breakdown_risk=breakdown_risk
        )
    
    def simulate_reform(self, current_system: BureaucraticSystem,
                       reform_type: str) -> Dict[str, any]:
        """
        Simulate bureaucratic reform attempt.
        
        Args:
            current_system: Existing bureaucracy
            reform_type: "wang_an_shih" (centralization), "exam_expansion", "tax_standardization"
            
        Returns:
            Reform outcome analysis
        """
        outcomes = {
            'reform_type': reform_type,
            'initial_centralization': current_system.centralization_score,
            'success_probability': 0.0,
            'resistance_sources': [],
            'outcome': ''
        }
        
        if reform_type == "wang_an_shih":
            # Centralize financial control - historically diluted
            outcomes['resistance_sources'] = [
                'Provincial governors protecting prebends',
                'Local subordinates with real power',
                'Guild interests',
                'Customary law inertia'
            ]
            outcomes['success_probability'] = 0.25  # Wang An-shih failed historically
            outcomes['new_centralization'] = current_system.centralization_score + 5  # Minor increase
            outcomes['outcome'] = "Reform diluted by provincial interests ('watered wine logic')"
            
        elif reform_type == "exam_expansion":
            # Increase meritocracy
            if not current_system.exam_based_merit:
                outcomes['success_probability'] = 0.65
                outcomes['resistance_sources'] = ['Hereditary nobility', 'Eunuchs']
                outcomes['new_centralization'] = current_system.centralization_score + 10
                outcomes['outcome'] = "Literati class expands, merit increases"
            else:
                outcomes['success_probability'] = 0.80
                outcomes['resistance_sources'] = ['Office purchasers']
                outcomes['new_centralization'] = current_system.centralization_score + 5
                outcomes['outcome'] = "Further refinement of exam system"
        
        elif reform_type == "tax_standardization":
            # Eliminate prebendal corruption
            outcomes['resistance_sources'] = [
                'All officials (rational self-interest)',
                'Local bailiwicks protecting autonomy',
                'Customary tax arrangements'
            ]
            outcomes['success_probability'] = 0.15  # Very hard - threatens all officials
            outcomes['new_centralization'] = current_system.centralization_score + 3
            outcomes['outcome'] = "Officials sabotage reform to protect income streams"
        
        return outcomes
    
    def compare_to_western_model(self, chinese_system: BureaucraticSystem) -> Dict[str, str]:
        """
        Compare Chinese bureaucracy to Western feudalism/capitalism.
        
        Returns:
            Comparative analysis
        """
        return {
            'origin': {
                'chinese': 'State-initiated, administrative necessity',
                'western': 'Bottom-up merchant alliances, defense guilds'
            },
            'legal_status': {
                'chinese': f"No charters, legal personality = {chinese_system.legal_formalism}",
                'western': 'Guild rights, corporate charters, lawsuits'
            },
            'capitalism': {
                'chinese': 'Bureaucratic extraction, stunted civic autonomy',
                'western': 'Guild-protected proto-capitalism, legal contracts'
            },
            'military': {
                'chinese': 'No citizen militias, dependent on empire',
                'western': 'Armed guilds, fortified civic rights'
            },
            'religion': {
                'chinese': f"State-delegated deity, ritual legitimacy = {chinese_system.ritual_legitimacy}",
                'western': 'Civic deities, communal rites, ecclesiastical independence'
            }
        }
