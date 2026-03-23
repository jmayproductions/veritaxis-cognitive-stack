"""
Socioreligious Reform Modeler

Analyzes syncretic movements, revolutionary theocracies, and reform attempts.
"""

from typing import Dict, List, Optional
from ..schemas import SectarianMovement


class SocioreligiousReformModeler:
    """
    Models religious-political reform movements and syncretic ideologies.
    
    Focuses on:
    - Hybrid religious systems
    - Revolutionary theocracies  
    - Reform success/failure patterns
    - Syncretic doctrine formation
    """
    
    def __init__(self):
        self.name = "SocioreligiousReformModeler"
        
    def model_syncretic_movement(self,
                                 name: str,
                                 period: str,
                                 founder: str,
                                 source_traditions: List[str],
                                 political_goals: bool,
                                 ascetic_reform: bool,
                                 iconoclastic: bool) -> SectarianMovement:
        """
        Model a syncretic religious-political movement.
        
        Args:
            name: Movement name
            period: Time period
            founder: Charismatic leader
            source_traditions: Religious influences blended
            political_goals: Seeks political power
            ascetic_reform: Moral purification agenda
            iconoclastic: Rejects existing religious symbols
            
        Returns:
            SectarianMovement model
        """
        # Generate ascetic rules if reform-oriented
        ascetic_rules = []
        if ascetic_reform:
            ascetic_rules = self._generate_ascetic_rules(source_traditions)
        
        # Determine anti-establishment stance
        anti_confucian = "Confucian" not in source_traditions and political_goals
        
        # Assess military capacity
        military = political_goals and len(source_traditions) >= 2
        
        # Predict outcome based on factors
        outcome = self._predict_movement_outcome(
            political_goals, military, iconoclastic, len(source_traditions)
        )
        
        return SectarianMovement(
            name=name,
            period=period,
            founder=founder,
            ideology_sources=source_traditions,
            anti_confucian=anti_confucian,
            iconoclastic=iconoclastic,
            ascetic_rules=ascetic_rules,
            political_ambition=political_goals,
            military_capacity=military,
            outcome=outcome
        )
    
    def _generate_ascetic_rules(self, traditions: List[str]) -> List[str]:
        """Generate ascetic rules based on syncretic sources"""
        rules = []
        
        # Christian influence
        if any('Christian' in t or 'Protestant' in t for t in traditions):
            rules.extend([
                "Sabbath observance",
                "Modified communion rituals",
                "Bible reading required",
                "Iconoclasm enforced"
            ])
        
        # Islamic influence
        if any('Islamic' in t or 'Muslim' in t for t in traditions):
            rules.extend([
                "Idol destruction",
                "Strict monotheism",
                "Prayer cycles"
            ])
        
        # Confucian influence
        if any('Confucian' in t for t in traditions):
            rules.extend([
                "Ritual propriety",
                "Hierarchical order",
                "Educational requirements"
            ])
        
        # Taoist influence
        if any('Taoist' in t or 'Tao' in t for t in traditions):
            rules.extend([
                "Alchemical practices",
                "Macrobiotics",
                "Meditation disciplines"
            ])
        
        # Universal puritan elements
        rules.extend([
            "Alcohol prohibition",
            "Opium ban",
            "Sexual purity codes"
        ])
        
        return list(set(rules))  # Remove duplicates
    
    def _predict_movement_outcome(self,
                                  political: bool,
                                  military: bool,
                                  iconoclastic: bool,
                                  ideology_count: int) -> str:
        """Predict movement success/failure"""
        threat_score = 0
        
        if political:
            threat_score += 3
        if military:
            threat_score += 4
        if iconoclastic:
            threat_score += 2
        if ideology_count > 2:
            threat_score += 1  # Syncretism can be powerful
        
        if threat_score >= 7:
            return "suppressed"  # Too threatening to state
        elif threat_score >= 4:
            return "partial_integration"  # Some elements absorbed
        elif threat_score >= 2:
            return "ongoing"  # Persists as heterodox tradition
        else:
            return "success"  # Non-threatening reform succeeds
    
    def analyze_reform_failure(self, reform_type: str) -> Dict[str, any]:
        """
        Analyze why religious-political reforms fail in Confucian context.
        
        Args:
            reform_type: "wang_an_shih", "hundred_days", "taiping"
            
        Returns:
            Failure analysis
        """
        failures = {
            'wang_an_shih': {
                'period': '11th century',
                'goal': 'Centralize fiscal control and rationalize bureaucracy',
                'resistance': [
                    'Provincial governors protecting prebendal income',
                    'Local subordinates with real power',
                    'Customary law inertia',
                    'Guild interests'
                ],
                'outcome': 'Diluted reforms - "watered wine logic"',
                'lesson': 'Rational reform collides with patrimonial interests'
            },
            'hundred_days': {
                'period': '1898',
                'goal': 'Modernize bureaucracy and adopt Western systems',
                'resistance': [
                    'Empress Dowager and conservative faction',
                    'Literati protecting classical education monopoly',
                    'Anti-foreign sentiment',
                    'Lack of military support'
                ],
                'outcome': 'Coup d\'état; reformers executed/exiled',
                'lesson': 'Rapid top-down change without military backing fails'
            },
            'taiping': {
                'period': '1850-1864',
                'goal': 'Overthrow Confucian order; establish Christian theocracy',
                'resistance': [
                    'Qing military (aided by Western powers)',
                    'Gentry class rallying against heterodoxy',
                    'Internal leadership conflicts',
                    'Excessive iconoclasm alienated population'
                ],
                'outcome': 'Military suppression; 20-30 million dead',
                'lesson': 'Revolutionary theocracy too radical; West preferred Qing stability'
            }
        }
        
        return failures.get(reform_type, {
            'error': f'Unknown reform type: {reform_type}'
        })
    
    def model_confucian_reform_resistance(self) -> Dict[str, List[str]]:
        """
        Model systematic Confucian resistance to reform.
        
        Returns:
            Resistance mechanisms
        """
        return {
            'ideological': [
                'Classical canon as unchangeable truth',
                'Innovation = heterodoxy',
                'Harmony > change',
                'Tradition as source of legitimacy'
            ],
            'economic': [
                'Prebendal income streams threatened',
                'Guild interests disrupted',
                'Tax surplus retention at risk',
                'Office purchase investments endangered'
            ],
            'social': [
                'Literati status tied to classical education',
                'Sib/family networks disrupted',
                'Ritual authority undermined',
                'Generational hierarchy challenged'
            ],
            'institutional': [
                'Provincial autonomy reduced',
                'Local subordinates lose real power',
                'Customary law overridden',
                'Examination system devalued'
            ],
            'methods': [
                'Bureaucratic sabotage ("watered wine")',
                'Solidarity among officials',
                'Appeal to tradition',
                'Mobilize conservative factions',
                'Protect prebends through collective action'
            ]
        }
    
    def compare_reform_outcomes(self) -> Dict[str, Dict[str, any]]:
        """
        Compare different reform attempts and their outcomes.
        
        Returns:
            Comparative analysis of reforms
        """
        return {
            'successful_reforms': {
                'exam_expansion': {
                    'description': 'Gradual expansion of examination system',
                    'success_factors': [
                        'Aligned with existing values',
                        'Incremental change',
                        'Preserved literati interests',
                        'Enhanced meritocracy without revolution'
                    ],
                    'outcome': 'Literati class expanded; merit increased'
                },
                'neo_confucianism': {
                    'description': 'Incorporate Buddhist/Taoist metaphysics into Confucianism',
                    'success_factors': [
                        'Framed as classical revival',
                        'Elite intellectual project',
                        'No threat to bureaucracy',
                        'Strengthened orthodoxy'
                    ],
                    'outcome': 'Confucian philosophy deepened; orthodoxy reinforced'
                }
            },
            'failed_reforms': {
                'taiping_theocracy': {
                    'description': 'Revolutionary Christian-Confucian hybrid state',
                    'failure_factors': [
                        'Too radical/iconoclastic',
                        'Military threat to existing order',
                        'Foreign (Christian) influence',
                        'Alienated gentry class'
                    ],
                    'outcome': 'Crushed militarily; massive casualties'
                },
                'wang_an_shih_fiscal': {
                    'description': 'Centralize fiscal control; eliminate corruption',
                    'failure_factors': [
                        'Threatened all officials\' prebends',
                        'Lacked enforcement capacity',
                        'Provincial resistance',
                        'Rational self-interest opposed'
                    ],
                    'outcome': 'Reforms diluted; reverted to status quo'
                }
            },
            'key_insight': 'Reforms succeed when they reinforce existing structures; fail when they threaten established interests'
        }
    
    def generate_syncretic_doctrine(self,
                                   base_tradition: str,
                                   incorporated_elements: List[str]) -> Dict[str, str]:
        """
        Generate syncretic religious doctrine.
        
        Args:
            base_tradition: Primary religious framework
            incorporated_elements: Elements borrowed from other traditions
            
        Returns:
            Syncretic doctrine outline
        """
        doctrine = {
            'base': base_tradition,
            'incorporated': incorporated_elements,
            'synthesis': {}
        }
        
        # T'ai P'ing example: Christian base + Confucian/Taoist elements
        if base_tradition == "Christianity":
            doctrine['synthesis'] = {
                'theology': 'Christian monotheism (Jehovah, Jesus, Holy Spirit)',
                'authority': 'Prophet as divine sibling (Hung = younger brother of Christ)',
                'ritual': 'Modified Protestant rites (tea eucharist, Saturday sabbath)',
                'ethics': 'Puritan asceticism + Confucian propriety',
                'politics': 'Theocratic monarchy (Heavenly Kingdom)',
                'social': 'Gender segregation + foot-binding ban',
                'military': 'Holy war against Confucian "demons"'
            }
            
            if "Confucian" in incorporated_elements:
                doctrine['synthesis']['texts'] = 'Bible + Confucian classics (selectively)'
                doctrine['synthesis']['rituals'] = 'Christian prayers + ancestor rites'
            
            if "Taoist" in incorporated_elements:
                doctrine['synthesis']['magic'] = 'Some alchemical/mystical elements retained'
        
        return doctrine
