"""
Death Scene Investigation Framework
==================================

Comprehensive death scene investigation system based on the "Handbook For Death Scene Investigators"
and standard medical-legal investigation protocols. This framework provides systematic approaches
to death scene processing, body examination, postmortem analysis, and evidence collection.

Core Components:
- Death Scene Processing Protocol
- Body Examination and Documentation
- Postmortem Changes Analysis
- Time of Death Estimation
- Cause and Manner of Death Determination
- Evidence Collection from Human Remains
- Medical Examiner/Coroner Coordination
- Chain of Custody Management
"""

import json
import logging
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any, Union
from dataclasses import dataclass, field
from pathlib import Path
from enum import Enum
import re
import hashlib
import base64

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False


class CauseOfDeath(Enum):
    """Classification of cause of death."""
    NATURAL = "natural"
    ACCIDENT = "accident"
    SUICIDE = "suicide"
    HOMICIDE = "homicide"
    UNDETERMINED = "undetermined"
    PENDING = "pending"


class MannerOfDeath(Enum):
    """Classification of manner of death."""
    NATURAL = "natural"
    ACCIDENTAL = "accidental"
    SUICIDE = "suicide"
    HOMICIDE = "homicide"
    UNDETERMINED = "undetermined"
    PENDING_INVESTIGATION = "pending_investigation"


class PostmortemStage(Enum):
    """Stages of postmortem changes."""
    FRESH = "fresh"
    EARLY_DECOMPOSITION = "early_decomposition"
    ADVANCED_DECOMPOSITION = "advanced_decomposition"
    DRY_REMAINS = "dry_remains"
    SKELETAL_REMAINS = "skeletal_remains"


class BodyPosition(Enum):
    """Body position classifications."""
    SUPINE = "supine"
    PRONE = "prone"
    LEFT_LATERAL = "left_lateral"
    RIGHT_LATERAL = "right_lateral"
    SITTING = "sitting"
    STANDING = "standing"
    FETAL = "fetal"
    OTHER = "other"


@dataclass
class DeathSceneLocation:
    """Death scene location information."""
    address: str
    coordinates: Optional[Tuple[float, float]] = None
    location_type: str = ""  # residence, vehicle, public, outdoor, etc.
    scene_security: str = "unknown"  # secure, compromised, unknown
    access_restrictions: List[str] = field(default_factory=list)
    environmental_conditions: Dict[str, Any] = field(default_factory=dict)
    scene_alterations: List[str] = field(default_factory=list)
    first_responder_actions: List[str] = field(default_factory=list)


@dataclass
class DeceasedInformation:
    """Information about the deceased person."""
    case_number: str
    name: str = "unknown"
    age: Optional[int] = None
    sex: str = "unknown"
    race: str = "unknown"
    height: Optional[float] = None  # in cm
    weight: Optional[float] = None  # in kg
    identifying_features: List[str] = field(default_factory=list)
    medical_history: List[str] = field(default_factory=list)
    medications: List[str] = field(default_factory=list)
    last_seen_alive: Optional[datetime] = None
    found_by: str = ""
    identification_method: str = "visual"  # visual, fingerprints, dental, DNA, etc.


@dataclass
class BodyExamination:
    """Body examination findings."""
    examination_datetime: datetime
    examiner: str
    body_position: BodyPosition
    clothing_description: List[str]
    jewelry_description: List[str]
    visible_injuries: List[Dict[str, Any]]
    postmortem_changes: Dict[str, Any]
    temperature_readings: List[Dict[str, Any]]
    environmental_temperature: Optional[float] = None
    body_location_details: str = ""
    photography_completed: bool = False
    measurements_taken: bool = False
    preliminary_findings: str = ""


@dataclass
class PostmortemChanges:
    """Postmortem changes documentation."""
    rigor_mortis: Dict[str, Any]
    livor_mortis: Dict[str, Any]
    algor_mortis: Dict[str, Any]
    decomposition: Dict[str, Any]
    insect_activity: List[str]
    scavenging_evidence: List[str]
    mummification: bool = False
    adipocere_formation: bool = False
    stage: PostmortemStage = PostmortemStage.FRESH
    estimated_pmi_range: Optional[Tuple[float, float]] = None  # hours


@dataclass
class TimeOfDeathEstimate:
    """Time of death estimation."""
    estimate_datetime: datetime
    estimator: str
    method_used: List[str]
    confidence_level: str  # high, medium, low
    minimum_time: Optional[datetime] = None
    maximum_time: Optional[datetime] = None
    factors_considered: List[str] = field(default_factory=list)
    limitations: List[str] = field(default_factory=list)
    supporting_evidence: List[str] = field(default_factory=list)


@dataclass
class EvidenceFromRemains:
    """Evidence collected from human remains."""
    evidence_id: str
    evidence_type: str
    collection_method: str
    collection_datetime: datetime
    collector: str
    location_on_body: str
    description: str
    chain_of_custody: List[Dict[str, Any]]
    analysis_requested: List[str]
    storage_requirements: str
    disposition: str = "pending"


