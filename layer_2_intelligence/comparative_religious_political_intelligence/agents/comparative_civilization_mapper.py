"""
Comparative Civilization Mapper

Maps structural differences across civilizations using Weberian frameworks.
"""

from typing import Dict, List
from ..schemas import CityStructure, CivicComparison


class ComparativeCivilizationMapper:
    """
    Compares civic-religious-political structures across civilizations.
    
    Focus on China vs West (Mesopotamia, Egypt, Europe).
    """
    
    def __init__(self):
        self.name = "ComparativeCivilizationMapper"
        
    def create_city_structure(self,
                             city_type: str,
                             legal_personality: bool,
                             charter_rights: bool,
                             guild_power: str,
                             patron_deity: str = None,
                             militia_rights: bool = False,
                             river_dependency: bool = False) -> CityStructure:
        """
        Create city structure model.
        
        Args:
            city_type: "autonomous_trade", "state_initiated", "merchant_guild", "bureaucratic_hub"
            legal_personality: City as legal entity
            charter_rights: Self-governance rights
            guild_power: "none", "economic", "legal_political"
            patron_deity: City god/patron
            militia_rights: Armed civic militia
            river_dependency: Reliant on waterway infrastructure
            
        Returns:
            CityStructure model
        """
        return CityStructure(
            city_type=city_type,
            legal_personality=legal_personality,
            charter_rights=charter_rights,
            guild_power=guild_power,
            patron_deity=patron_deity,
            militia_rights=militia_rights,
            river_dependency=river_dependency
        )
    
    def compare_chinese_western_cities(self) -> CivicComparison:
        """
        Compare Chinese vs Western urban structures.
        
        Returns:
            Civic comparison model
        """
        chinese = CityStructure(
            city_type="state_initiated",
            legal_personality=False,
            charter_rights=False,
            guild_power="economic",  # Strong but not legal-political
            patron_deity="State-delegated city god",
            militia_rights=False,
            river_dependency=True
        )
        
        western = CityStructure(
            city_type="merchant_guild",
            legal_personality=True,
            charter_rights=True,
            guild_power="legal_political",
            patron_deity="Civic deity with communal rites",
            militia_rights=True,
            river_dependency=False
        )
        
        # Calculate autonomy differential
        chinese_score = sum([
            chinese.legal_personality * 25,
            chinese.charter_rights * 25,
            (chinese.guild_power == "legal_political") * 25,
            chinese.militia_rights * 25
        ])
        
        western_score = sum([
            western.legal_personality * 25,
            western.charter_rights * 25,
            (western.guild_power == "legal_political") * 25,
            western.militia_rights * 25
        ])
        
        differential = western_score - chinese_score
        
        return CivicComparison(
            western_city=western,
            chinese_city=chinese,
            autonomy_differential=differential,
            capitalism_emergence={
                'western': True,  # Guild-protected proto-capitalism
                'chinese': False  # Bureaucratic extraction
            }
        )
    
    def analyze_civilization_dimensions(self) -> Dict[str, Dict[str, str]]:
        """
        Multi-dimensional civilization comparison.
        
        Returns:
            Comprehensive comparison matrix
        """
        return {
            'city_origin': {
                'western': 'Merchant alliance / defense guild',
                'chinese': 'Bureaucratic necessity',
                'mesopotamia': 'Temple-centered redistribution',
                'egypt': 'Pharaonic administrative centers'
            },
            'legal_status': {
                'western': 'Charters, guild rights, corporate personality',
                'chinese': 'No legal personality, no charters',
                'mesopotamia': 'Temple law, royal edicts',
                'egypt': 'Pharaonic decree'
            },
            'religion': {
                'western': 'Civic deity, communal rites, ecclesiastical independence',
                'chinese': 'State-delegated deity, no independent cult',
                'mesopotamia': 'City god as landlord deity',
                'egypt': 'Pharaoh as living god'
            },
            'capitalism': {
                'western': 'Guild-protected proto-capitalism, legal contracts',
                'chinese': 'Artisan families under imperial oversight',
                'mesopotamia': 'Temple-centered redistribution',
                'egypt': 'Pharaonic monopoly'
            },
            'military': {
                'western': 'Citizen militias, fortified rights',
                'chinese': 'No political arms, reliant on empire',
                'mesopotamia': 'Royal army + temple guards',
                'egypt': 'Pharaonic military machine'
            },
            'deity_evolution': {
                'western': 'From local spirits → universal God (via Christianity)',
                'chinese': 'Local tutelary deity → bureaucratized Heaven',
                'mesopotamia': 'City gods remain powerful (Marduk, Enlil)',
                'egypt': 'Syncretic fusion (Ra-Amun, etc.)'
            }
        }
    
    def model_deity_evolution(self, civilization: str) -> Dict[str, str]:
        """
        Model how deities evolved in different civilizations.
        
        Args:
            civilization: "chinese", "western", "mesopotamian", "egyptian"
            
        Returns:
            Deity evolution pathway
        """
        evolutions = {
            'chinese': {
                'early': 'Local land spirit (She-chi)',
                'middle': 'Combined with royal cults',
                'late': 'Fully impersonalized Confucian Heaven',
                'characteristics': 'Bureaucratic, non-personal, ethical overseer',
                'uniqueness': 'Unlike Yahweh (covenant-based) or Baal (landlord deity)'
            },
            'western': {
                'early': 'Greco-Roman civic deities',
                'middle': 'Syncretic fusion in late antiquity',
                'late': 'Christian monotheism',
                'characteristics': 'Personal, covenantal, salvation-oriented',
                'uniqueness': 'Exclusive monotheism with ecclesiastical structure'
            },
            'mesopotamian': {
                'early': 'City gods as landlords (Enlil of Nippur, Marduk of Babylon)',
                'middle': 'Divine kingship ideology',
                'late': 'Syncretism but polytheism retained',
                'characteristics': 'Powerful, territorial, contractual',
                'uniqueness': 'Gods as property owners'
            },
            'egyptian': {
                'early': 'Local nomes with patron deities',
                'middle': 'Syncretic fusion (Ra-Amun, Osiris-Apis)',
                'late': 'Pharaoh as divine intermediary',
                'characteristics': 'Pharaoh = living god',
                'uniqueness': 'Divine kingship most extreme'
            }
        }
        
        return evolutions.get(civilization, {
            'error': f'Unknown civilization: {civilization}'
        })
    
    def compare_bureaucratic_systems(self) -> Dict[str, Dict[str, any]]:
        """
        Compare bureaucratic structures across civilizations.
        
        Returns:
            Bureaucratic comparison
        """
        return {
            'china': {
                'type': 'Patrimonial-prebendal',
                'qualification': 'Exam-based merit (late)',
                'income': 'Prebends and tax surplus',
                'stability': 'High - long-lasting dynasties',
                'legal_formalism': 'Low - patriarchal discretion',
                'unique_feature': 'Most rationalized non-capitalist bureaucracy'
            },
            'rome': {
                'type': 'Republican-imperial transition',
                'qualification': 'Wealth + citizenship (Republic), imperial favor (Empire)',
                'income': 'Tax farming, land grants',
                'stability': 'Moderate - frequent civil wars',
                'legal_formalism': 'High - Roman law codification',
                'unique_feature': 'Legal rationalism without religious rationalization'
            },
            'ottoman': {
                'type': 'Patrimonial-military',
                'qualification': 'Devshirme (slave-soldier) system',
                'income': 'Timar (land grants)',
                'stability': 'High initially, declined',
                'legal_formalism': 'Moderate - sharia + kanun',
                'unique_feature': 'Military-administrative fusion'
            },
            'british_empire': {
                'type': 'Colonial-bureaucratic',
                'qualification': 'Exam-based (adopted from China!)',
                'income': 'Salary (modern)',
                'stability': 'High centralization, local variance',
                'legal_formalism': 'High - common law',
                'unique_feature': 'Capitalism-compatible bureaucracy'
            }
        }
    
    def analyze_capitalism_emergence(self) -> Dict[str, any]:
        """
        Analyze why capitalism emerged in West but not China.
        
        Returns:
            Capitalism emergence analysis
        """
        return {
            'weberian_thesis': 'Protestant ethic + rational legal structures enabled capitalism',
            'chinese_barriers': [
                'No legal personality for cities',
                'No guild charter rights',
                'Bureaucratic extraction > market autonomy',
                'Patrimonial state intervention',
                'Confucian ethics embedded economics in morality',
                'No calling/vocation concept',
                'Magic not eliminated - low rationalization'
            ],
            'western_enablers': [
                'Corporate charters and legal autonomy',
                'Guild-protected markets',
                'Church-state separation (eventually)',
                'Protestant vocational ethics',
                'Complete rationalization (disenchantment)',
                'Contract law development',
                'Feudal decentralization → merchant autonomy'
            ],
            'counterfactual': 'Could China have developed capitalism?',
            'weber_answer': 'Only with religious-ethical transformation comparable to Protestantism',
            'historical_irony': 'China more rationalized bureaucratically but less rationalized religiously'
        }
    
    def model_civilizational_resilience(self,
                                       bureaucratic_stability: float,
                                       religious_legitimacy: float,
                                       economic_productivity: float,
                                       military_capacity: float) -> Dict[str, any]:
        """
        Model civilizational resilience factors.
        
        Args:
            bureaucratic_stability: Administrative continuity (0-100)
            religious_legitimacy: Ideological authority (0-100)
            economic_productivity: Surplus generation (0-100)
            military_capacity: Defense/expansion capability (0-100)
            
        Returns:
            Resilience analysis
        """
        # Weighted resilience score
        weights = {
            'bureaucratic': 0.35,
            'religious': 0.25,
            'economic': 0.25,
            'military': 0.15
        }
        
        overall = (
            bureaucratic_stability * weights['bureaucratic'] +
            religious_legitimacy * weights['religious'] +
            economic_productivity * weights['economic'] +
            military_capacity * weights['military']
        )
        
        # Vulnerability assessment
        vulnerabilities = []
        if bureaucratic_stability < 50:
            vulnerabilities.append("Administrative fragmentation risk")
        if religious_legitimacy < 50:
            vulnerabilities.append("Ideological crisis potential")
        if economic_productivity < 50:
            vulnerabilities.append("Fiscal collapse danger")
        if military_capacity < 50:
            vulnerabilities.append("External conquest vulnerability")
        
        # Predict outcome
        if overall > 75:
            prediction = "Stable - likely to persist for centuries"
        elif overall > 50:
            prediction = "Moderate stability - vulnerable to crisis"
        elif overall > 30:
            prediction = "Fragile - collapse likely within generations"
        else:
            prediction = "Critical - imminent collapse or transformation"
        
        return {
            'overall_resilience': overall,
            'bureaucratic_stability': bureaucratic_stability,
            'religious_legitimacy': religious_legitimacy,
            'economic_productivity': economic_productivity,
            'military_capacity': military_capacity,
            'vulnerabilities': vulnerabilities,
            'prediction': prediction
        }
    
    def compare_infrastructure_power(self) -> Dict[str, Dict[str, any]]:
        """
        Compare infrastructure control as source of political power.
        
        Returns:
            Infrastructure power comparison
        """
        return {
            'china': {
                'key_infrastructure': 'Rivers, canals, irrigation',
                'political_significance': 'Hydraulic society - water control = legitimacy',
                'deity_connection': 'Emperor as cosmic regulator of floods',
                'failure_mode': 'Flood = divine displeasure = rebellion',
                'power_metric': 'Capacity to mobilize corvée labor for waterworks'
            },
            'rome': {
                'key_infrastructure': 'Roads, aqueducts, ports',
                'political_significance': 'Military mobility + urban provisioning',
                'deity_connection': 'Engineering as civic virtue, not cosmic',
                'failure_mode': 'Infrastructure decay = frontier loss',
                'power_metric': 'Road network extent'
            },
            'mesopotamia': {
                'key_infrastructure': 'Irrigation canals',
                'political_significance': 'Temple-state control of water',
                'deity_connection': 'Gods as landlords demanding irrigation',
                'failure_mode': 'Salinization = agricultural collapse',
                'power_metric': 'Canal maintenance capacity'
            },
            'comparison': 'Infrastructure control central to all agrarian civilizations; China unique in cosmic-political linkage'
        }
