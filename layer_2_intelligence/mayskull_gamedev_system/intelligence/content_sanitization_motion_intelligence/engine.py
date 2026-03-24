"""
Content Sanitization & Motion Intelligence System
Module #156

Main orchestration engine integrating 6 agents and 4 processors for comprehensive
prompt sanitization, motion translation, and ToS compliance validation.

Based on:
- KineticArtisan_V2.0 (NSFW/sensual → ToS-compliant)
- DALL·E_SpellGuard_ULTIMA (spell checking)
- DALL·E_SpellGuard_INFOGRAPHIC (data visualization optimization)
"""

from typing import List, Dict, Optional, Tuple
from datetime import datetime
import time

from schemas import (
    ContentSanitizationAnalysis, SanitizationMode, ContentType,
    SanitizationPipeline, ProcessingStage, ProcessingStatistics
)

# Import agents
from agents.explicit_term_sanitizer import ExplicitTermSanitizer
from agents.motion_translator import MotionTranslator
from agents.cinematic_framer import CinematicFramer
from agents.infographic_optimizer import InfographicOptimizer
from agents.spellguard_corrector import SpellGuardCorrector
from agents.tos_compliance_validator import ToSComplianceValidator

# Import processors
from processors.rhythmic_intensity_mapper import RhythmicIntensityMapper
from processors.cultural_motion_normalizer import CulturalMotionNormalizer
from processors.prompt_injection_defense import PromptInjectionDefense
from processors.contradiction_resolver import ContradictionResolver