class DeathSceneProcessor:
    """
    Main death scene processing system implementing standard protocols.
    """
    
    def __init__(self, case_number: str, investigator: str):
        self.case_number = case_number
        self.investigator = investigator
        self.logger = logging.getLogger(f'DeathSceneProcessor-{case_number}')
        self._setup_logging()
        
        # Scene documentation
        self.scene_location: Optional[DeathSceneLocation] = None
        self.deceased_info: Optional[DeceasedInformation] = None
        self.body_examination: Optional[BodyExamination] = None
        self.postmortem_changes: Optional[PostmortemChanges] = None
        self.time_of_death: Optional[TimeOfDeathEstimate] = None
        self.evidence_collected: List[EvidenceFromRemains] = []
        
        # Investigation timeline
        self.investigation_timeline: List[Dict[str, Any]] = []
        self.notifications_made: List[Dict[str, Any]] = []
        self.agencies_involved: List[str] = []
        
        # Quality control
        self.checklist_completed: Dict[str, bool] = {}
        self.review_notes: List[str] = []
        
        self._initialize_checklist()
    
    def _setup_logging(self):
        """Configure logging for death scene processing."""
        self.logger.setLevel(logging.INFO)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
    
    def _initialize_checklist(self):
        """Initialize investigation checklist."""
        self.checklist_completed = {
            'scene_security_established': False,
            'scene_photographs_taken': False,
            'body_position_documented': False,
            'body_examination_completed': False,
            'evidence_collected': False,
            'measurements_recorded': False,
            'notifications_made': False,
            'chain_of_custody_established': False,
            'preliminary_report_completed': False,
            'scene_released': False
        }
    
    def secure_scene(self, location: DeathSceneLocation) -> bool:
        """Establish and secure the death scene."""
        try:
            self.scene_location = location
            
            # Log initial scene conditions
            self.add_timeline_entry(
                action="scene_secured",
                details=f"Scene secured at {location.address}",
                personnel=self.investigator
            )
            
            # Document initial conditions
            scene_conditions = {
                'arrival_time': datetime.now(),
                'scene_type': location.location_type,
                'security_status': location.scene_security,
                'environmental_conditions': location.environmental_conditions,
                'first_responder_actions': location.first_responder_actions
            }
            
            self.checklist_completed['scene_security_established'] = True
            self.logger.info(f"Scene secured for case {self.case_number}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to secure scene: {e}")
            return False
    
    def document_scene(self, photography_notes: List[str] = None) -> bool:
        """Document the death scene with photographs and notes."""
        try:
            if not self.scene_location:
                raise ValueError("Scene location not established")
            
            # Document photography
            if photography_notes:
                self.add_timeline_entry(
                    action="scene_photography",
                    details=f"Scene photography completed: {len(photography_notes)} photos",
                    personnel=self.investigator
                )
            
            # Overall scene documentation
            scene_documentation = {
                'documentation_time': datetime.now(),
                'weather_conditions': self.scene_location.environmental_conditions.get('weather', 'unknown'),
                'lighting_conditions': self.scene_location.environmental_conditions.get('lighting', 'unknown'),
                'temperature': self.scene_location.environmental_conditions.get('temperature', 'unknown'),
                'humidity': self.scene_location.environmental_conditions.get('humidity', 'unknown'),
                'scene_alterations': self.scene_location.scene_alterations,
                'access_points': self.scene_location.access_restrictions
            }
            
            self.checklist_completed['scene_photographs_taken'] = True
            self.logger.info(f"Scene documentation completed for case {self.case_number}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to document scene: {e}")
            return False
    
    def examine_body(self, examination_data: BodyExamination) -> bool:
        """Conduct systematic body examination."""
        try:
            self.body_examination = examination_data
            
            # Document body position
            self.add_timeline_entry(
                action="body_position_documented",
                details=f"Body found in {examination_data.body_position.value} position",
                personnel=examination_data.examiner
            )
            
            # Document visible injuries
            if examination_data.visible_injuries:
                injury_summary = f"{len(examination_data.visible_injuries)} visible injuries documented"
                self.add_timeline_entry(
                    action="injuries_documented",
                    details=injury_summary,
                    personnel=examination_data.examiner
                )
            
            # Temperature readings for time of death estimation
            if examination_data.temperature_readings:
                temp_data = examination_data.temperature_readings[-1]  # Most recent
                self.add_timeline_entry(
                    action="temperature_recorded",
                    details=f"Body temperature: {temp_data.get('temperature', 'unknown')}°C",
                    personnel=examination_data.examiner
                )
            
            self.checklist_completed['body_position_documented'] = True
            self.checklist_completed['body_examination_completed'] = True
            self.logger.info(f"Body examination completed for case {self.case_number}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to examine body: {e}")
            return False
    
    def assess_postmortem_changes(self, changes: PostmortemChanges) -> bool:
        """Assess and document postmortem changes."""
        try:
            self.postmortem_changes = changes
            
            # Document rigor mortis
            rigor_status = changes.rigor_mortis.get('overall_status', 'unknown')
            self.add_timeline_entry(
                action="rigor_mortis_assessed",
                details=f"Rigor mortis: {rigor_status}",
                personnel=self.investigator
            )
            
            # Document livor mortis
            livor_status = changes.livor_mortis.get('distribution', 'unknown')
            self.add_timeline_entry(
                action="livor_mortis_assessed",
                details=f"Livor mortis: {livor_status}",
                personnel=self.investigator
            )
            
            # Document decomposition stage
            self.add_timeline_entry(
                action="decomposition_assessed",
                details=f"Decomposition stage: {changes.stage.value}",
                personnel=self.investigator
            )
            
            # Estimate PMI if possible
            if changes.estimated_pmi_range:
                pmi_min, pmi_max = changes.estimated_pmi_range
                self.add_timeline_entry(
                    action="pmi_estimated",
                    details=f"Estimated PMI: {pmi_min:.1f}-{pmi_max:.1f} hours",
                    personnel=self.investigator
                )
            
            self.logger.info(f"Postmortem changes assessed for case {self.case_number}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to assess postmortem changes: {e}")
            return False
    
    def collect_evidence(self, evidence: EvidenceFromRemains) -> bool:
        """Collect and document evidence from human remains."""
        try:
            # Establish chain of custody
            custody_entry = {
                'datetime': datetime.now(),
                'action': 'collected',
                'personnel': evidence.collector,
                'location': evidence.location_on_body,
                'condition': 'as_found'
            }
            
            evidence.chain_of_custody.append(custody_entry)
            self.evidence_collected.append(evidence)
            
            # Log evidence collection
            self.add_timeline_entry(
                action="evidence_collected",
                details=f"Evidence {evidence.evidence_id}: {evidence.evidence_type}",
                personnel=evidence.collector
            )
            
            self.checklist_completed['evidence_collected'] = True
            self.checklist_completed['chain_of_custody_established'] = True
            
            self.logger.info(f"Evidence {evidence.evidence_id} collected for case {self.case_number}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to collect evidence: {e}")
            return False
    
    def estimate_time_of_death(self, estimate: TimeOfDeathEstimate) -> bool:
        """Record time of death estimation."""
        try:
            self.time_of_death = estimate
            
            # Log time of death estimate
            estimate_details = f"TOD estimated: {estimate.minimum_time} to {estimate.maximum_time}"
            self.add_timeline_entry(
                action="time_of_death_estimated",
                details=estimate_details,
                personnel=estimate.estimator
            )
            
            self.logger.info(f"Time of death estimated for case {self.case_number}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to estimate time of death: {e}")
            return False
    
    def make_notifications(self, notification_list: List[Dict[str, Any]]) -> bool:
        """Make required notifications."""
        try:
            for notification in notification_list:
                self.notifications_made.append({
                    'datetime': datetime.now(),
                    'recipient': notification.get('recipient', ''),
                    'method': notification.get('method', ''),
                    'content': notification.get('content', ''),
                    'notified_by': self.investigator
                })
                
                self.add_timeline_entry(
                    action="notification_made",
                    details=f"Notified {notification.get('recipient', 'unknown')}",
                    personnel=self.investigator
                )
            
            self.checklist_completed['notifications_made'] = True
            self.logger.info(f"Notifications completed for case {self.case_number}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to make notifications: {e}")
            return False
    
    def add_timeline_entry(self, action: str, details: str, personnel: str):
        """Add entry to investigation timeline."""
        self.investigation_timeline.append({
            'datetime': datetime.now(),
            'action': action,
            'details': details,
            'personnel': personnel
        })
    
    def get_case_summary(self) -> Dict[str, Any]:
        """Generate comprehensive case summary."""
        return {
            'case_information': {
                'case_number': self.case_number,
                'investigator': self.investigator,
                'investigation_date': self.investigation_timeline[0]['datetime'] if self.investigation_timeline else None
            },
            'scene_information': {
                'location': self.scene_location.__dict__ if self.scene_location else None,
                'environmental_conditions': self.scene_location.environmental_conditions if self.scene_location else {}
            },
            'deceased_information': self.deceased_info.__dict__ if self.deceased_info else None,
            'body_examination': self.body_examination.__dict__ if self.body_examination else None,
            'postmortem_changes': self.postmortem_changes.__dict__ if self.postmortem_changes else None,
            'time_of_death_estimate': self.time_of_death.__dict__ if self.time_of_death else None,
            'evidence_collected': [evidence.__dict__ for evidence in self.evidence_collected],
            'notifications_made': self.notifications_made,
            'investigation_timeline': self.investigation_timeline,
            'checklist_status': self.checklist_completed,
            'case_completion_percentage': self._calculate_completion_percentage()
        }
    
    def _calculate_completion_percentage(self) -> float:
        """Calculate investigation completion percentage."""
        completed_items = sum(1 for completed in self.checklist_completed.values() if completed)
        total_items = len(self.checklist_completed)
        return (completed_items / total_items) * 100 if total_items > 0 else 0.0
    
    def generate_preliminary_report(self) -> str:
        """Generate preliminary death investigation report."""
        case_summary = self.get_case_summary()
        
        report = f"""
PRELIMINARY DEATH INVESTIGATION REPORT
Case Number: {self.case_number}
Investigator: {self.investigator}
Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

SCENE INFORMATION:
- Location: {self.scene_location.address if self.scene_location else 'Unknown'}
- Scene Type: {self.scene_location.location_type if self.scene_location else 'Unknown'}
- Environmental Conditions: {self.scene_location.environmental_conditions if self.scene_location else 'Not documented'}

DECEASED INFORMATION:
- Name: {self.deceased_info.name if self.deceased_info else 'Unknown'}
- Age: {self.deceased_info.age if self.deceased_info else 'Unknown'}
- Sex: {self.deceased_info.sex if self.deceased_info else 'Unknown'}

BODY EXAMINATION:
- Position: {self.body_examination.body_position.value if self.body_examination else 'Not documented'}
- Visible Injuries: {len(self.body_examination.visible_injuries) if self.body_examination else 0} documented
- Clothing: {', '.join(self.body_examination.clothing_description) if self.body_examination else 'Not documented'}

POSTMORTEM CHANGES:
- Decomposition Stage: {self.postmortem_changes.stage.value if self.postmortem_changes else 'Not assessed'}
- Estimated PMI: {f"{self.postmortem_changes.estimated_pmi_range[0]:.1f}-{self.postmortem_changes.estimated_pmi_range[1]:.1f} hours" if self.postmortem_changes and self.postmortem_changes.estimated_pmi_range else 'Not estimated'}

TIME OF DEATH ESTIMATE:
- Range: {f"{self.time_of_death.minimum_time} to {self.time_of_death.maximum_time}" if self.time_of_death else 'Not estimated'}
- Confidence: {self.time_of_death.confidence_level if self.time_of_death else 'N/A'}

EVIDENCE COLLECTED:
{chr(10).join([f"- {evidence.evidence_id}: {evidence.evidence_type}" for evidence in self.evidence_collected])}

INVESTIGATION STATUS:
- Completion: {self._calculate_completion_percentage():.1f}%
- Items Completed: {sum(1 for completed in self.checklist_completed.values() if completed)}/{len(self.checklist_completed)}

PRELIMINARY FINDINGS:
{self.body_examination.preliminary_findings if self.body_examination else 'No preliminary findings documented'}

NEXT STEPS:
- Autopsy examination recommended
- Toxicology analysis pending
- Additional investigation as warranted

Report generated on {datetime.now().strftime('%Y-%m-%d at %H:%M:%S')}
        """
        
        self.checklist_completed['preliminary_report_completed'] = True
        return report.strip()


