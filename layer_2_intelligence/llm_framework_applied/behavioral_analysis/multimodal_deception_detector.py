"""
Multimodal Deception Detector
==============================

Integrates body language, micro-expressions, voice stress, and statement analysis
for comprehensive deception detection across suspects, politicians, witnesses, etc.

Uses ensemble approach: video + audio + text for maximum accuracy.

Author: Veritaxis Framework
Date: November 4, 2025
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any, Tuple
import numpy as np
from uuid import uuid4

from .body_language_analyzer import BodyLanguageAnalyzer, BodyLanguageCue, EmotionalState
from .micro_expression_detector import MicroExpressionDetector, MicroExpression, FacialExpression
from .voice_stress_analyzer import VoiceStressAnalyzer, VoiceMetrics, DeceptionVoiceMarkers
from .baseline_profiler import BaselineProfile


class DeceptionConfidence(Enum):
    """Confidence levels in deception detection"""
    VERY_LOW = "very_low"  # <30% confidence
    LOW = "low"  # 30-50%
    MODERATE = "moderate"  # 50-70%
    HIGH = "high"  # 70-90%
    VERY_HIGH = "very_high"  # >90%


class SubjectType(Enum):
    """Type of subject being analyzed"""
    SUSPECT = "suspect"  # Criminal suspect
    WITNESS = "witness"  # Crime witness
    POLITICIAN = "politician"  # Public figure
    EXECUTIVE = "executive"  # Business leader
    INFORMANT = "informant"  # Intelligence source
    DEFENDANT = "defendant"  # Court defendant
    EMPLOYEE = "employee"  # Internal investigation
    SUBJECT_OF_INTEREST = "subject_of_interest"  # General person of interest


@dataclass
class DeceptionEvidence:
    """Evidence of potential deception"""
    evidence_id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = field(default_factory=datetime.now)
    
    # Source modality
    modality: str = ""  # body_language, voice, facial, verbal
    
    # Evidence details
    indicator_type: str = ""
    description: str = ""
    confidence: float = 0.5
    
    # Context
    during_question: str = ""
    during_topic: str = ""
    statement_text: str = ""
    
    # Supporting data
    body_language_cues: List[BodyLanguageCue] = field(default_factory=list)
    micro_expressions: List[MicroExpression] = field(default_factory=list)
    voice_metrics: Optional[VoiceMetrics] = None
    
    # Baseline deviation
    baseline_deviation_magnitude: float = 0.0
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DeceptionScore:
    """Overall deception assessment"""
    subject_id: str = ""
    analysis_id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = field(default_factory=datetime.now)
    
    # Overall scores (0-1)
    overall_deception_probability: float = 0.0
    confidence_level: DeceptionConfidence = DeceptionConfidence.MODERATE
    
    # Modality-specific scores
    body_language_score: float = 0.0
    facial_expression_score: float = 0.0
    voice_stress_score: float = 0.0
    verbal_analysis_score: float = 0.0
    
    # Modality agreement
    cross_modal_agreement: float = 0.0  # How well modalities agree
    conflicting_signals: List[str] = field(default_factory=list)
    
    # Evidence
    total_deception_markers: int = 0
    high_confidence_markers: int = 0
    evidence_items: List[DeceptionEvidence] = field(default_factory=list)
    
    # Context
    interview_duration: float = 0.0
    questions_analyzed: int = 0
    high_risk_responses: List[str] = field(default_factory=list)
    
    # Recommendations
    follow_up_questions: List[str] = field(default_factory=list)
    areas_to_probe: List[str] = field(default_factory=list)
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class InterviewAnalysis:
    """Complete interview analysis"""
    interview_id: str = field(default_factory=lambda: str(uuid4()))
    subject_id: str = ""
    subject_type: SubjectType = SubjectType.SUSPECT
    
    # Timing
    start_time: datetime = field(default_factory=datetime.now)
    end_time: Optional[datetime] = None
    duration_minutes: float = 0.0
    
    # Overall assessment
    deception_score: Optional[DeceptionScore] = None
    truthfulness_probability: float = 0.5  # 1 - deception_probability
    
    # Segment analyses (by question/topic)
    segments: List[DeceptionScore] = field(default_factory=list)
    
    # Timeline of markers
    deception_timeline: List[Tuple[float, str, float]] = field(default_factory=list)  # (time, marker, confidence)
    
    # Key moments
    highest_stress_moments: List[Dict] = field(default_factory=list)
    most_deceptive_responses: List[Dict] = field(default_factory=list)
    truthful_baseline_moments: List[Dict] = field(default_factory=list)
    
    # Behavioral patterns
    consistent_behaviors: List[str] = field(default_factory=list)
    changing_behaviors: List[str] = field(default_factory=list)
    
    # Summary report
    executive_summary: str = ""
    detailed_findings: str = ""
    recommendations: str = ""
    
    metadata: Dict[str, Any] = field(default_factory=dict)


class MultimodalDeceptionDetector:
    """
    Comprehensive deception detection system integrating:
    - Body language analysis
    - Micro-expression detection
    - Voice stress analysis
    - Statement/verbal analysis
    
    Designed for suspects, politicians, witnesses, and diverse populations.
    """
    
    def __init__(
        self,
        rag_retriever=None,
        cultural_context="western",
        sensitivity: float = 0.7
    ):
        """
        Args:
            rag_retriever: RAG system with body language dictionary
            cultural_context: Cultural context for interpretation
            sensitivity: Detection sensitivity (0-1)
        """
        # Initialize component analyzers
        self.body_analyzer = BodyLanguageAnalyzer(rag_retriever, cultural_context)
        self.micro_expression_detector = MicroExpressionDetector(sensitivity=sensitivity)
        self.voice_analyzer = VoiceStressAnalyzer()
        
        self.sensitivity = sensitivity
        
        # Modality weights for ensemble
        self.modality_weights = {
            'body_language': 0.25,
            'micro_expressions': 0.30,  # Most reliable
            'voice_stress': 0.25,
            'verbal_analysis': 0.20
        }
    
    def analyze_interview_segment(
        self,
        video_frames: List[Dict],
        audio_data: np.ndarray,
        transcript: str,
        question: str,
        baseline: Optional[BaselineProfile] = None,
        subject_type: SubjectType = SubjectType.SUSPECT
    ) -> DeceptionScore:
        """
        Analyze single interview segment (question-answer pair)
        
        Args:
            video_frames: Video frames with pose/face landmarks
            audio_data: Audio waveform
            transcript: Text of subject's response
            question: Question that was asked
            baseline: Subject's baseline behavior
            subject_type: Type of subject being analyzed
            
        Returns:
            Deception score for this segment
        """
        evidence_items = []
        
        # 1. Body Language Analysis
        body_cues = []
        for frame in video_frames:
            cues = self.body_analyzer.analyze_frame(
                frame,
                baseline_profile=baseline.body_baseline if baseline else None,
                context={'question': question, 'statement': transcript}
            )
            body_cues.extend(cues)
        
        # Calculate body language deception score
        body_deception_cues = [c for c in body_cues if c.deception_indicators]
        body_score = min(1.0, len(body_deception_cues) / 10.0) if body_cues else 0.0
        
        # Add body language evidence
        for cue in body_deception_cues:
            evidence_items.append(DeceptionEvidence(
                modality="body_language",
                indicator_type=cue.category.value,
                description=cue.description,
                confidence=cue.confidence_score,
                during_question=question,
                statement_text=transcript,
                body_language_cues=[cue],
                baseline_deviation_magnitude=cue.deviation_magnitude
            ))
        
        # 2. Micro-Expression Analysis
        micro_expressions = self.micro_expression_detector.detect_micro_expressions(
            video_frames,
            context={'statement': transcript, 'question': question}
        )
        
        # Calculate facial expression deception score
        deceptive_micro = [m for m in micro_expressions if m.deception_indicator]
        facial_score = min(1.0, len(deceptive_micro) / 5.0) if micro_expressions else 0.0
        
        # Add micro-expression evidence
        for micro_exp in deceptive_micro:
            evidence_items.append(DeceptionEvidence(
                modality="facial",
                indicator_type=micro_exp.expression_type.value,
                description=f"Micro-expression: {micro_exp.expression_type.value}" + 
                           (f" (masked: {micro_exp.masked_emotion.value})" if micro_exp.masked_emotion else ""),
                confidence=micro_exp.confidence,
                during_question=question,
                statement_text=transcript,
                micro_expressions=[micro_exp]
            ))
        
        # 3. Voice Stress Analysis
        voice_metrics = self.voice_analyzer.analyze_audio_segment(
            audio_data,
            transcript=transcript,
            question=question,
            baseline=baseline.voice_baseline if baseline else None
        )
        
        voice_score = voice_metrics.deception_score if hasattr(voice_metrics, 'deception_score') else voice_metrics.voice_stress_score
        
        # Add voice evidence
        for marker in voice_metrics.deception_markers:
            evidence_items.append(DeceptionEvidence(
                modality="voice",
                indicator_type=marker.value,
                description=f"Voice marker: {marker.value}",
                confidence=0.7,
                during_question=question,
                statement_text=transcript,
                voice_metrics=voice_metrics
            ))
        
        # 4. Verbal/Statement Analysis
        verbal_score = self._analyze_statement(transcript, question)
        
        # 5. Calculate ensemble deception score
        overall_score = (
            body_score * self.modality_weights['body_language'] +
            facial_score * self.modality_weights['micro_expressions'] +
            voice_score * self.modality_weights['voice_stress'] +
            verbal_score * self.modality_weights['verbal_analysis']
        )
        
        # 6. Calculate cross-modal agreement
        scores = [body_score, facial_score, voice_score, verbal_score]
        agreement = 1.0 - (np.std(scores) / (np.mean(scores) + 0.1))
        
        # 7. Find conflicting signals
        conflicts = self._detect_conflicts(
            body_cues, micro_expressions, voice_metrics, transcript
        )
        
        # 8. Determine confidence level
        confidence = self._calculate_confidence(
            overall_score, agreement, len(evidence_items), baseline is not None
        )
        
        # 9. Generate follow-up questions
        follow_ups = self._generate_follow_up_questions(
            evidence_items, question, transcript, subject_type
        )
        
        # Create deception score
        score = DeceptionScore(
            overall_deception_probability=overall_score,
            confidence_level=confidence,
            body_language_score=body_score,
            facial_expression_score=facial_score,
            voice_stress_score=voice_score,
            verbal_analysis_score=verbal_score,
            cross_modal_agreement=agreement,
            conflicting_signals=conflicts,
            total_deception_markers=len(evidence_items),
            high_confidence_markers=len([e for e in evidence_items if e.confidence > 0.7]),
            evidence_items=evidence_items,
            questions_analyzed=1,
            high_risk_responses=[transcript] if overall_score > 0.6 else [],
            follow_up_questions=follow_ups
        )
        
        return score
    
    def analyze_full_interview(
        self,
        interview_data: Dict[str, Any],
        subject_id: str,
        subject_type: SubjectType = SubjectType.SUSPECT,
        baseline: Optional[BaselineProfile] = None
    ) -> InterviewAnalysis:
        """
        Analyze complete interview with multiple question-answer pairs
        
        Args:
            interview_data: Dict with segments, each containing video/audio/transcript
            subject_id: Subject identifier
            subject_type: Type of subject
            baseline: Baseline behavior profile
            
        Returns:
            Complete interview analysis
        """
        analysis = InterviewAnalysis(
            subject_id=subject_id,
            subject_type=subject_type,
            start_time=datetime.now()
        )
        
        segments = interview_data.get('segments', [])
        
        # Analyze each segment
        for i, segment in enumerate(segments):
            segment_score = self.analyze_interview_segment(
                video_frames=segment['video_frames'],
                audio_data=segment['audio'],
                transcript=segment['transcript'],
                question=segment['question'],
                baseline=baseline,
                subject_type=subject_type
            )
            
            analysis.segments.append(segment_score)
            
            # Add to timeline
            timestamp = segment.get('timestamp', i * 60)  # Assume 1 min per segment
            if segment_score.overall_deception_probability > 0.5:
                analysis.deception_timeline.append((
                    timestamp,
                    f"High deception: {segment['question'][:50]}...",
                    segment_score.overall_deception_probability
                ))
        
        # Calculate overall scores
        if analysis.segments:
            overall_deception = np.mean([s.overall_deception_probability for s in analysis.segments])
            analysis.deception_score = DeceptionScore(
                subject_id=subject_id,
                overall_deception_probability=overall_deception,
                confidence_level=self._determine_overall_confidence(analysis.segments),
                total_deception_markers=sum(s.total_deception_markers for s in analysis.segments),
                high_confidence_markers=sum(s.high_confidence_markers for s in analysis.segments),
                questions_analyzed=len(segments)
            )
            analysis.truthfulness_probability = 1.0 - overall_deception
        
        # Identify key moments
        analysis.highest_stress_moments = sorted(
            [{'segment': i, 'score': s.voice_stress_score, 'question': segments[i]['question']}
             for i, s in enumerate(analysis.segments)],
            key=lambda x: x['score'],
            reverse=True
        )[:5]
        
        analysis.most_deceptive_responses = sorted(
            [{'segment': i, 'score': s.overall_deception_probability, 
              'question': segments[i]['question'], 'answer': segments[i]['transcript']}
             for i, s in enumerate(analysis.segments)],
            key=lambda x: x['score'],
            reverse=True
        )[:5]
        
        # Generate reports
        analysis.executive_summary = self._generate_executive_summary(analysis)
        analysis.detailed_findings = self._generate_detailed_findings(analysis)
        analysis.recommendations = self._generate_recommendations(analysis, subject_type)
        
        analysis.end_time = datetime.now()
        analysis.duration_minutes = (analysis.end_time - analysis.start_time).total_seconds() / 60
        
        return analysis
    
    def _analyze_statement(self, transcript: str, question: str) -> float:
        """
        Analyze verbal content for deception markers
        
        Verbal deception indicators:
        - Lack of detail
        - Distancing language (they, them vs I, me)
        - Denial qualifiers (honestly, to tell the truth)
        - Time gaps
        - Passive voice
        - Missing pronouns
        """
        score = 0.0
        
        transcript_lower = transcript.lower()
        
        # Denial qualifiers
        qualifiers = ['honestly', 'to tell the truth', 'to be honest', 'frankly', 
                     'truthfully', 'believe me', 'trust me']
        qualifier_count = sum(transcript_lower.count(q) for q in qualifiers)
        score += min(0.3, qualifier_count * 0.1)
        
        # Distancing language
        first_person = transcript_lower.count(' i ') + transcript_lower.count(' me ') + transcript_lower.count(' my ')
        third_person = transcript_lower.count(' they ') + transcript_lower.count(' them ') + transcript_lower.count(' their ')
        if first_person > 0:
            distancing_ratio = third_person / first_person
            score += min(0.2, distancing_ratio * 0.1)
        
        # Vagueness (few specific details)
        word_count = len(transcript.split())
        if word_count < 20:  # Very brief response
            score += 0.15
        
        # Hedging language
        hedges = ['maybe', 'possibly', 'might', 'could', 'perhaps', 'sort of', 'kind of']
        hedge_count = sum(transcript_lower.count(h) for h in hedges)
        score += min(0.2, hedge_count * 0.1)
        
        # Repetition of question (stalling)
        if any(word in transcript_lower for word in question.lower().split() if len(word) > 4):
            score += 0.1
        
        return min(1.0, score)
    
    def _detect_conflicts(
        self,
        body_cues: List[BodyLanguageCue],
        micro_expressions: List[MicroExpression],
        voice_metrics: VoiceMetrics,
        transcript: str
    ) -> List[str]:
        """Detect conflicts between modalities"""
        conflicts = []
        
        # Check for verbal-facial conflicts
        for micro_exp in micro_expressions:
            if micro_exp.conflicts_with_statement:
                conflicts.append(
                    f"Facial expression ({micro_exp.expression_type.value}) conflicts with verbal statement"
                )
        
        # Check for body-voice conflicts
        body_stress = len([c for c in body_cues if EmotionalState.ANXIOUS in c.emotional_state])
        if body_stress > 3 and voice_metrics.stress_level.value in ['very_low', 'low']:
            conflicts.append("High body language stress but low voice stress")
        
        return conflicts
    
    def _calculate_confidence(
        self,
        deception_score: float,
        agreement: float,
        evidence_count: int,
        has_baseline: bool
    ) -> DeceptionConfidence:
        """Calculate confidence in deception detection"""
        confidence_score = 0.0
        
        # Strong deception signal increases confidence
        if deception_score > 0.7:
            confidence_score += 0.3
        
        # High cross-modal agreement increases confidence
        confidence_score += agreement * 0.3
        
        # More evidence increases confidence
        confidence_score += min(0.25, evidence_count / 20)
        
        # Baseline comparison increases confidence
        if has_baseline:
            confidence_score += 0.15
        
        if confidence_score < 0.3:
            return DeceptionConfidence.VERY_LOW
        elif confidence_score < 0.5:
            return DeceptionConfidence.LOW
        elif confidence_score < 0.7:
            return DeceptionConfidence.MODERATE
        elif confidence_score < 0.9:
            return DeceptionConfidence.HIGH
        else:
            return DeceptionConfidence.VERY_HIGH
    
    def _generate_follow_up_questions(
        self,
        evidence: List[DeceptionEvidence],
        question: str,
        transcript: str,
        subject_type: SubjectType
    ) -> List[str]:
        """Generate strategic follow-up questions based on deception indicators"""
        follow_ups = []
        
        if len(evidence) > 3:  # Multiple deception markers
            follow_ups.append(f"Can you elaborate on your answer about {question.split()[-3:]}?")
            follow_ups.append("Walk me through that again in more detail.")
            follow_ups.append("What were you doing immediately before that?")
        
        # Check for vagueness
        if len(transcript.split()) < 30:
            follow_ups.append("Can you provide more specific details?")
        
        # Check for time gaps
        if 'then' in transcript or 'later' in transcript:
            follow_ups.append("What happened in between? Can you fill in the timeline?")
        
        return follow_ups[:5]  # Max 5 follow-ups
    
    def _determine_overall_confidence(self, segments: List[DeceptionScore]) -> DeceptionConfidence:
        """Determine overall confidence from segment confidences"""
        confidence_values = {
            DeceptionConfidence.VERY_LOW: 0.2,
            DeceptionConfidence.LOW: 0.4,
            DeceptionConfidence.MODERATE: 0.6,
            DeceptionConfidence.HIGH: 0.8,
            DeceptionConfidence.VERY_HIGH: 0.95
        }
        
        avg_confidence = np.mean([confidence_values[s.confidence_level] for s in segments])
        
        for level, threshold in sorted(confidence_values.items(), key=lambda x: x[1]):
            if avg_confidence <= threshold:
                return level
        
        return DeceptionConfidence.VERY_HIGH
    
    def _generate_executive_summary(self, analysis: InterviewAnalysis) -> str:
        """Generate executive summary report"""
        summary = f"DECEPTION ANALYSIS SUMMARY - {analysis.subject_type.value.upper()}\n"
        summary += "=" * 60 + "\n\n"
        
        if analysis.deception_score:
            deception_pct = analysis.deception_score.overall_deception_probability * 100
            truthful_pct = analysis.truthfulness_probability * 100
            
            summary += f"Overall Deception Probability: {deception_pct:.1f}%\n"
            summary += f"Truthfulness Probability: {truthful_pct:.1f}%\n"
            summary += f"Confidence Level: {analysis.deception_score.confidence_level.value.upper()}\n\n"
            
            summary += f"Total Deception Markers: {analysis.deception_score.total_deception_markers}\n"
            summary += f"High-Confidence Markers: {analysis.deception_score.high_confidence_markers}\n\n"
        
        summary += "HIGHEST RISK RESPONSES:\n"
        for i, response in enumerate(analysis.most_deceptive_responses[:3], 1):
            summary += f"{i}. {response['question']}\n"
            summary += f"   Deception score: {response['score']*100:.1f}%\n\n"
        
        return summary
    
    def _generate_detailed_findings(self, analysis: InterviewAnalysis) -> str:
        """Generate detailed findings report"""
        findings = "DETAILED BEHAVIORAL ANALYSIS\n"
        findings += "=" * 60 + "\n\n"
        
        for i, segment in enumerate(analysis.segments, 1):
            findings += f"Segment {i}: Deception {segment.overall_deception_probability*100:.1f}%\n"
            findings += f"  Body Language: {segment.body_language_score*100:.1f}%\n"
            findings += f"  Facial: {segment.facial_expression_score*100:.1f}%\n"
            findings += f"  Voice: {segment.voice_stress_score*100:.1f}%\n"
            findings += f"  Verbal: {segment.verbal_analysis_score*100:.1f}%\n"
            findings += f"  Agreement: {segment.cross_modal_agreement*100:.1f}%\n\n"
        
        return findings
    
    def _generate_recommendations(self, analysis: InterviewAnalysis, subject_type: SubjectType) -> str:
        """Generate investigation recommendations"""
        recs = "RECOMMENDATIONS\n"
        recs += "=" * 60 + "\n\n"
        
        if analysis.deception_score and analysis.deception_score.overall_deception_probability > 0.7:
            recs += "⚠️ HIGH DECEPTION DETECTED\n\n"
            recs += "Recommended Actions:\n"
            recs += "1. Re-interview with focus on high-risk responses\n"
            recs += "2. Gather corroborating evidence\n"
            recs += "3. Consider polygraph examination\n"
            recs += "4. Verify alibi and timeline\n\n"
        
        return recs
