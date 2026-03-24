"""
Weberian Logic Processor

Applies Weberian comparative sociology frameworks to analyze systems.
"""

from typing import Dict, Any, List


class WeberianLogicProcessor:
    """
    Processes comparative analysis using Weberian ideal types and frameworks.
    
    Core concepts:
    - Ideal types (pure models for comparison)
    - Rationalization spectrum
    - Elective affinity (correlation without causation)
    - Charisma vs routine authority
    """
    
    def __init__(self):
        self.name = "WeberianLogicProcessor"
        
    def apply_ideal_type_analysis(self,
                                  empirical_case: Dict[str, Any],
                                  ideal_type: str) -> Dict[str, Any]:
        """
        Compare empirical case to Weberian ideal type.
        
        Args:
            empirical_case: Real-world system data
            ideal_type: "patrimonial", "feudal", "bureaucratic", "charismatic"
            
        Returns:
            Deviation analysis
        """
        ideal_types = {
            'patrimonial': {
                'authority_source': 'Personal loyalty to ruler',
                'administration': 'Household officials',
                'legitimacy': 'Traditional + personal',
                'succession': 'Hereditary or designated',
                'rationalization': 'Low'
            },
            'feudal': {
                'authority_source': 'Contractual oaths',
                'administration': 'Vassal hierarchy',
                'legitimacy': 'Traditional + contractual',
                'succession': 'Hereditary with vassalage',
                'rationalization': 'Low-moderate'
            },
            'bureaucratic': {
                'authority_source': 'Rational-legal rules',
                'administration': 'Impersonal offices',
                'legitimacy': 'Legal-rational',
                'succession': 'Rule-based appointment',
                'rationalization': 'High'
            },
            'charismatic': {
                'authority_source': 'Personal charisma',
                'administration': 'Disciples/followers',
                'legitimacy': 'Extraordinary gifts',
                'succession': 'Crisis (charisma must routinize)',
                'rationalization': 'Variable'
            }
        }
        
        ideal = ideal_types.get(ideal_type, {})
        
        deviations = []
        for key, ideal_value in ideal.items():
            empirical_value = empirical_case.get(key, 'Unknown')
            if empirical_value != ideal_value:
                deviations.append({
                    'dimension': key,
                    'ideal': ideal_value,
                    'empirical': empirical_value,
                    'divergence': self._calculate_divergence(ideal_value, empirical_value)
                })
        
        return {
            'ideal_type': ideal_type,
            'empirical_case': empirical_case,
            'deviations': deviations,
            'fit_score': self._calculate_fit(deviations)
        }
    
    def _calculate_divergence(self, ideal: str, empirical: str) -> str:
        """Calculate qualitative divergence"""
        if ideal == empirical:
            return "Perfect match"
        elif any(word in empirical for word in ideal.split()):
            return "Partial match"
        else:
            return "Significant divergence"
    
    def _calculate_fit(self, deviations: List[Dict]) -> float:
        """Calculate how well empirical case fits ideal type"""
        if not deviations:
            return 100.0
        
        perfect = sum(1 for d in deviations if d['divergence'] == "Perfect match")
        partial = sum(1 for d in deviations if d['divergence'] == "Partial match")
        
        return ((perfect * 1.0) + (partial * 0.5)) / len(deviations) * 100
    
    def assess_elective_affinity(self,
                                element_a: str,
                                element_b: str,
                                correlation_strength: float) -> Dict[str, Any]:
        """
        Assess elective affinity between two elements.
        
        Elective affinity: correlation without direct causation.
        Example: Protestant ethic & capitalism
        
        Args:
            element_a: First element (e.g., "Protestant ethic")
            element_b: Second element (e.g., "Capitalism")
            correlation_strength: Observed correlation (0-100)
            
        Returns:
            Affinity analysis
        """
        return {
            'element_a': element_a,
            'element_b': element_b,
            'correlation_strength': correlation_strength,
            'relationship_type': 'Elective affinity' if correlation_strength > 60 else 'Weak correlation',
            'interpretation': self._interpret_affinity(correlation_strength),
            'caution': 'Correlation does not imply direct causation - mutual reinforcement likely'
        }
    
    def _interpret_affinity(self, strength: float) -> str:
        """Interpret affinity strength"""
        if strength > 80:
            return "Strong mutual reinforcement - elements deeply compatible"
        elif strength > 60:
            return "Moderate affinity - elements tend to co-occur"
        elif strength > 40:
            return "Weak affinity - some correlation present"
        else:
            return "Little to no affinity - elements largely independent"
    
    def analyze_rationalization_process(self,
                                       magic_elimination: float,
                                       ethical_systematization: float,
                                       calculability: float) -> Dict[str, Any]:
        """
        Analyze degree of rationalization (Weberian disenchantment).
        
        Args:
            magic_elimination: Degree of magic removal (0-100)
            ethical_systematization: Unified ethical system (0-100)
            calculability: Predictability and calculation (0-100)
            
        Returns:
            Rationalization analysis
        """
        avg_rationalization = (magic_elimination + ethical_systematization + calculability) / 3
        
        if avg_rationalization > 80:
            level = "Complete rationalization"
            example = "Puritanism - total disenchantment"
        elif avg_rationalization > 60:
            level = "High rationalization"
            example = "Judaism, Islam - ethical monotheism"
        elif avg_rationalization > 40:
            level = "Moderate rationalization"
            example = "Catholicism - sacramental system retained"
        else:
            level = "Low rationalization"
            example = "Confucianism - magic integrated"
        
        return {
            'overall_rationalization': avg_rationalization,
            'magic_elimination': magic_elimination,
            'ethical_systematization': ethical_systematization,
            'calculability': calculability,
            'rationalization_level': level,
            'historical_example': example,
            'implications': self._rationalization_implications(avg_rationalization)
        }
    
    def _rationalization_implications(self, score: float) -> List[str]:
        """Implications of rationalization level"""
        implications = []
        
        if score > 70:
            implications.extend([
                "High compatibility with modern capitalism",
                "Strong work ethic and vocational calling",
                "Reduced ritual/magical worldview",
                "Increased inner-worldly asceticism"
            ])
        else:
            implications.extend([
                "Lower compatibility with rational capitalism",
                "Stronger traditional/magical elements",
                "Ritual and propriety emphasized",
                "World-affirming or escaping orientation"
            ])
        
        return implications
    
    def compare_authority_types(self,
                               system_a: Dict[str, Any],
                               system_b: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compare two authority systems using Weberian typology.
        
        Args:
            system_a: First system with authority type
            system_b: Second system with authority type
            
        Returns:
            Comparative analysis
        """
        return {
            'system_a': {
                'name': system_a.get('name'),
                'authority_type': system_a.get('authority_type'),
                'legitimacy_basis': system_a.get('legitimacy_basis'),
                'stability': system_a.get('stability', 'Unknown')
            },
            'system_b': {
                'name': system_b.get('name'),
                'authority_type': system_b.get('authority_type'),
                'legitimacy_basis': system_b.get('legitimacy_basis'),
                'stability': system_b.get('stability', 'Unknown')
            },
            'key_differences': self._identify_authority_differences(system_a, system_b),
            'structural_consequences': self._authority_consequences(
                system_a.get('authority_type'),
                system_b.get('authority_type')
            )
        }
    
    def _identify_authority_differences(self, a: Dict, b: Dict) -> List[str]:
        """Identify key differences in authority structures"""
        differences = []
        
        if a.get('authority_type') != b.get('authority_type'):
            differences.append(f"Authority type: {a.get('authority_type')} vs {b.get('authority_type')}")
        
        if a.get('legitimacy_basis') != b.get('legitimacy_basis'):
            differences.append(f"Legitimacy: {a.get('legitimacy_basis')} vs {b.get('legitimacy_basis')}")
        
        return differences
    
    def _authority_consequences(self, type_a: str, type_b: str) -> Dict[str, str]:
        """Predict consequences of different authority types"""
        return {
            'succession': f"{type_a} succession differs from {type_b}",
            'stability': "Charismatic < Patrimonial < Feudal < Bureaucratic",
            'rationalization': "Charismatic/Traditional < Patrimonial < Feudal < Bureaucratic (rational-legal)",
            'flexibility': "Bureaucratic systems less flexible than charismatic but more stable"
        }
