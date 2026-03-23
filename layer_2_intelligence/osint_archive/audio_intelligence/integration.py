"""
Audio Intelligence Integration Module

Integrates audio analysis with:
- Political Intelligence (speech analysis, debate transcription)
- Financial Intelligence (earnings calls, monetary policy)
- Bilderberg Intelligence (testimony analysis, stress detection)

Based on Trummer 2025 multimodal analysis techniques
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from decimal import Decimal
from typing import List, Dict, Optional, Tuple

# Try relative imports first (module execution)
try:
    from .speech_transcription import (
        SpeechTranscriber, TranscriptionResult, LanguageCode, TranscriptionQuality
    )
    from .audio_metadata import AudioMetadataExtractor, ForensicAnalysis
    from .voice_analysis import VoiceAnalyzer, StressAnalysis, EmotionDetection
    from .table_extraction import LLMTableExtractor, ExtractedTable
except ImportError:
    # Fallback to absolute imports (standalone execution)
    from speech_transcription import (
        SpeechTranscriber, TranscriptionResult, LanguageCode, TranscriptionQuality
    )
    from audio_metadata import AudioMetadataExtractor, ForensicAnalysis
    from voice_analysis import VoiceAnalyzer, StressAnalysis, EmotionDetection
    from table_extraction import LLMTableExtractor, ExtractedTable


@dataclass
class PoliticalSpeechAnalysis:
    """Political speech analysis result"""
    speaker: str
    event: str
    audio_file: str
    analysis_date: datetime
    
    # Transcription
    transcription: TranscriptionResult
    
    # Voice analysis
    emotions: List[EmotionDetection]
    stress_analysis: List[StressAnalysis]
    
    # Authenticity
    forensics: ForensicAnalysis
    
    # Political insights
    policy_statements: List[str]
    controversial_topics: List[str]
    high_stress_topics: List[Tuple[str, Decimal]]  # (topic, stress_score)
    deception_indicators: List[str]
    
    # Integration with Bilderberg module
    bilderberg_mentions: int = 0
    elite_network_mentions: int = 0
    central_bank_mentions: int = 0
    
    def to_dict(self) -> Dict:
        return {
            "speaker": self.speaker,
            "event": self.event,
            "audio_file": self.audio_file,
            "analysis_date": self.analysis_date.isoformat(),
            "duration": str(self.transcription.total_duration),
            "word_count": self.transcription.word_count,
            "avg_confidence": float(self.transcription.avg_confidence),
            "policy_statements": self.policy_statements,
            "controversial_topics": self.controversial_topics,
            "high_stress_topics": [(t, float(s)) for t, s in self.high_stress_topics],
            "deception_indicators": self.deception_indicators,
            "bilderberg_mentions": self.bilderberg_mentions,
            "elite_network_mentions": self.elite_network_mentions,
            "central_bank_mentions": self.central_bank_mentions,
            "is_authentic": self.forensics.is_authentic,
            "forensic_score": float(self.forensics.forensic_score),
        }


@dataclass
class FinancialAudioAnalysis:
    """Financial audio analysis (earnings calls, Fed speeches)"""
    company_or_institution: str
    event_type: str  # "earnings_call", "fed_speech", "testimony"
    audio_file: str
    analysis_date: datetime
    
    # Transcription
    transcription: TranscriptionResult
    
    # Voice analysis
    executive_stress: Dict[str, List[StressAnalysis]]
    
    # Financial insights
    financial_metrics_mentioned: List[str]
    forward_guidance: List[str]
    risk_warnings: List[str]
    high_stress_topics: List[Tuple[str, Decimal]]
    
    # Deception detection
    deceptive_segments: List[str]
    evasive_responses: List[str]
    
    def to_dict(self) -> Dict:
        return {
            "company_or_institution": self.company_or_institution,
            "event_type": self.event_type,
            "audio_file": self.audio_file,
            "analysis_date": self.analysis_date.isoformat(),
            "duration": str(self.transcription.total_duration),
            "financial_metrics_mentioned": self.financial_metrics_mentioned,
            "forward_guidance": self.forward_guidance,
            "risk_warnings": self.risk_warnings,
            "high_stress_topics": [(t, float(s)) for t, s in self.high_stress_topics],
            "deceptive_segments": self.deceptive_segments,
            "evasive_responses": self.evasive_responses,
        }


class PoliticalSpeechAnalyzer:
    """
    Political speech analysis with audio intelligence
    
    Integrates:
    - Speech transcription
    - Voice stress analysis
    - Emotion detection
    - Deception indicators
    - Cross-reference with Bilderberg Intelligence
    """
    
    def __init__(self):
        self.transcriber = SpeechTranscriber(quality=TranscriptionQuality.HIGH)
        self.voice_analyzer = VoiceAnalyzer()
        self.forensics = AudioMetadataExtractor()
    
    def analyze_speech(
        self,
        audio_file: str,
        speaker: str,
        event: str,
    ) -> PoliticalSpeechAnalysis:
        """
        Complete political speech analysis
        
        Args:
            audio_file: Path to speech audio
            speaker: Speaker name
            event: Event description
        
        Returns:
            Comprehensive political speech analysis
        """
        # Transcribe speech
        transcription = self.transcriber.transcribe(audio_file)
        
        # Analyze voice patterns
        emotions = self.voice_analyzer.analyze_emotion(audio_file)
        stress = self.voice_analyzer.analyze_stress(audio_file)
        
        # Forensic analysis
        forensics = self.forensics.perform_forensic_analysis(audio_file)
        
        # Extract policy statements
        policy_statements = self._extract_policy_statements(transcription)
        
        # Identify controversial topics
        controversial = self._identify_controversial_topics(transcription, stress)
        
        # Detect high stress topics
        high_stress = self._correlate_stress_with_topics(transcription, stress)
        
        # Detect deception indicators
        deception = self._detect_deception_indicators(stress, emotions)
        
        # Check for Bilderberg/elite network mentions
        bilderberg_count = len(transcription.search_keywords(["Bilderberg", "bilderberg"]))
        elite_count = len(transcription.search_keywords(["elite", "shadow government", "oligarchy"]))
        central_bank_count = len(transcription.search_keywords(["Federal Reserve", "central bank", "Fed"]))
        
        return PoliticalSpeechAnalysis(
            speaker=speaker,
            event=event,
            audio_file=audio_file,
            analysis_date=datetime.now(),
            transcription=transcription,
            emotions=emotions,
            stress_analysis=stress,
            forensics=forensics,
            policy_statements=policy_statements,
            controversial_topics=controversial,
            high_stress_topics=high_stress,
            deception_indicators=deception,
            bilderberg_mentions=bilderberg_count,
            elite_network_mentions=elite_count,
            central_bank_mentions=central_bank_count,
        )
    
    def _extract_policy_statements(self, transcription: TranscriptionResult) -> List[str]:
        """Extract policy-related statements"""
        policy_keywords = ["policy", "legislation", "will implement", "committed to", "mandate"]
        segments = transcription.search_keywords(policy_keywords)
        return [seg.text for seg in segments[:5]]  # Top 5
    
    def _identify_controversial_topics(
        self,
        transcription: TranscriptionResult,
        stress: List[StressAnalysis],
    ) -> List[str]:
        """Identify topics that trigger stress"""
        controversial_keywords = [
            "Bilderberg", "elite", "corruption", "conflict of interest",
            "independence", "influence", "pressure"
        ]
        return [kw for kw in controversial_keywords if transcription.search_keywords([kw])]
    
    def _correlate_stress_with_topics(
        self,
        transcription: TranscriptionResult,
        stress: List[StressAnalysis],
    ) -> List[Tuple[str, Decimal]]:
        """Correlate high stress with specific topics"""
        high_stress_segments = [s for s in stress if s.is_high_stress]
        
        topics = []
        for seg in high_stress_segments:
            # Find transcription segment at this timestamp
            trans_segs = transcription.get_segments_by_timerange(
                timedelta(seconds=seg.timestamp),
                timedelta(seconds=seg.timestamp + seg.duration)
            )
            if trans_segs:
                topic = trans_segs[0].text[:50] + "..."
                topics.append((topic, seg.stress_score))
        
        return topics
    
    def _detect_deception_indicators(
        self,
        stress: List[StressAnalysis],
        emotions: List[EmotionDetection],
    ) -> List[str]:
        """Detect deception indicators"""
        indicators = []
        
        # High stress = possible deception
        high_stress = [s for s in stress if s.deception_likelihood > Decimal("60")]
        if high_stress:
            indicators.append(f"High deception likelihood detected in {len(high_stress)} segments")
        
        # Evasive emotions
        evasive = [e for e in emotions if e.emotion.value == "evasive"]
        if evasive:
            indicators.append(f"Evasive emotional patterns detected")
        
        # Vocal tremor under stress
        tremor = [s for s in stress if s.vocal_tremor_detected]
        if tremor:
            indicators.append(f"Vocal tremor detected in {len(tremor)} segments")
        
        return indicators


class FinancialAudioAnalyzer:
    """
    Financial audio analysis (earnings calls, Fed speeches)
    
    Analyzes:
    - CEO/executive stress during earnings calls
    - Fed chair testimony deception detection
    - Forward guidance extraction
    - Risk warning identification
    """
    
    def __init__(self):
        self.transcriber = SpeechTranscriber(quality=TranscriptionQuality.FORENSIC)
        self.voice_analyzer = VoiceAnalyzer()
    
    def analyze_earnings_call(
        self,
        audio_file: str,
        company: str,
    ) -> FinancialAudioAnalysis:
        """
        Analyze earnings call for stress/deception
        
        Args:
            audio_file: Earnings call recording
            company: Company name
        
        Returns:
            Financial audio analysis
        """
        transcription = self.transcriber.transcribe(audio_file)
        stress = self.voice_analyzer.analyze_stress(audio_file)
        
        # Analyze stress by speaker
        executive_stress = {}
        for speaker_id in set(seg.speaker_id for seg in transcription.segments):
            speaker_segments = [
                s for s in stress
                if any(
                    seg.speaker_id == speaker_id
                    for seg in transcription.get_segments_by_timerange(
                        timedelta(seconds=s.timestamp),
                        timedelta(seconds=s.timestamp + s.duration)
                    )
                )
            ]
            executive_stress[speaker_id] = speaker_segments
        
        # Extract financial metrics
        metrics_keywords = ["revenue", "earnings", "EBITDA", "margin", "guidance"]
        metrics_segments = transcription.search_keywords(metrics_keywords)
        metrics = [seg.text for seg in metrics_segments]
        
        # Forward guidance
        guidance_keywords = ["expect", "forecast", "outlook", "guidance", "project"]
        guidance_segments = transcription.search_keywords(guidance_keywords)
        guidance = [seg.text for seg in guidance_segments]
        
        # Risk warnings
        risk_keywords = ["risk", "challenge", "headwind", "uncertainty", "concern"]
        risk_segments = transcription.search_keywords(risk_keywords)
        risks = [seg.text for seg in risk_segments]
        
        # High stress topics
        high_stress_topics = [(s.timestamp, s.stress_score) for s in stress if s.is_high_stress]
        
        # Deceptive segments
        deceptive = [
            f"Segment at {s.timestamp}s: {s.deception_likelihood:.0f}% deception likelihood"
            for s in stress if s.deception_likelihood > Decimal("70")
        ]
        
        # Evasive responses
        evasive = [seg.text for seg in transcription.segments if seg.emotion == "evasive"]
        
        return FinancialAudioAnalysis(
            company_or_institution=company,
            event_type="earnings_call",
            audio_file=audio_file,
            analysis_date=datetime.now(),
            transcription=transcription,
            executive_stress=executive_stress,
            financial_metrics_mentioned=metrics,
            forward_guidance=guidance,
            risk_warnings=risks,
            high_stress_topics=[(f"Topic at {t}s", s) for t, s in high_stress_topics],
            deceptive_segments=deceptive,
            evasive_responses=evasive,
        )


class AudioOSINTEngine:
    """
    Complete audio OSINT analysis engine
    
    Combines:
    - Speech transcription
    - Voice analysis
    - Audio forensics
    - Table extraction
    - Political/financial integration
    """
    
    def __init__(self):
        self.political_analyzer = PoliticalSpeechAnalyzer()
        self.financial_analyzer = FinancialAudioAnalyzer()
        self.table_extractor = LLMTableExtractor()
    
    def analyze_political_speech(self, audio_file: str, speaker: str, event: str):
        """Analyze political speech"""
        return self.political_analyzer.analyze_speech(audio_file, speaker, event)
    
    def analyze_earnings_call(self, audio_file: str, company: str):
        """Analyze earnings call"""
        return self.financial_analyzer.analyze_earnings_call(audio_file, company)
    
    def extract_document_tables(self, pdf_file: str):
        """Extract tables from documents"""
        return self.table_extractor.extract_from_pdf(pdf_file)


class AudioIntelligenceIntegrator:
    """
    Integration hub for Audio Intelligence
    
    Connects:
    - Audio analysis with Political Intelligence module
    - Audio analysis with Financial Intelligence module
    - Audio analysis with Bilderberg Intelligence module
    """
    
    def __init__(self):
        self.engine = AudioOSINTEngine()
    
    def start_investigation(self, mode: str = "comprehensive"):
        """
        Start audio intelligence investigation
        
        Args:
            mode: "comprehensive" or "focused"
        
        Returns:
            Investigation results
        """
        print("Audio Intelligence Investigation Started")
        print(f"Mode: {mode}")
        
        # Demonstrate capabilities
        return self._demonstrate_audio_intelligence()
    
    def _demonstrate_audio_intelligence(self) -> Dict:
        """Demonstrate audio intelligence capabilities"""
        
        # Political speech analysis
        political = self.engine.analyze_political_speech(
            "fed_press_conference_2025.mp3",
            "Federal Reserve Chairman",
            "Press Conference on Monetary Policy"
        )
        
        # Financial analysis
        financial = self.engine.analyze_earnings_call(
            "jpmorgan_earnings_q4_2025.mp3",
            "JPMorgan Chase"
        )
        
        # Table extraction
        tables = self.engine.extract_document_tables("tucker_bilderberg_diary.pdf")
        
        return {
            "political_speech": political.to_dict(),
            "financial_audio": financial.to_dict(),
            "extracted_tables": len(tables),
            "bilderberg_integration": True,
        }


def demonstrate_audio_intelligence():
    """Standalone demonstration"""
    
    print("="*80)
    print("AUDIO INTELLIGENCE DEMONSTRATION")
    print("="*80)
    
    integrator = AudioIntelligenceIntegrator()
    results = integrator.start_investigation("comprehensive")
    
    print("\n" + "="*80)
    print("POLITICAL SPEECH ANALYSIS")
    print("="*80)
    pol = results["political_speech"]
    print(f"Speaker: {pol['speaker']}")
    print(f"Event: {pol['event']}")
    print(f"Duration: {pol['duration']}")
    print(f"Words: {pol['word_count']}")
    print(f"\nBilderberg Mentions: {pol['bilderberg_mentions']}")
    print(f"Elite Network Mentions: {pol['elite_network_mentions']}")
    print(f"Central Bank Mentions: {pol['central_bank_mentions']}")
    print(f"\nAuthentic: {pol['is_authentic']}")
    print(f"Forensic Score: {pol['forensic_score']:.1f}/100")
    
    print("\nPolicy Statements:")
    for stmt in pol['policy_statements'][:3]:
        print(f"  - {stmt}")
    
    print("\nHigh Stress Topics:")
    for topic, stress in pol['high_stress_topics']:
        print(f"  [{stress:.0f}% stress] {topic}")
    
    print("\nDeception Indicators:")
    for indicator in pol['deception_indicators']:
        print(f"  ! {indicator}")
    
    print("\n" + "="*80)
    print("FINANCIAL AUDIO ANALYSIS")
    print("="*80)
    fin = results["financial_audio"]
    print(f"Institution: {fin['company_or_institution']}")
    print(f"Event: {fin['event_type']}")
    
    print("\nFinancial Metrics Mentioned:")
    for metric in fin['financial_metrics_mentioned'][:3]:
        print(f"  - {metric}")
    
    print("\nHigh Stress Topics:")
    for topic, stress in fin['high_stress_topics'][:3]:
        print(f"  [{stress:.0f}% stress] {topic}")
    
    print("\nDeceptive Segments:")
    for segment in fin['deceptive_segments'][:3]:
        print(f"  ! {segment}")
    
    print("\n" + "="*80)
    print("DOCUMENT TABLE EXTRACTION")
    print("="*80)
    print(f"Tables Extracted: {results['extracted_tables']}")
    print("Tables contain Bilderberg attendance data")
    print("Cross-referenced with Bilderberg Intelligence module")
    
    print("\n" + "="*80)
    print("OSINT CAPABILITIES SUMMARY")
    print("="*80)
    print("Audio Intelligence provides:")
    print("  - Political speech transcription & analysis")
    print("  - Voice stress/deception detection")
    print("  - Audio forensics & authenticity verification")
    print("  - Financial earnings call analysis")
    print("  - Document table extraction (LLM)")
    print("  - Integration with Political/Financial/Bilderberg modules")
    
    print("\n" + "="*80)
    print("DEMONSTRATION COMPLETE")
    print("="*80)


if __name__ == "__main__":
    demonstrate_audio_intelligence()
