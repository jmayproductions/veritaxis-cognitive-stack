"""
Policy Cascade Simulator

Maps media → moral panic → institutional → policy feedback loops.
"""

from typing import List, Dict, Any


class PolicyCascadeSimulator:
    """
    Simulates how media triggers cascade into institutional and policy changes.
    
    Based on moral panic analysis from Satanic Panic, Islamophobia, etc.
    """
    
    def __init__(self):
        self.name = "PolicyCascadeSimulator"
        
    def simulate_cascade(self,
                        media_trigger: str,
                        emotional_saturation: float,
                        institutional_actors: List[str],
                        mass_uptake: float) -> Dict[str, Any]:
        """
        Simulate complete media → policy cascade.
        
        Args:
            media_trigger: Initial media event/coverage
            emotional_saturation: Intensity of emotive content (0-100)
            institutional_actors: List of institutions that amplify
            mass_uptake: Public response intensity (0-100)
            
        Returns:
            Complete cascade analysis
        """
        # Calculate cascade phases
        phases = {
            'media_phase': self._media_phase(media_trigger, emotional_saturation),
            'emotional_amplification': self._emotional_phase(emotional_saturation),
            'mass_uptake_phase': self._mass_uptake_phase(mass_uptake),
            'institutional_response': self._institutional_phase(institutional_actors),
            'policy_outcomes': self._policy_phase(institutional_actors, mass_uptake),
            'fossilization': self._fossilization_phase(len(institutional_actors), mass_uptake)
        }
        
        # Overall cascade strength
        cascade_strength = self._calculate_cascade_strength(
            emotional_saturation, mass_uptake, len(institutional_actors)
        )
        
        return {
            'media_trigger': media_trigger,
            'cascade_strength': cascade_strength,
            'phases': phases,
            'timeline': self._estimate_timeline(cascade_strength),
            'predicted_damage': self._predict_damage(cascade_strength),
            'reversibility': self._assess_reversibility(cascade_strength)
        }
    
    def _media_phase(self, trigger: str, saturation: float) -> List[str]:
        """Media phase components"""
        components = [f"Trigger: {trigger}"]
        
        if saturation > 60:
            components.extend([
                "Sensational coverage",
                "Expert testimony solicited",
                "Survivor narratives featured",
                "24/7 news cycle engagement"
            ])
        else:
            components.extend([
                "Moderate coverage",
                "Some expert commentary"
            ])
        
        return components
    
    def _emotional_phase(self, saturation: float) -> List[str]:
        """Emotional amplification phase"""
        if saturation > 70:
            return [
                "Graphic descriptions of abuse/threat",
                "Child victim focus for maximum sympathy",
                "Moral outrage cultivation",
                "Fear and sympathy evoked simultaneously",
                "Dehumanization of perpetrators"
            ]
        elif saturation > 50:
            return [
                "Emotional framing present",
                "Victim narratives emphasized",
                "Threat portrayed seriously"
            ]
        else:
            return ["Minimal emotional content"]
    
    def _mass_uptake_phase(self, uptake: float) -> List[str]:
        """Mass public response phase"""
        if uptake > 70:
            return [
                "Viewers internalize threat deeply",
                "Social contagion of panic",
                "Vocal demand for action",
                "Community mobilization",
                "Grassroots pressure campaigns"
            ]
        elif uptake > 50:
            return [
                "Moderate public concern",
                "Some mobilization",
                "Calls for investigation"
            ]
        else:
            return ["Limited public response"]
    
    def _institutional_phase(self, actors: List[str]) -> List[str]:
        """Institutional amplification phase"""
        responses = []
        
        if any("court" in a.lower() or "legal" in a.lower() for a in actors):
            responses.append("Legal system prosecutions launched")
        if any("police" in a.lower() or "law enforcement" in a.lower() for a in actors):
            responses.append("Law enforcement task forces created")
        if any("school" in a.lower() or "education" in a.lower() for a in actors):
            responses.append("School/educational policy changes")
        if any("church" in a.lower() or "religious" in a.lower() for a in actors):
            responses.append("Religious institution mobilization")
        if any("media" in a.lower() for a in actors):
            responses.append("Media amplification loop")
        
        if len(actors) > 3:
            responses.append("Multi-institutional coordination")
        
        return responses if responses else ["Minimal institutional response"]
    
    def _policy_phase(self, actors: List[str], uptake: float) -> List[str]:
        """Policy outcome predictions"""
        policies = []
        
        policy_pressure = len(actors) * 15 + uptake * 0.5
        
        if policy_pressure > 100:
            policies.extend([
                "Emergency legislation passed",
                "Regulatory overhauls",
                "New enforcement mechanisms",
                "Funding reallocations",
                "Institutional restructuring"
            ])
        elif policy_pressure > 70:
            policies.extend([
                "Moderate policy changes",
                "Enhanced regulations",
                "Increased oversight"
            ])
        elif policy_pressure > 40:
            policies.append("Minor policy adjustments")
        else:
            policies.append("No significant policy changes")
        
        return policies
    
    def _fossilization_phase(self, actor_count: int, uptake: float) -> Dict[str, Any]:
        """Policy fossilization analysis"""
        fossilization_score = (actor_count * 20) + (uptake * 0.3)
        
        if fossilization_score > 80:
            risk = "Very High"
            description = "Policies will persist decades after panic subsides"
        elif fossilization_score > 60:
            risk = "High"
            description = "Many policies will remain long-term"
        elif fossilization_score > 40:
            risk = "Moderate"
            description = "Some policies may persist"
        else:
            risk = "Low"
            description = "Policies likely temporary"
        
        return {
            'fossilization_risk': risk,
            'score': min(fossilization_score, 100),
            'description': description,
            'mechanisms': self._fossilization_mechanisms(fossilization_score)
        }
    
    def _fossilization_mechanisms(self, score: float) -> List[str]:
        """How policies become permanent"""
        mechanisms = []
        
        if score > 40:
            mechanisms.append("Institutional memory embedded")
        if score > 60:
            mechanisms.extend([
                "Bureaucratic inertia",
                "Vested interests in maintaining policies"
            ])
        if score > 80:
            mechanisms.extend([
                "Precedents set for future panics",
                "Difficult/impossible to reverse without crisis",
                "New professional classes depend on policies"
            ])
        
        return mechanisms
    
    def _calculate_cascade_strength(self,
                                   emotional: float,
                                   mass_uptake: float,
                                   institutional_count: int) -> float:
        """Calculate overall cascade strength"""
        # Weighted scoring
        emotional_weight = emotional * 0.3
        uptake_weight = mass_uptake * 0.4
        institutional_weight = min(institutional_count * 15, 30)
        
        return min(emotional_weight + uptake_weight + institutional_weight, 100.0)
    
    def _estimate_timeline(self, strength: float) -> str:
        """Estimate cascade timeline"""
        if strength > 80:
            return "Rapid - weeks to months for full cascade"
        elif strength > 60:
            return "Moderate - months to 1-2 years"
        elif strength > 40:
            return "Slow - 2-5 years"
        else:
            return "Minimal - may not fully cascade"
    
    def _predict_damage(self, strength: float) -> Dict[str, List[str]]:
        """Predict structural damage from panic"""
        damage = {
            'individual': [],
            'community': [],
            'institutional': [],
            'societal': []
        }
        
        if strength > 60:
            damage['individual'] = [
                "Wrongful accusations/convictions",
                "Destroyed families",
                "Lost careers/reputations"
            ]
        
        if strength > 70:
            damage['community'] = [
                "Targeted communities dispersed",
                "Stigmatization persists",
                "Trust breakdowns"
            ]
        
        if strength > 80:
            damage['institutional'] = [
                "Institutional overreach normalized",
                "Civil liberties eroded",
                "Precedents set for future panics"
            ]
            damage['societal'] = [
                "Long-term policy distortions",
                "Resources misallocated",
                "Moral panic playbook established"
            ]
        
        return damage
    
    def _assess_reversibility(self, strength: float) -> str:
        """Assess how reversible cascade effects are"""
        if strength > 80:
            return "Very difficult - structural changes deeply embedded"
        elif strength > 60:
            return "Difficult - requires sustained counter-mobilization"
        elif strength > 40:
            return "Possible - with evidence and advocacy"
        else:
            return "Easy - minimal structural changes"
    
    def model_specific_cascade(self, panic_type: str) -> Dict[str, Any]:
        """
        Model specific historical moral panic cascade.
        
        Args:
            panic_type: "satanic_panic", "islamophobia", "anti_polygamy"
            
        Returns:
            Historical cascade model
        """
        cascades = {
            'satanic_panic': {
                'media_trigger': 'Michelle Remembers (1980), McMartin allegations (1983)',
                'emotional_saturation': 90.0,
                'institutional_actors': [
                    'District Attorneys',
                    'Social workers',
                    'Therapists',
                    'Christian media',
                    'Daycare regulators'
                ],
                'mass_uptake': 85.0,
                'policy_outcomes': [
                    'Daycare licensing overhaul',
                    'Mandatory reporting expansion',
                    'SRA training requirements',
                    'Recovered memory legitimization'
                ],
                'structural_damage': [
                    'Hundreds wrongfully convicted',
                    'Families destroyed',
                    'Daycare industry disrupted',
                    'Therapeutic malpractice precedents'
                ],
                'collapse_timeline': '1990s-2000s'
            },
            'islamophobia': {
                'media_trigger': '9/11 attacks + "Not Without My Daughter" narratives',
                'emotional_saturation': 95.0,
                'institutional_actors': [
                    'Federal law enforcement',
                    'Immigration agencies',
                    'Military/intelligence',
                    'Mainstream media',
                    'Policy makers'
                ],
                'mass_uptake': 80.0,
                'policy_outcomes': [
                    'PATRIOT Act surveillance',
                    'Muslim registry proposals',
                    'Immigration bans',
                    'Drone warfare expansion',
                    'Islamophobia normalization'
                ],
                'structural_damage': [
                    'Mass surveillance of Muslim communities',
                    'Civil liberties erosion',
                    'Geopolitical violence',
                    'Generational trauma'
                ],
                'collapse_timeline': 'Ongoing - no collapse yet'
            },
            'anti_polygamy': {
                'media_trigger': 'FLDS escape narratives + YFZ Ranch coverage',
                'emotional_saturation': 75.0,
                'institutional_actors': [
                    'Texas CPS',
                    'Law enforcement',
                    'Media outlets',
                    'Anti-polygamy activists'
                ],
                'mass_uptake': 70.0,
                'policy_outcomes': [
                    'YFZ Ranch raid (400+ children removed)',
                    'FLDS asset seizures',
                    'Polygamy enforcement intensified',
                    'Housing discrimination'
                ],
                'structural_damage': [
                    'Families permanently separated',
                    'Communities dispersed',
                    'Religious freedom erosion',
                    'Ongoing stigmatization'
                ],
                'collapse_timeline': 'Partial - some moderation post-2008'
            }
        }
        
        cascade = cascades.get(panic_type, {})
        if cascade:
            cascade['cascade_analysis'] = self.simulate_cascade(
                media_trigger=cascade.get('media_trigger', ''),
                emotional_saturation=cascade.get('emotional_saturation', 0),
                institutional_actors=cascade.get('institutional_actors', []),
                mass_uptake=cascade.get('mass_uptake', 0)
            )
        
        return cascade
    
    def predict_future_cascade_risk(self,
                                    potential_trigger: str,
                                    current_tensions: float,
                                    media_landscape: str) -> Dict[str, Any]:
        """
        Predict risk of future moral panic cascade.
        
        Args:
            potential_trigger: Potential triggering event
            current_tensions: Existing social tensions (0-100)
            media_landscape: "fragmented", "consolidated", "social_media_dominated"
            
        Returns:
            Risk assessment
        """
        base_risk = current_tensions * 0.5
        
        # Media landscape modifier
        media_modifiers = {
            'fragmented': 0.7,  # Harder to create unified panic
            'consolidated': 1.2,  # Easier to amplify
            'social_media_dominated': 1.5  # Rapid viral spread
        }
        
        modifier = media_modifiers.get(media_landscape, 1.0)
        risk_score = min(base_risk * modifier, 100.0)
        
        if risk_score > 70:
            assessment = "High risk - conditions favorable for cascade"
        elif risk_score > 50:
            assessment = "Moderate risk - cascade possible with right trigger"
        elif risk_score > 30:
            assessment = "Low risk - would require extraordinary trigger"
        else:
            assessment = "Minimal risk - current conditions not conducive"
        
        return {
            'potential_trigger': potential_trigger,
            'current_tensions': current_tensions,
            'media_landscape': media_landscape,
            'risk_score': risk_score,
            'assessment': assessment,
            'preventive_measures': self._preventive_measures(risk_score)
        }
    
    def _preventive_measures(self, risk: float) -> List[str]:
        """Suggest preventive measures for moral panic"""
        measures = [
            "Promote evidence-based policy making",
            "Encourage media literacy",
            "Support civil liberties organizations"
        ]
        
        if risk > 50:
            measures.extend([
                "Strengthen institutional safeguards",
                "Build counter-narrative capacity",
                "Document historical panic patterns"
            ])
        
        if risk > 70:
            measures.extend([
                "Emergency civil liberties protections",
                "Rapid response networks",
                "Pre-emptive community organizing"
            ])
        
        return measures
