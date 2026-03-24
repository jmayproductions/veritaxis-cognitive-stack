"""
Historical Phase Transitioner

Models transitions between historical phases (feudal → bureaucratic → modern).
"""

from typing import Dict, List, Any


class HistoricalPhaseTransitioner:
    """
    Models historical transitions using Weber's developmental logic.
    
    Key transitions:
    - Feudal → Bureaucratic
    - Corvée → Tax state
    - Charismatic → Routinized authority
    - Traditional → Rational-legal legitimacy
    """
    
    def __init__(self):
        self.name = "HistoricalPhaseTransitioner"
        
    def model_feudal_to_bureaucratic(self,
                                     current_centralization: float,
                                     exam_system_present: bool,
                                     military_pressure: float) -> Dict[str, Any]:
        """
        Model transition from feudal to bureaucratic state.
        
        Args:
            current_centralization: Degree of central control (0-100)
            exam_system_present: Merit-based selection exists
            military_pressure: External threats forcing centralization (0-100)
            
        Returns:
            Transition analysis
        """
        transition_likelihood = 0.0
        factors = []
        
        # Centralization pressure
        if current_centralization < 50:
            transition_likelihood += 0.3
            factors.append("Low centralization creates pressure for reform")
        
        # Exam system
        if exam_system_present:
            transition_likelihood += 0.4
            factors.append("Exam system provides meritocratic alternative to feudal heredity")
        else:
            factors.append("No exam system - feudal aristocracy retains monopoly")
        
        # Military pressure
        if military_pressure > 70:
            transition_likelihood += 0.3
            factors.append("High military threat forces administrative rationalization")
        
        # Resistance factors
        resistance = []
        if current_centralization < 40:
            resistance.append("Feudal lords resist loss of autonomy")
        if not exam_system_present:
            resistance.append("No alternative elite recruitment mechanism")
        
        outcome = self._predict_transition_outcome(transition_likelihood, len(resistance))
        
        return {
            'current_phase': 'Feudal',
            'target_phase': 'Bureaucratic',
            'transition_likelihood': min(transition_likelihood, 1.0) * 100,
            'enabling_factors': factors,
            'resistance_factors': resistance,
            'timeline': self._estimate_timeline(transition_likelihood),
            'predicted_outcome': outcome
        }
    
    def _predict_transition_outcome(self, likelihood: float, resistance_count: int) -> str:
        """Predict transition outcome"""
        if likelihood > 0.7 and resistance_count < 2:
            return "Successful transition over 1-2 generations"
        elif likelihood > 0.5:
            return "Partial transition - hybrid system emerges"
        elif likelihood > 0.3:
            return "Attempted reform fails or diluted (Wang An-shih pattern)"
        else:
            return "Status quo maintained - transition unlikely"
    
    def _estimate_timeline(self, likelihood: float) -> str:
        """Estimate transition timeline"""
        if likelihood > 0.7:
            return "1-2 generations (30-60 years)"
        elif likelihood > 0.5:
            return "2-3 generations (60-90 years)"
        elif likelihood > 0.3:
            return "3-5 generations (90-150 years)"
        else:
            return "Indefinite - structural barriers too strong"
    
    def model_charisma_routinization(self,
                                    years_since_founder: int,
                                    successor_strength: float,
                                    institutional_development: float) -> Dict[str, Any]:
        """
        Model routinization of charisma after founder's death.
        
        Args:
            years_since_founder: Time since charismatic leader died
            successor_strength: Successor's authority (0-100)
            institutional_development: Organizational structure (0-100)
            
        Returns:
            Routinization analysis
        """
        routinization_progress = 0.0
        
        # Time factor
        if years_since_founder > 50:
            routinization_progress += 0.5
        elif years_since_founder > 20:
            routinization_progress += 0.3
        elif years_since_founder > 5:
            routinization_progress += 0.1
        
        # Successor factor
        if successor_strength < 50:
            routinization_progress += 0.3  # Weak successor accelerates routinization
        
        # Institutional factor
        routinization_progress += (institutional_development / 100) * 0.4
        
        # Determine phase
        if routinization_progress > 0.8:
            phase = "Complete routinization"
            description = "Charisma fully transferred to office/tradition"
        elif routinization_progress > 0.5:
            phase = "Advanced routinization"
            description = "Institutional authority dominates, residual charisma in symbols"
        elif routinization_progress > 0.2:
            phase = "Early routinization"
            description = "Struggling to maintain authority without founder"
        else:
            phase = "Charismatic crisis"
            description = "Authority collapsing, successor crisis"
        
        return {
            'years_since_founder': years_since_founder,
            'routinization_progress': routinization_progress * 100,
            'phase': phase,
            'description': description,
            'mechanisms': self._routinization_mechanisms(routinization_progress)
        }
    
    def _routinization_mechanisms(self, progress: float) -> List[str]:
        """Mechanisms by which charisma routinizes"""
        mechanisms = []
        
        if progress > 0.2:
            mechanisms.append("Designation of successor")
        if progress > 0.4:
            mechanisms.append("Hereditary succession established")
        if progress > 0.6:
            mechanisms.append("Institutional offices created")
        if progress > 0.8:
            mechanisms.append("Tradition replaces personal charisma")
        
        return mechanisms
    
    def model_orthodoxy_emergence(self,
                                 competing_schools: int,
                                 state_strength: float,
                                 examination_system: bool) -> Dict[str, Any]:
        """
        Model how orthodoxy emerges from philosophical pluralism.
        
        Args:
            competing_schools: Number of rival philosophies
            state_strength: Imperial power (0-100)
            examination_system: Merit exams tied to doctrine
            
        Returns:
            Orthodoxy emergence analysis
        """
        consolidation_score = 0.0
        
        # Competition factor (more schools = harder to consolidate)
        consolidation_score += max(0, (10 - competing_schools) / 10) * 0.3
        
        # State strength
        consolidation_score += (state_strength / 100) * 0.4
        
        # Exam system
        if examination_system:
            consolidation_score += 0.3
        
        if consolidation_score > 0.7:
            phase = "Dominant orthodoxy"
            timeline = "1-2 generations"
        elif consolidation_score > 0.4:
            phase = "Emerging orthodoxy"
            timeline = "3-5 generations"
        elif consolidation_score > 0.2:
            phase = "Contested pluralism"
            timeline = "Indefinite - no clear victor"
        else:
            phase = "Radical pluralism"
            timeline = "N/A - fragmentation"
        
        return {
            'competing_schools': competing_schools,
            'consolidation_score': consolidation_score * 100,
            'phase': phase,
            'timeline_to_orthodoxy': timeline,
            'mechanisms': self._orthodoxy_mechanisms(consolidation_score, examination_system)
        }
    
    def _orthodoxy_mechanisms(self, score: float, exam_system: bool) -> List[str]:
        """Mechanisms for orthodoxy consolidation"""
        mechanisms = []
        
        if score > 0.3:
            mechanisms.append("State patronage of preferred school")
        if score > 0.5:
            mechanisms.append("Suppression of heterodox teachings")
        if exam_system:
            mechanisms.append("Examination system enforces canonical texts")
        if score > 0.7:
            mechanisms.extend([
                "Book burnings",
                "Censorship boards",
                "Literati monopoly on interpretation"
            ])
        
        return mechanisms
    
    def model_corvee_to_tax_transition(self,
                                      currency_stability: float,
                                      monetization: float,
                                      administrative_capacity: float) -> Dict[str, Any]:
        """
        Model transition from corvée (labor) to tax (money) state.
        
        Args:
            currency_stability: Money system reliability (0-100)
            monetization: Degree of monetary economy (0-100)
            administrative_capacity: Tax collection capability (0-100)
            
        Returns:
            Transition analysis
        """
        transition_score = (
            currency_stability * 0.4 +
            monetization * 0.35 +
            administrative_capacity * 0.25
        ) / 100
        
        if transition_score > 0.7:
            phase = "Tax state"
            description = "Monetary taxation dominant"
        elif transition_score > 0.4:
            phase = "Mixed system"
            description = "Both corvée and tax coexist"
        else:
            phase = "Corvée state"
            description = "Labor taxation dominant"
        
        return {
            'current_phase': phase,
            'transition_score': transition_score * 100,
            'currency_stability': currency_stability,
            'monetization': monetization,
            'administrative_capacity': administrative_capacity,
            'description': description,
            'drivers': self._transition_drivers(transition_score),
            'barriers': self._transition_barriers(transition_score)
        }
    
    def _transition_drivers(self, score: float) -> List[str]:
        """Drivers of corvée → tax transition"""
        drivers = []
        
        if score > 0.3:
            drivers.append("Stable currency enables cash taxation")
        if score > 0.5:
            drivers.append("Merchants prefer cash payments")
        if score > 0.7:
            drivers.extend([
                "Administrative efficiency gains",
                "Corvée becomes impractical at scale"
            ])
        
        return drivers
    
    def _transition_barriers(self, score: float) -> List[str]:
        """Barriers to transition"""
        barriers = []
        
        if score < 0.7:
            barriers.append("Currency instability")
        if score < 0.5:
            barriers.append("Limited monetary economy")
        if score < 0.3:
            barriers.extend([
                "Weak tax collection infrastructure",
                "Population prefers labor to cash payment"
            ])
        
        return barriers
    
    def predict_phase_reversion(self,
                               current_phase: str,
                               crisis_severity: float) -> Dict[str, Any]:
        """
        Predict reversion to earlier phase during crisis.
        
        Args:
            current_phase: "tax_state", "bureaucratic", "rational_legal"
            crisis_severity: Intensity of crisis (0-100)
            
        Returns:
            Reversion prediction
        """
        reversions = {
            'tax_state': {
                'reverts_to': 'corvée_state',
                'trigger_threshold': 70.0,
                'reason': 'Currency collapse forces labor extraction'
            },
            'bureaucratic': {
                'reverts_to': 'patrimonial',
                'trigger_threshold': 80.0,
                'reason': 'Administrative breakdown → personal loyalty networks'
            },
            'rational_legal': {
                'reverts_to': 'traditional',
                'trigger_threshold': 85.0,
                'reason': 'Legal system collapse → customary law'
            }
        }
        
        reversion_data = reversions.get(current_phase, {})
        threshold = reversion_data.get('trigger_threshold', 90.0)
        
        if crisis_severity >= threshold:
            prediction = f"Reversion likely - crisis exceeds threshold"
        elif crisis_severity >= threshold * 0.8:
            prediction = f"Reversion possible - approaching threshold"
        else:
            prediction = f"Phase maintained - crisis manageable"
        
        return {
            'current_phase': current_phase,
            'crisis_severity': crisis_severity,
            'reversion_threshold': threshold,
            'reverts_to': reversion_data.get('reverts_to', 'Unknown'),
            'reason': reversion_data.get('reason', 'N/A'),
            'prediction': prediction
        }