class PostmortemAnalyzer:
    """
    Specialized analyzer for postmortem changes and time of death estimation.
    """
    
    def __init__(self):
        self.logger = logging.getLogger('PostmortemAnalyzer')
        self._setup_logging()
        
        # Reference data for analysis
        self.temperature_decay_rates = {
            'normal_adult': 1.0,  # °C per hour (Henssge method)
            'child': 1.2,
            'elderly': 0.8,
            'obese': 0.7,
            'thin': 1.3
        }
        
        self.rigor_progression = {
            'onset': (2, 6),  # hours
            'full_development': (6, 12),
            'disappearance_start': (24, 36),
            'complete_disappearance': (48, 72)
        }
        
        self.livor_progression = {
            'onset': (0.5, 2),  # hours
            'well_developed': (6, 12),
            'fixed': (8, 12)
        }
    
    def _setup_logging(self):
        """Configure logging for postmortem analyzer."""
        self.logger.setLevel(logging.INFO)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
    
    def analyze_rigor_mortis(self, rigor_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze rigor mortis progression for PMI estimation."""
        analysis = {
            'overall_assessment': 'unknown',
            'estimated_pmi_range': None,
            'factors_affecting': [],
            'reliability': 'low'
        }
        
        try:
            # Assess overall rigor status
            jaw_rigor = rigor_data.get('jaw', 'unknown')
            neck_rigor = rigor_data.get('neck', 'unknown')
            upper_extremities = rigor_data.get('upper_extremities', 'unknown')
            lower_extremities = rigor_data.get('lower_extremities', 'unknown')
            
            # Determine progression stage
            rigor_present = []
            if jaw_rigor == 'present':
                rigor_present.append('jaw')
            if neck_rigor == 'present':
                rigor_present.append('neck')
            if upper_extremities == 'present':
                rigor_present.append('upper_extremities')
            if lower_extremities == 'present':
                rigor_present.append('lower_extremities')
            
            # Estimate PMI based on rigor progression
            if not rigor_present:
                analysis['overall_assessment'] = 'absent'
                analysis['estimated_pmi_range'] = (0, 2)  # Very early or very late
            elif len(rigor_present) == 1 and 'jaw' in rigor_present:
                analysis['overall_assessment'] = 'early_onset'
                analysis['estimated_pmi_range'] = (2, 6)
            elif len(rigor_present) >= 2:
                analysis['overall_assessment'] = 'well_developed'
                analysis['estimated_pmi_range'] = (6, 12)
            
            # Consider environmental factors
            temperature = rigor_data.get('environmental_temperature', 20)
            if temperature < 10:
                analysis['factors_affecting'].append('cold_environment_delays_rigor')
            elif temperature > 30:
                analysis['factors_affecting'].append('hot_environment_accelerates_rigor')
            
            # Physical factors
            body_type = rigor_data.get('body_type', 'normal')
            if body_type == 'muscular':
                analysis['factors_affecting'].append('muscular_build_affects_rigor')
            elif body_type == 'emaciated':
                analysis['factors_affecting'].append('poor_muscle_mass_affects_rigor')
            
            analysis['reliability'] = 'medium' if len(analysis['factors_affecting']) <= 2 else 'low'
            
        except Exception as e:
            self.logger.error(f"Failed to analyze rigor mortis: {e}")
        
        return analysis
    
    def analyze_livor_mortis(self, livor_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze livor mortis for PMI estimation and body position determination."""
        analysis = {
            'distribution_pattern': 'unknown',
            'fixation_status': 'unknown',
            'estimated_pmi_range': None,
            'body_position_consistency': 'unknown',
            'reliability': 'low'
        }
        
        try:
            # Assess distribution
            distribution = livor_data.get('distribution', 'unknown')
            intensity = livor_data.get('intensity', 'unknown')
            fixation = livor_data.get('fixation_test', 'unknown')
            
            analysis['distribution_pattern'] = distribution
            analysis['fixation_status'] = fixation
            
            # Estimate PMI based on livor development
            if intensity == 'none':
                analysis['estimated_pmi_range'] = (0, 0.5)
            elif intensity == 'faint':
                analysis['estimated_pmi_range'] = (0.5, 2)
            elif intensity == 'well_developed':
                if fixation == 'not_fixed':
                    analysis['estimated_pmi_range'] = (2, 8)
                elif fixation == 'fixed':
                    analysis['estimated_pmi_range'] = (8, 24)
            
            # Check body position consistency
            found_position = livor_data.get('body_position', 'unknown')
            livor_pattern = livor_data.get('pattern', 'unknown')
            
            if found_position != 'unknown' and livor_pattern != 'unknown':
                if self._check_position_consistency(found_position, livor_pattern):
                    analysis['body_position_consistency'] = 'consistent'
                    analysis['reliability'] = 'high'
                else:
                    analysis['body_position_consistency'] = 'inconsistent'
                    analysis['reliability'] = 'medium'
            
        except Exception as e:
            self.logger.error(f"Failed to analyze livor mortis: {e}")
        
        return analysis
    
    def analyze_algor_mortis(self, temperature_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze body temperature for PMI estimation."""
        analysis = {
            'temperature_loss_rate': 0.0,
            'estimated_pmi_range': None,
            'method_used': 'henssge',
            'reliability': 'low',
            'factors_affecting': []
        }
        
        try:
            body_temp = temperature_data.get('body_temperature', 0)
            ambient_temp = temperature_data.get('ambient_temperature', 20)
            body_weight = temperature_data.get('body_weight', 70)
            clothing_factor = temperature_data.get('clothing_factor', 1.0)
            
            if body_temp > 0:
                # Henssge method (simplified)
                normal_body_temp = 37.2  # °C
                temp_loss = normal_body_temp - body_temp
                
                # Adjust for body weight
                weight_factor = 1.0
                if body_weight < 50:
                    weight_factor = 1.2
                elif body_weight > 90:
                    weight_factor = 0.8
                
                # Adjust for clothing
                adjusted_rate = 1.0 * weight_factor * clothing_factor
                
                # Calculate PMI
                estimated_pmi = temp_loss / adjusted_rate
                
                analysis['temperature_loss_rate'] = adjusted_rate
                analysis['estimated_pmi_range'] = (estimated_pmi * 0.8, estimated_pmi * 1.2)
                
                # Environmental factors
                if abs(ambient_temp - 20) > 5:
                    analysis['factors_affecting'].append('ambient_temperature_variation')
                
                if clothing_factor != 1.0:
                    analysis['factors_affecting'].append('clothing_insulation')
                
                # Reliability assessment
                if len(analysis['factors_affecting']) <= 1:
                    analysis['reliability'] = 'high'
                elif len(analysis['factors_affecting']) <= 2:
                    analysis['reliability'] = 'medium'
                else:
                    analysis['reliability'] = 'low'
            
        except Exception as e:
            self.logger.error(f"Failed to analyze algor mortis: {e}")
        
        return analysis
    
    def analyze_decomposition(self, decomp_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze decomposition stage for extended PMI estimation."""
        analysis = {
            'stage': PostmortemStage.FRESH,
            'estimated_pmi_range': None,
            'environmental_factors': [],
            'reliability': 'low'
        }
        
        try:
            # Assess decomposition indicators
            color_changes = decomp_data.get('color_changes', [])
            bloating = decomp_data.get('bloating', 'none')
            skin_slippage = decomp_data.get('skin_slippage', False)
            tissue_loss = decomp_data.get('tissue_loss', 'none')
            
            # Determine stage
            if not any([bloating != 'none', skin_slippage, tissue_loss != 'none']):
                analysis['stage'] = PostmortemStage.FRESH
                analysis['estimated_pmi_range'] = (0, 72)  # hours
            elif bloating == 'minimal' or skin_slippage:
                analysis['stage'] = PostmortemStage.EARLY_DECOMPOSITION
                analysis['estimated_pmi_range'] = (72, 240)  # 3-10 days
            elif bloating in ['moderate', 'severe'] or tissue_loss == 'moderate':
                analysis['stage'] = PostmortemStage.ADVANCED_DECOMPOSITION
                analysis['estimated_pmi_range'] = (240, 2160)  # 10-90 days
            elif tissue_loss == 'severe':
                analysis['stage'] = PostmortemStage.DRY_REMAINS
                analysis['estimated_pmi_range'] = (2160, 8760)  # 90-365 days
            
            # Environmental factors
            temperature = decomp_data.get('temperature', 20)
            humidity = decomp_data.get('humidity', 50)
            burial_depth = decomp_data.get('burial_depth', 0)
            
            if temperature > 25:
                analysis['environmental_factors'].append('high_temperature_accelerates')
            elif temperature < 10:
                analysis['environmental_factors'].append('low_temperature_retards')
            
            if humidity > 80:
                analysis['environmental_factors'].append('high_humidity_accelerates')
            elif humidity < 30:
                analysis['environmental_factors'].append('low_humidity_retards')
            
            if burial_depth > 0:
                analysis['environmental_factors'].append('burial_retards_decomposition')
            
            # Adjust reliability
            if len(analysis['environmental_factors']) <= 2:
                analysis['reliability'] = 'medium'
            else:
                analysis['reliability'] = 'low'
            
        except Exception as e:
            self.logger.error(f"Failed to analyze decomposition: {e}")
        
        return analysis
    
    def _check_position_consistency(self, body_position: str, livor_pattern: str) -> bool:
        """Check if livor mortis pattern is consistent with body position."""
        consistency_map = {
            'supine': ['posterior', 'back'],
            'prone': ['anterior', 'front'],
            'left_lateral': ['left_side'],
            'right_lateral': ['right_side'],
            'sitting': ['buttocks', 'back_lower']
        }
        
        expected_patterns = consistency_map.get(body_position, [])
        return any(pattern in livor_pattern.lower() for pattern in expected_patterns)
    
    def estimate_combined_pmi(self, rigor_analysis: Dict[str, Any], 
                            livor_analysis: Dict[str, Any],
                            algor_analysis: Dict[str, Any],
                            decomp_analysis: Dict[str, Any] = None) -> Dict[str, Any]:
        """Combine multiple PMI estimation methods for best estimate."""
        combined_estimate = {
            'final_pmi_range': None,
            'confidence_level': 'low',
            'methods_used': [],
            'method_reliability': {},
            'recommendations': []
        }
        
        try:
            estimates = []
            
            # Collect estimates from each method
            if rigor_analysis.get('estimated_pmi_range'):
                estimates.append({
                    'method': 'rigor_mortis',
                    'range': rigor_analysis['estimated_pmi_range'],
                    'reliability': rigor_analysis.get('reliability', 'low')
                })
            
            if livor_analysis.get('estimated_pmi_range'):
                estimates.append({
                    'method': 'livor_mortis', 
                    'range': livor_analysis['estimated_pmi_range'],
                    'reliability': livor_analysis.get('reliability', 'low')
                })
            
            if algor_analysis.get('estimated_pmi_range'):
                estimates.append({
                    'method': 'algor_mortis',
                    'range': algor_analysis['estimated_pmi_range'],
                    'reliability': algor_analysis.get('reliability', 'low')
                })
            
            if decomp_analysis and decomp_analysis.get('estimated_pmi_range'):
                estimates.append({
                    'method': 'decomposition',
                    'range': decomp_analysis['estimated_pmi_range'],
                    'reliability': decomp_analysis.get('reliability', 'low')
                })
            
            if estimates:
                # Weight estimates by reliability
                reliability_weights = {'high': 3, 'medium': 2, 'low': 1}
                
                weighted_min = 0
                weighted_max = 0
                total_weight = 0
                
                for estimate in estimates:
                    weight = reliability_weights.get(estimate['reliability'], 1)
                    weighted_min += estimate['range'][0] * weight
                    weighted_max += estimate['range'][1] * weight
                    total_weight += weight
                    
                    combined_estimate['methods_used'].append(estimate['method'])
                    combined_estimate['method_reliability'][estimate['method']] = estimate['reliability']
                
                if total_weight > 0:
                    final_min = weighted_min / total_weight
                    final_max = weighted_max / total_weight
                    combined_estimate['final_pmi_range'] = (final_min, final_max)
                    
                    # Determine overall confidence
                    high_reliability_count = sum(1 for e in estimates if e['reliability'] == 'high')
                    medium_reliability_count = sum(1 for e in estimates if e['reliability'] == 'medium')
                    
                    if high_reliability_count >= 2:
                        combined_estimate['confidence_level'] = 'high'
                    elif high_reliability_count >= 1 or medium_reliability_count >= 2:
                        combined_estimate['confidence_level'] = 'medium'
                    else:
                        combined_estimate['confidence_level'] = 'low'
                    
                    # Generate recommendations
                    if combined_estimate['confidence_level'] == 'low':
                        combined_estimate['recommendations'].append('Consider additional PMI estimation methods')
                        combined_estimate['recommendations'].append('Entomological analysis may be helpful')
                    
                    if len(estimates) < 3:
                        combined_estimate['recommendations'].append('Additional postmortem markers needed for confirmation')
        
        except Exception as e:
            self.logger.error(f"Failed to combine PMI estimates: {e}")
        
        return combined_estimate


# Example usage and demonstration

def demo_death_scene_investigation():
    """Demonstrate death scene investigation capabilities."""
    print("=== Death Scene Investigation Framework Demo ===\n")
    
    # Create sample case
    case_number = "DSI-2024-001"
    investigator = "Detective Smith"
    
    processor = DeathSceneProcessor(case_number, investigator)
    
    print(f"Case Number: {case_number}")
    print(f"Investigator: {investigator}")
    
    # Demo 1: Scene Security and Documentation
    print("\n1. Scene Security and Documentation")
    
    scene_location = DeathSceneLocation(
        address="123 Main Street, Apartment 2B",
        coordinates=(40.7128, -74.0060),
        location_type="residential_apartment",
        scene_security="secure",
        environmental_conditions={
            'temperature': 22.0,
            'humidity': 65,
            'weather': 'clear',
            'lighting': 'artificial'
        },
        first_responder_actions=['checked_for_signs_of_life', 'secured_scene', 'called_investigators']
    )
    
    success = processor.secure_scene(scene_location)
    print(f"✓ Scene secured: {success}")
    
    photography_notes = ["overall_scene", "body_position", "evidence_markers", "close_up_injuries"]
    doc_success = processor.document_scene(photography_notes)
    print(f"✓ Scene documented: {doc_success} ({len(photography_notes)} photos)")
    
    # Demo 2: Body Examination
    print("\n2. Body Examination")
    
    body_exam = BodyExamination(
        examination_datetime=datetime.now(),
        examiner="Dr. Johnson",
        body_position=BodyPosition.SUPINE,
        clothing_description=["blue_jeans", "white_t_shirt", "sneakers"],
        jewelry_description=["wedding_ring", "watch"],
        visible_injuries=[
            {'location': 'head', 'type': 'blunt_force', 'description': 'contusion_left_temple'},
            {'location': 'hands', 'type': 'defensive', 'description': 'abrasions_knuckles'}
        ],
        postmortem_changes={'rigor': 'partial', 'livor': 'posterior'},
        temperature_readings=[
            {'time': datetime.now(), 'temperature': 32.1, 'location': 'rectal'}
        ],
        environmental_temperature=22.0,
        body_location_details="Found in living room, 2 meters from front door",
        photography_completed=True,
        measurements_taken=True,
        preliminary_findings="Adult male, apparent blunt force trauma"
    )
    
    exam_success = processor.examine_body(body_exam)
    print(f"✓ Body examination completed: {exam_success}")
    print(f"  Position: {body_exam.body_position.value}")
    print(f"  Visible injuries: {len(body_exam.visible_injuries)}")
    print(f"  Body temperature: {body_exam.temperature_readings[0]['temperature']}°C")
    
    # Demo 3: Postmortem Changes Analysis
    print("\n3. Postmortem Changes Analysis")
    
    postmortem_changes = PostmortemChanges(
        rigor_mortis={
            'jaw': 'present',
            'neck': 'present', 
            'upper_extremities': 'partial',
            'lower_extremities': 'absent',
            'overall_status': 'developing'
        },
        livor_mortis={
            'distribution': 'posterior',
            'intensity': 'well_developed',
            'fixation_test': 'not_fixed',
            'pattern': 'consistent_with_position'
        },
        algor_mortis={
            'initial_temperature': 32.1,
            'ambient_temperature': 22.0,
            'measurement_time': datetime.now()
        },
        decomposition={
            'stage': 'fresh',
            'color_changes': ['pale'],
            'bloating': 'none',
            'skin_slippage': False
        },
        insect_activity=[],
        scavenging_evidence=[],
        stage=PostmortemStage.FRESH,
        estimated_pmi_range=(6.0, 12.0)
    )
    
    changes_success = processor.assess_postmortem_changes(postmortem_changes)
    print(f"✓ Postmortem changes assessed: {changes_success}")
    print(f"  Rigor mortis: {postmortem_changes.rigor_mortis['overall_status']}")
    print(f"  Livor mortis: {postmortem_changes.livor_mortis['distribution']}")
    print(f"  Estimated PMI: {postmortem_changes.estimated_pmi_range[0]}-{postmortem_changes.estimated_pmi_range[1]} hours")
    
    # Demo 4: Advanced Postmortem Analysis
    print("\n4. Advanced Postmortem Analysis")
    
    analyzer = PostmortemAnalyzer()
    
    # Analyze rigor mortis
    rigor_analysis = analyzer.analyze_rigor_mortis(postmortem_changes.rigor_mortis)
    print(f"✓ Rigor analysis: {rigor_analysis['overall_assessment']}")
    if rigor_analysis['estimated_pmi_range']:
        print(f"  PMI estimate: {rigor_analysis['estimated_pmi_range'][0]:.1f}-{rigor_analysis['estimated_pmi_range'][1]:.1f} hours")
    
    # Analyze livor mortis
    livor_data = {**postmortem_changes.livor_mortis, 'body_position': 'supine'}
    livor_analysis = analyzer.analyze_livor_mortis(livor_data)
    print(f"✓ Livor analysis: {livor_analysis['distribution_pattern']}")
    print(f"  Position consistency: {livor_analysis['body_position_consistency']}")
    
    # Analyze body temperature
    algor_data = {
        'body_temperature': 32.1,
        'ambient_temperature': 22.0,
        'body_weight': 75,
        'clothing_factor': 1.0
    }
    algor_analysis = analyzer.analyze_algor_mortis(algor_data)
    print(f"✓ Temperature analysis completed")
    if algor_analysis['estimated_pmi_range']:
        print(f"  PMI estimate: {algor_analysis['estimated_pmi_range'][0]:.1f}-{algor_analysis['estimated_pmi_range'][1]:.1f} hours")
    
    # Combined PMI estimate
    combined_pmi = analyzer.estimate_combined_pmi(rigor_analysis, livor_analysis, algor_analysis)
    print(f"✓ Combined PMI analysis:")
    if combined_pmi['final_pmi_range']:
        print(f"  Final estimate: {combined_pmi['final_pmi_range'][0]:.1f}-{combined_pmi['final_pmi_range'][1]:.1f} hours")
        print(f"  Confidence: {combined_pmi['confidence_level']}")
        print(f"  Methods used: {', '.join(combined_pmi['methods_used'])}")
    
    # Demo 5: Evidence Collection
    print("\n5. Evidence Collection")
    
    evidence1 = EvidenceFromRemains(
        evidence_id="DSI-001-FIBER-001",
        evidence_type="fiber_evidence",
        collection_method="tweezers",
        collection_datetime=datetime.now(),
        collector="CSI Tech Williams",
        location_on_body="left_hand_fingernails",
        description="Dark blue cotton fibers",
        chain_of_custody=[],
        analysis_requested=["fiber_comparison", "DNA_analysis"],
        storage_requirements="room_temperature_dry"
    )
    
    evidence_success = processor.collect_evidence(evidence1)
    print(f"✓ Evidence collected: {evidence_success}")
    print(f"  Evidence ID: {evidence1.evidence_id}")
    print(f"  Type: {evidence1.evidence_type}")
    print(f"  Location: {evidence1.location_on_body}")
    
    # Demo 6: Time of Death Estimation
    print("\n6. Time of Death Estimation")
    
    tod_estimate = TimeOfDeathEstimate(
        estimate_datetime=datetime.now(),
        estimator="Dr. Johnson",
        method_used=["rigor_mortis", "livor_mortis", "algor_mortis"],
        confidence_level="medium",
        minimum_time=datetime.now() - timedelta(hours=8),
        maximum_time=datetime.now() - timedelta(hours=6),
        factors_considered=["body_temperature", "rigor_development", "livor_pattern"],
        limitations=["ambient_temperature_fluctuation", "limited_scene_history"],
        supporting_evidence=["witness_last_seen_alive", "postmortem_changes"]
    )
    
    tod_success = processor.estimate_time_of_death(tod_estimate)
    print(f"✓ Time of death estimated: {tod_success}")
    print(f"  Range: {tod_estimate.minimum_time} to {tod_estimate.maximum_time}")
    print(f"  Confidence: {tod_estimate.confidence_level}")
    print(f"  Methods: {', '.join(tod_estimate.method_used)}")
    
    # Demo 7: Case Summary and Report
    print("\n7. Case Summary and Report")
    
    completion_percentage = processor._calculate_completion_percentage()
    print(f"✓ Investigation completion: {completion_percentage:.1f}%")
    
    case_summary = processor.get_case_summary()
    print(f"✓ Case summary generated")
    print(f"  Timeline entries: {len(case_summary['investigation_timeline'])}")
    print(f"  Evidence items: {len(case_summary['evidence_collected'])}")
    
    # Generate preliminary report
    report = processor.generate_preliminary_report()
    print(f"✓ Preliminary report generated ({len(report)} characters)")
    
    print("\n✓ Death scene investigation framework demo completed successfully")
    print("\nFramework provides comprehensive capabilities for:")
    print("  • Systematic death scene processing")
    print("  • Body examination and documentation")
    print("  • Postmortem changes analysis")
    print("  • Scientific time of death estimation")
    print("  • Evidence collection and chain of custody")
    print("  • Integrated case management and reporting")


if __name__ == "__main__":
    demo_death_scene_investigation()