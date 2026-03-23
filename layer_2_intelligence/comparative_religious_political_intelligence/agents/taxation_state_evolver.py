"""
Taxation State Evolver

Models transitions between corvée and tax-based state systems.
"""

from typing import Dict, Optional
from ..schemas import TaxationSystem, CorveeSystem, TaxState, TaxSystemType


class TaxationStateEvolver:
    """
    Models evolution of taxation systems from labor to monetary.
    
    Based on Weber's corvée-state vs tax-state analysis.
    """
    
    def __init__(self):
        self.name = "TaxationStateEvolver"
        
    def determine_state_model(self,
                             currency_stability: float,
                             military_threat: float,
                             administrative_reach: float) -> TaxSystemType:
        """
        Determine appropriate taxation system.
        
        Args:
            currency_stability: Money economy stability (0-100)
            military_threat: External/internal military pressure (0-100)
            administrative_reach: Bureaucratic control (0-100)
            
        Returns:
            TaxSystemType enum
        """
        if currency_stability < 40 or administrative_reach < 50:
            return TaxSystemType.CORVEE_STATE
        elif military_threat > 70 and currency_stability < 70:
            return TaxSystemType.MIXED_SYSTEM
        elif administrative_reach > 70 and currency_stability > 60:
            return TaxSystemType.TAX_STATE
        else:
            return TaxSystemType.MIXED_SYSTEM
    
    def create_corvee_system(self,
                            project_type: str,
                            territory_size: float,
                            pacification_level: float) -> CorveeSystem:
        """
        Model labor-based taxation system.
        
        Args:
            project_type: "canal", "dike", "wall", "grain_transport"
            territory_size: Scale of territory (arbitrary units)
            pacification_level: Peace/control level (0-100)
            
        Returns:
            CorveeSystem model
        """
        # Base labor requirements
        base_labor = {
            "canal": 1000,
            "dike": 800,
            "wall": 1500,
            "grain_transport": 600
        }
        
        # Pacification modifier
        modifier = 1.5 if pacification_level < 50 else 1.0
        
        laborers = int(base_labor.get(project_type, 500) * territory_size * modifier)
        
        return CorveeSystem(
            laborers_per_project=laborers,
            project_type=project_type,
            territory_size=territory_size,
            pacification_level=pacification_level,
            infrastructure_legitimacy=True  # Rivers/canals = imperial legitimacy
        )
    
    def create_tax_state(self,
                        land_tax_rate: float,
                        currency_stability: float,
                        bureaucratic_trust: float) -> TaxState:
        """
        Model monetary taxation system.
        
        Args:
            land_tax_rate: Tax as % of yield (0-1.0)
            currency_stability: Money system reliability (0-100)
            bureaucratic_trust: Official integrity (0-100)
            
        Returns:
            TaxState model
        """
        # Collection efficiency based on trust and currency
        efficiency = (bureaucratic_trust * 0.4 + currency_stability * 0.6)
        
        return TaxState(
            land_tax_rate=land_tax_rate,
            currency_stability=currency_stability,
            bureaucratic_trust=bureaucratic_trust,
            collection_efficiency=min(efficiency, 95.0)
        )
    
    def model_transition(self,
                        current_system: TaxSystemType,
                        currency_fluctuation: float,
                        imperial_stability: float) -> Dict[str, any]:
        """
        Model transition between taxation systems.
        
        Args:
            current_system: Existing taxation model
            currency_fluctuation: Volatility rate (0-100)
            imperial_stability: State strength (0-100)
            
        Returns:
            Transition analysis
        """
        result = {
            'current_system': current_system,
            'transition_trigger': None,
            'new_system': current_system,
            'resistance_factors': [],
            'timeline': 'N/A'
        }
        
        # Transition to tax-state
        if current_system in [TaxSystemType.CORVEE_STATE, TaxSystemType.MIXED_SYSTEM]:
            if currency_fluctuation < 10 and imperial_stability > 75:
                result['transition_trigger'] = "Currency stabilization + strong central authority"
                result['new_system'] = TaxSystemType.TAX_STATE
                result['resistance_factors'] = [
                    "Local laborers prefer corvée to cash payment",
                    "Officials lose direct control over labor",
                    "Infrastructure projects require cash budgets"
                ]
                result['timeline'] = "2-3 generations"
        
        # Reversion to corvée
        elif current_system == TaxSystemType.TAX_STATE:
            if currency_fluctuation > 50 or imperial_stability < 40:
                result['transition_trigger'] = "Currency collapse or state crisis"
                result['new_system'] = TaxSystemType.CORVEE_STATE
                result['resistance_factors'] = [
                    "Merchants lose tax collection contracts",
                    "Urban population resists forced labor",
                    "Administrative complexity of labor mobilization"
                ]
                result['timeline'] = "1 generation (crisis-driven)"
        
        return result
    
    def calculate_corvee_requirements(self,
                                     project_type: str,
                                     territory_size: float,
                                     pacification_level: float) -> int:
        """
        Calculate labor requirements for infrastructure.
        
        Args:
            project_type: Type of project
            territory_size: Scale factor
            pacification_level: Control level (0-100)
            
        Returns:
            Number of laborers required
        """
        corvee = self.create_corvee_system(project_type, territory_size, pacification_level)
        return corvee.laborers_per_project
    
    def analyze_river_control_importance(self) -> Dict[str, any]:
        """
        Analyze why river/canal control was central to Chinese state power.
        
        Returns:
            River control analysis
        """
        return {
            'economic': [
                'Irrigation = agricultural surplus',
                'Grain transport via Grand Canal',
                'Flood control = population stability',
                'Trade route control'
            ],
            'political': [
                'Infrastructure completion = legitimacy',
                'Capacity to mobilize labor = power',
                'Capital relocation enabled by canals',
                'Regional integration via waterways'
            ],
            'ideological': [
                'Emperor as cosmic regulator (water = harmony)',
                'Flood = divine displeasure with ruler',
                'Successful irrigation = mandate of heaven',
                'Hydraulic society model'
            ],
            'military': [
                'Troop movement via rivers',
                'Supply lines for campaigns',
                'Defensive flood-gates',
                'Control of strategic waterways'
            ],
            'conclusion': 'River control was silent backbone of imperial legitimacy and deity evolution'
        }
    
    def model_quota_levy_system(self,
                               base_quota: float,
                               actual_collection: float,
                               surtax_rate: float = 0.1) -> Dict[str, float]:
        """
        Model quota-based tax collection with prebendal surplus.
        
        Args:
            base_quota: Required delivery to central government
            actual_collection: Real amount extracted from population
            surtax_rate: Official collection fee (default 10%)
            
        Returns:
            Quota system breakdown
        """
        surtax = base_quota * surtax_rate
        total_quota = base_quota + surtax
        surplus = actual_collection - total_quota
        
        return {
            'base_quota': base_quota,
            'surtax': surtax,
            'total_quota': total_quota,
            'actual_collection': actual_collection,
            'surplus_retained': max(0, surplus),
            'effective_tax_rate': (actual_collection / base_quota) if base_quota > 0 else 0,
            'corruption_multiplier': (actual_collection / total_quota) if total_quota > 0 else 1.0
        }
    
    def simulate_crisis_response(self,
                                crisis_type: str,
                                current_system: TaxSystemType) -> Dict[str, any]:
        """
        Simulate taxation system response to crisis.
        
        Args:
            crisis_type: "famine", "war", "inflation", "rebellion"
            current_system: Current taxation model
            
        Returns:
            Crisis response analysis
        """
        responses = {
            'famine': {
                'preferred_system': TaxSystemType.CORVEE_STATE,
                'rationale': 'Mobilize labor for grain transport and distribution',
                'actions': [
                    'Resume corvée labor',
                    'Forced resettlement to irrigation zones',
                    'Suspend tax collection',
                    'Use penal labor for infrastructure'
                ]
            },
            'war': {
                'preferred_system': TaxSystemType.MIXED_SYSTEM,
                'rationale': 'Need both cash (for mercenaries) and labor (for fortifications)',
                'actions': [
                    'Emergency tax levies',
                    'Military conscription',
                    'Corvée for defense works',
                    'Confiscate merchant wealth'
                ]
            },
            'inflation': {
                'preferred_system': TaxSystemType.CORVEE_STATE,
                'rationale': 'Currency worthless; revert to labor/kind taxation',
                'actions': [
                    'Abandon monetary taxation',
                    'Collect taxes in grain/goods',
                    'Corvée labor replaces cash payments',
                    'Price controls fail, labor controls succeed'
                ]
            },
            'rebellion': {
                'preferred_system': TaxSystemType.MIXED_SYSTEM,
                'rationale': 'Need flexibility for military response',
                'actions': [
                    'Suspend regular taxation in contested areas',
                    'Corvée for military logistics',
                    'Emergency levies on loyal regions',
                    'Confiscations from rebels'
                ]
            }
        }
        
        response = responses.get(crisis_type, {
            'preferred_system': current_system,
            'rationale': 'Unknown crisis type',
            'actions': []
        })
        
        response['current_system'] = current_system
        response['transition_required'] = response['preferred_system'] != current_system
        
        return response