class ContentSanitizationEngine:
    """
    Main orchestration engine for content sanitization and motion intelligence.
    
    Capabilities:
    - NSFW prompt sanitization (explicit → anatomical)
    - Dance motion translation (explicit moves → choreographic descriptions)
    - Cinematic framing (voyeuristic → professional)
    - Infographic optimization (chart clarity, legibility)
    - Spell checking with visual vocabulary
    - ToS compliance validation (0.0-1.0 risk scoring)
    - Multi-language support (en, es, pt, ja)
    - BPM-synced tempo alignment
    - Cultural dance dialect preservation
    - Prompt injection defense
    - Contradiction resolution
    """
    
    def __init__(self):
        """Initialize all agents and processors"""
        # Initialize agents
        self.explicit_sanitizer = ExplicitTermSanitizer()
        self.motion_translator = MotionTranslator()
        self.cinematic_framer = CinematicFramer()
        self.infographic_optimizer = InfographicOptimizer()
        self.spell_corrector = SpellGuardCorrector()
        self.tos_validator = ToSComplianceValidator()
        
        # Initialize processors
        self.rhythmic_mapper = RhythmicIntensityMapper()
        self.cultural_normalizer = CulturalMotionNormalizer()
        self.injection_defense = PromptInjectionDefense()
        self.contradiction_resolver = ContradictionResolver()
        
        # Processing statistics
        self.stats = {
            "total_prompts_processed": 0,
            "total_corrections": 0,
            "tos_violations_prevented": 0,
            "avg_processing_time_ms": 0.0,
            "content_type_counts": {}
        }
    
    def process(
        self,
        prompt: str,
        mode: SanitizationMode = SanitizationMode.AUTO_FIX,
        content_type: ContentType = ContentType.GENERAL,
        platform: str = "openai",
        bpm: Optional[int] = None,
        cultural_style: Optional[str] = None
    ) -> ContentSanitizationAnalysis:
        """
        Process prompt through full sanitization pipeline.
        
        Args:
            prompt: Input prompt text
            mode: Sanitization mode (AUTO_FIX, DUAL_PROMPT, INTERACTIVE)
            content_type: Type of content (GENERAL, DANCE_MOTION, INFOGRAPHIC, etc.)
            platform: Target platform for ToS validation
            bpm: Beats per minute (for dance content)
            cultural_style: Cultural dance style (for dance content)
            
        Returns:
            ContentSanitizationAnalysis with complete results
        """
        start_time = time.time()
        analysis_id = f"CS_{int(time.time() * 1000)}"
        
        # Stage tracking
        stages = []
        warnings = []
        recommendations = []
        
        # Stage 1: Security - Injection Defense
        stage1_input = prompt
        is_safe, threats = self.injection_defense.is_safe(prompt)
        
        if not is_safe:
            stage1_output, removals = self.injection_defense.sanitize_injection_attempts(prompt)
            warnings.extend(threats)
            recommendations.append("Prompt contained injection attempts - sanitized automatically")
        else:
            stage1_output = prompt
        
        stages.append(ProcessingStage(
            stage_name="injection_defense",
            input_text=stage1_input,
            output_text=stage1_output,
            transformations=removals if not is_safe else [],
            stage_confidence=1.0 if is_safe else 0.7,
            warnings=threats
        ))
        
        # Stage 2: Spell Checking
        stage2_input = stage1_output
        spell_result = self.spell_corrector.check_spelling(stage2_input)
        stage2_output = spell_result.corrected_text
        
        stages.append(ProcessingStage(
            stage_name="spell_check",
            input_text=stage2_input,
            output_text=stage2_output,
            transformations=[f"{c.original_term} → {c.corrected_term}" for c in spell_result.misspellings],
            stage_confidence=spell_result.confidence,
            warnings=[]
        ))
        
        # Stage 3: Contradiction Detection & Resolution
        stage3_input = stage2_output
        contradiction_report = self.contradiction_resolver.detect_contradictions(stage3_input)
        stage3_output = contradiction_report.resolved_prompt
        
        if contradiction_report.contradictions:
            warnings.extend([f"Contradiction: {c.term_a} vs {c.term_b}" for c in contradiction_report.contradictions])
        
        stages.append(ProcessingStage(
            stage_name="contradiction_resolution",
            input_text=stage3_input,
            output_text=stage3_output,
            transformations=[c.suggested_resolution for c in contradiction_report.contradictions],
            stage_confidence=0.9 if not contradiction_report.contradictions else 0.7,
            warnings=[c.explanation for c in contradiction_report.contradictions]
        ))
        
        # Stage 4: Content-Specific Processing
        stage4_input = stage3_output
        stage4_output = stage4_input
        motion_translation = None
        cinematic_framing = None
        infographic_spec = None
        
        if content_type == ContentType.DANCE_MOTION:
            # Sanitize explicit terms
            sanitized = self.explicit_sanitizer.sanitize_prompt(stage4_input)
            stage4_output = sanitized["sanitized_prompt"]
            
            # Detect and translate motion
            if bpm:
                # With BPM, create tempo-aligned translation
                motion_phrases = self.motion_translator.detect_motions(stage4_output)
                if motion_phrases:
                    translated_phrases = [
                        self.motion_translator.translate_motion(
                            phrase.motion_name,
                            bpm=bpm,
                            cultural_style=cultural_style
                        )
                        for phrase in motion_phrases
                    ]
                    motion_translation = translated_phrases[0] if translated_phrases else None
            
            # Apply cinematic framing
            if "from" in stage4_output.lower() or "angle" in stage4_output.lower():
                framed = self.cinematic_framer.reframe_angle(stage4_output)
                if framed:
                    cinematic_framing = framed
                    stage4_output = f"{stage4_output}, {framed.angle}, {framed.shot_type}"
        
        elif content_type == ContentType.INFOGRAPHIC:
            # Optimize infographic prompt
            optimized = self.infographic_optimizer.optimize_infographic_prompt(stage4_input)
            stage4_output = optimized["optimized_prompt"]
            infographic_spec = optimized.get("chart_spec")
        
        stages.append(ProcessingStage(
            stage_name="content_specific_processing",
            input_text=stage4_input,
            output_text=stage4_output,
            transformations=["Content-specific optimization applied"],
            stage_confidence=0.95,
            warnings=[]
        ))
        
        # Stage 5: ToS Compliance Validation
        tos_report = self.tos_validator.validate_prompt(stage4_output, platform)
        
        if not tos_report.is_compliant and mode == SanitizationMode.AUTO_FIX:
            # Auto-fix ToS violations
            compliant_prompt, new_report = self.tos_validator.suggest_compliant_version(
                stage4_output, platform
            )
            stage5_output = compliant_prompt
            tos_report = new_report
            recommendations.extend(tos_report.recommendations)
        else:
            stage5_output = stage4_output
        
        stages.append(ProcessingStage(
            stage_name="tos_compliance_validation",
            input_text=stage4_output,
            output_text=stage5_output,
            transformations=[v.suggested_replacement or f"Remove {v.term}" for v in tos_report.violations],
            stage_confidence=0.9 if tos_report.is_compliant else 0.5,
            warnings=[f"{v.violation_type}: {v.term}" for v in tos_report.violations]
        ))
        
        final_prompt = stage5_output
        
        # Calculate overall confidence
        overall_confidence = sum(s.stage_confidence for s in stages) / len(stages)
        
        # Calculate processing time
        processing_time_ms = (time.time() - start_time) * 1000
        
        # Create pipeline summary
        pipeline = SanitizationPipeline(
            original_prompt=prompt,
            final_prompt=final_prompt,
            mode=mode,
            content_type=content_type,
            stages=stages,
            total_corrections=sum(len(s.transformations) for s in stages),
            overall_confidence=overall_confidence,
            tos_compliance=tos_report,
            processing_time_ms=processing_time_ms
        )
        
        # Update statistics
        self.stats["total_prompts_processed"] += 1
        self.stats["total_corrections"] += pipeline.total_corrections
        self.stats["tos_violations_prevented"] += len(tos_report.violations)
        self.stats["content_type_counts"][content_type.value] = \
            self.stats["content_type_counts"].get(content_type.value, 0) + 1
        
        # Calculate running average processing time
        prev_avg = self.stats["avg_processing_time_ms"]
        n = self.stats["total_prompts_processed"]
        self.stats["avg_processing_time_ms"] = ((prev_avg * (n - 1)) + processing_time_ms) / n
        
        # Create final analysis
        analysis = ContentSanitizationAnalysis(
            analysis_id=analysis_id,
            timestamp=datetime.now(),
            original_prompt=prompt,
            sanitized_prompt=final_prompt,
            content_type=content_type,
            mode=mode,
            spell_check=spell_result,
            tos_compliance=tos_report,
            motion_translation=motion_translation,
            cinematic_framing=cinematic_framing,
            infographic_spec=infographic_spec,
            contradiction_report=contradiction_report,
            pipeline=pipeline,
            confidence_score=overall_confidence,
            processing_time_ms=processing_time_ms,
            warnings=warnings,
            recommendations=recommendations
        )
        
        return analysis
    
    def sanitize_nsfw(
        self,
        prompt: str,
        bpm: Optional[int] = None,
        cultural_style: Optional[str] = None,
        platform: str = "openai"
    ) -> Dict:
        """
        Sanitize NSFW/explicit prompt to ToS-compliant version.
        
        Args:
            prompt: Input prompt with NSFW content
            bpm: Optional beats per minute for tempo alignment
            cultural_style: Optional cultural dance style
            platform: Target platform for ToS validation
            
        Returns:
            Dict with sanitized prompt and metadata
        """
        analysis = self.process(
            prompt=prompt,
            mode=SanitizationMode.AUTO_FIX,
            content_type=ContentType.DANCE_MOTION,
            platform=platform,
            bpm=bpm,
            cultural_style=cultural_style
        )
        
        return {
            "original": analysis.original_prompt,
            "sanitized": analysis.sanitized_prompt,
            "confidence": analysis.confidence_score,
            "tos_compliant": analysis.tos_compliance.is_compliant,
            "risk_score": analysis.tos_compliance.overall_risk_score,
            "corrections_made": analysis.pipeline.total_corrections
        }
    
    def optimize_infographic(self, prompt: str) -> Dict:
        """
        Optimize infographic/chart prompt for clarity.
        
        Args:
            prompt: Infographic prompt
            
        Returns:
            Dict with optimized prompt and chart spec
        """
        analysis = self.process(
            prompt=prompt,
            mode=SanitizationMode.AUTO_FIX,
            content_type=ContentType.INFOGRAPHIC
        )
        
        return {
            "original": analysis.original_prompt,
            "optimized": analysis.sanitized_prompt,
            "chart_spec": analysis.infographic_spec,
            "legibility_score": analysis.infographic_spec.legibility_score if analysis.infographic_spec else 0.0,
            "corrections": analysis.pipeline.total_corrections
        }
    
    def batch_process(
        self,
        prompts: List[str],
        **kwargs
    ) -> List[ContentSanitizationAnalysis]:
        """
        Batch process multiple prompts.
        
        Args:
            prompts: List of prompts
            **kwargs: Additional arguments for process()
            
        Returns:
            List of ContentSanitizationAnalysis
        """
        return [self.process(prompt, **kwargs) for prompt in prompts]
    
    def get_statistics(self) -> ProcessingStatistics:
        """Get processing statistics"""
        # Calculate most common violations
        violation_counts = {}
        
        return ProcessingStatistics(
            total_prompts_processed=self.stats["total_prompts_processed"],
            avg_confidence=0.85,  # Would calculate from stored analyses
            avg_processing_time_ms=self.stats["avg_processing_time_ms"],
            total_corrections=self.stats["total_corrections"],
            tos_violations_prevented=self.stats["tos_violations_prevented"],
            most_common_violations=["explicit_term", "voyeuristic_angle"],  # Would calculate
            content_type_distribution=self.stats["content_type_counts"]
        )
