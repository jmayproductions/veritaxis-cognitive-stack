"""
Veritaxis Unified Master Orchestrator

Coordinates all analysis modules into comprehensive multi-spectrum evaluation:
- ESA (Ethical Spectrum Analysis)
- Politigon (Political Positioning)
- NPRS-NLP (Narrative Processing)
- Narrative Systems (Overton Drift, Power Friction)
- Corruption (7-Index Fusion)
- Religious Ethics
- Psychological Behavior
- Gaslighting Detection
- Reasoning (ARC)
- Politigon Fingerprint
- Social Feed Scanner

Provides single endpoint for full-spectrum political analysis.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
import logging
import json

logger = logging.getLogger(__name__)


@dataclass
class UnifiedAnalysisRequest:
    """Unified analysis request structure"""
    target_type: str  # person, claim, movement, organization
    entity_name: str
    text: Optional[str] = None
    context: Optional[Dict[str, Any]] = None
    modules: Optional[List[str]] = None  # Specific modules to run (None = all)
    threshold: float = 0.6


@dataclass
class UnifiedAnalysisResult:
    """Complete unified analysis result"""
    entity_name: str
    target_type: str
    timestamp: str
    
    # Core analyses
    esa_analysis: Optional[Dict[str, Any]] = None
    politigon_analysis: Optional[Dict[str, Any]] = None
    nprs_analysis: Optional[Dict[str, Any]] = None
    
    # Narrative systems
    narrative_analysis: Optional[Dict[str, Any]] = None
    
    # Specialized analyses
    corruption_analysis: Optional[Dict[str, Any]] = None
    religious_analysis: Optional[Dict[str, Any]] = None
    psychological_analysis: Optional[Dict[str, Any]] = None
    gaslighting_analysis: Optional[Dict[str, Any]] = None
    
    # Advanced systems
    reasoning_analysis: Optional[Dict[str, Any]] = None
    fingerprint_analysis: Optional[Dict[str, Any]] = None
    feed_analysis: Optional[Dict[str, Any]] = None
    
    # Synthesis
    overall_score: float = 0.0
    risk_level: str = "unknown"
    flags: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    
    # Metadata
    modules_executed: List[str] = field(default_factory=list)
    execution_time_ms: float = 0.0
    warnings: List[str] = field(default_factory=list)


class UnifiedOrchestrator:
    """
    Master orchestrator coordinating all Veritaxis analysis modules
    """
    
    def __init__(self):
        """Initialize orchestrator with all available modules"""
        self.available_modules = {}
        self.module_instances = {}
        logger.info("🎯 Initializing Unified Master Orchestrator...")
        
        # Try to import and initialize each module
        self._initialize_modules()
        
        logger.info(f"✅ Unified Orchestrator initialized with {len(self.available_modules)} modules")
    
    def _initialize_modules(self):
        """Initialize all available analysis modules"""
        
        # ESA Orchestrator
        try:
            from logic.esa_orchestrator import ESAOrchestrator
            self.module_instances['esa'] = ESAOrchestrator()
            self.available_modules['esa'] = True
            logger.info("  ✅ ESA loaded")
        except Exception as e:
            self.available_modules['esa'] = False
            logger.warning(f"  ⚠️ ESA unavailable: {e}")
        
        # Politigon Orchestrator
        try:
            from logic.politigon_orchestrator import PolitigonOrchestrator
            self.module_instances['politigon'] = PolitigonOrchestrator()
            self.available_modules['politigon'] = True
            logger.info("  ✅ Politigon loaded")
        except Exception as e:
            self.available_modules['politigon'] = False
            logger.warning(f"  ⚠️ Politigon unavailable: {e}")
        
        # NPRS-NLP
        try:
            from logic.nprs_nlp_integration import get_nprs_nlp_integrator
            self.module_instances['nprs'] = get_nprs_nlp_integrator()
            self.available_modules['nprs'] = True
            logger.info("  ✅ NPRS-NLP loaded")
        except Exception as e:
            self.available_modules['nprs'] = False
            logger.warning(f"  ⚠️ NPRS-NLP unavailable: {e}")
        
        # Narrative Systems
        try:
            from narrative.overton_drift_engine import OvertonDriftEngine
            from narrative.power_friction_map import PowerFrictionEngine
            self.module_instances['narrative'] = {
                'overton': OvertonDriftEngine(),
                'power': PowerFrictionEngine()
            }
            self.available_modules['narrative'] = True
            logger.info("  ✅ Narrative Systems loaded")
        except Exception as e:
            self.available_modules['narrative'] = False
            logger.warning(f"  ⚠️ Narrative Systems unavailable: {e}")
        
        # Corruption Fusion Engine
        try:
            from corruption.fusion_corruption_engine import CorruptionFusionEngine
            self.module_instances['corruption'] = CorruptionFusionEngine()
            self.available_modules['corruption'] = True
            logger.info("  ✅ Corruption Engine loaded")
        except Exception as e:
            self.available_modules['corruption'] = False
            logger.warning(f"  ⚠️ Corruption Engine unavailable: {e}")
        
        # Religious Ethics
        try:
            from religion_logic import ReligiousEthicsEngine
            self.module_instances['religion'] = ReligiousEthicsEngine()
            self.available_modules['religion'] = True
            logger.info("  ✅ Religious Ethics loaded")
        except Exception as e:
            self.available_modules['religion'] = False
            logger.warning(f"  ⚠️ Religious Ethics unavailable: {e}")
        
        # Psychological Behavior
        try:
            from psych_logic import PsychologicalBehaviorEngine
            self.module_instances['psychology'] = PsychologicalBehaviorEngine()
            self.available_modules['psychology'] = True
            logger.info("  ✅ Psychology loaded")
        except Exception as e:
            self.available_modules['psychology'] = False
            logger.warning(f"  ⚠️ Psychology unavailable: {e}")
        
        # Gaslighting Detection
        try:
            from veritaxis_gaslight import GaslightFusion
            self.module_instances['gaslighting'] = GaslightFusion()
            self.available_modules['gaslighting'] = True
            logger.info("  ✅ Gaslighting Detection loaded")
        except Exception as e:
            self.available_modules['gaslighting'] = False
            logger.warning(f"  ⚠️ Gaslighting Detection unavailable: {e}")
        
        # ARC Reasoning
        try:
            from reasoning import ARCOrchestrator
            self.module_instances['reasoning'] = ARCOrchestrator()
            self.available_modules['reasoning'] = True
            logger.info("  ✅ ARC Reasoning loaded")
        except Exception as e:
            self.available_modules['reasoning'] = False
            logger.warning(f"  ⚠️ ARC Reasoning unavailable: {e}")
        
        # Politigon Fingerprint
        try:
            import sys
            sys.path.insert(0, 'S:/dev/Veritaxis/copilot/veritaxis_integration/logic')
            from politigon_fingerprint_service import get_fingerprint_service
            self.module_instances['fingerprint'] = get_fingerprint_service()
            self.available_modules['fingerprint'] = True
            logger.info("  ✅ Politigon Fingerprint loaded")
        except Exception as e:
            self.available_modules['fingerprint'] = False
            logger.warning(f"  ⚠️ Politigon Fingerprint unavailable: {e}")
        
        # Social Feed Scanner
        try:
            from social_feed_scanner import get_feed_scanner
            self.module_instances['feed'] = get_feed_scanner()
            self.available_modules['feed'] = True
            logger.info("  ✅ Feed Scanner loaded")
        except Exception as e:
            self.available_modules['feed'] = False
            logger.warning(f"  ⚠️ Feed Scanner unavailable: {e}")
    
    def analyze(self, request: UnifiedAnalysisRequest) -> UnifiedAnalysisResult:
        """
        Execute comprehensive unified analysis
        
        Args:
            request: UnifiedAnalysisRequest with target details
            
        Returns:
            UnifiedAnalysisResult with all module outputs
        """
        start_time = datetime.now()
        result = UnifiedAnalysisResult(
            entity_name=request.entity_name,
            target_type=request.target_type,
            timestamp=start_time.isoformat()
        )
        
        # Determine which modules to run
        modules_to_run = request.modules if request.modules else list(self.available_modules.keys())
        
        logger.info(f"🎯 Starting unified analysis for: {request.entity_name}")
        logger.info(f"   Modules to execute: {', '.join(modules_to_run)}")
        
        # Execute each module
        for module_name in modules_to_run:
            if not self.available_modules.get(module_name, False):
                result.warnings.append(f"Module '{module_name}' not available")
                continue
            
            try:
                self._execute_module(module_name, request, result)
                result.modules_executed.append(module_name)
            except Exception as e:
                logger.error(f"Module '{module_name}' failed: {e}")
                result.warnings.append(f"Module '{module_name}' failed: {str(e)}")
        
        # Synthesize results
        self._synthesize_results(result)
        
        # Calculate execution time
        end_time = datetime.now()
        result.execution_time_ms = (end_time - start_time).total_seconds() * 1000
        
        logger.info(f"✅ Unified analysis complete ({result.execution_time_ms:.0f}ms)")
        logger.info(f"   Modules executed: {len(result.modules_executed)}/{len(modules_to_run)}")
        
        return result
    
    def _execute_module(self, module_name: str, request: UnifiedAnalysisRequest, 
                       result: UnifiedAnalysisResult):
        """Execute a specific analysis module"""
        
        if module_name == 'esa' and request.text:
            esa = self.module_instances['esa']
            # ESA uses analyze_complete() method with ESADataPackage
            from logic.esa_orchestrator import ESADataPackage
            data_package = ESADataPackage(
                text=request.text,
                entity_id=request.entity_name,
                context=request.context or {}
            )
            esa_result = esa.analyze_complete(data_package)
            result.esa_analysis = esa_result if isinstance(esa_result, dict) else esa_result.__dict__
        
        elif module_name == 'politigon' and request.text:
            politigon = self.module_instances['politigon']
            # Politigon uses analyze() with PolitigonDataPackage
            from logic.politigon_orchestrator import PolitigonDataPackage
            data_package = PolitigonDataPackage(
                text=request.text,
                entity_id=request.entity_name,
                context=request.context or {}
            )
            pol_result = politigon.analyze(data_package)
            result.politigon_analysis = pol_result if isinstance(pol_result, dict) else pol_result.__dict__
        
        elif module_name == 'nprs' and request.text:
            nprs = self.module_instances['nprs']
            # NPRS integrator has integrated_analysis() method
            nprs_result = nprs.integrated_analysis(request.text, entity_id=request.entity_name)
            result.nprs_analysis = nprs_result if isinstance(nprs_result, dict) else nprs_result.__dict__
        
        elif module_name == 'narrative' and request.text:
            narrative = self.module_instances['narrative']
            # Overton uses track_statement, Power uses map_entity
            from narrative.overton_drift_engine import Statement
            statement = Statement(
                speaker=request.entity_name,
                content=request.text,
                timestamp=datetime.now(),
                context=request.context or {}
            )
            overton_result = narrative['overton'].track_statement(statement)
            power_result = {'entity': request.entity_name, 'tracked': True}  # Simplified
            result.narrative_analysis = {
                'overton_drift': overton_result if isinstance(overton_result, dict) else overton_result.__dict__,
                'power_friction': power_result
            }
        
        elif module_name == 'corruption':
            corruption = self.module_instances['corruption']
            # Corruption has analyze_entity() method - this one was correct!
            corr_result = corruption.analyze_entity(
                entity_name=request.entity_name,
                statements=[request.text] if request.text else [],
                context=request.context
            )
            result.corruption_analysis = corr_result if isinstance(corr_result, dict) else corr_result.__dict__
        
        elif module_name == 'religion' and request.text:
            religion = self.module_instances['religion']
            # Religion uses evaluate_theology() method
            rel_result = religion.evaluate_theology(request.text, entity_name=request.entity_name)
            result.religious_analysis = rel_result if isinstance(rel_result, dict) else rel_result.__dict__
        
        elif module_name == 'psychology' and request.text:
            psychology = self.module_instances['psychology']
            # Psychology uses analyze_behavior() method
            psych_result = psychology.analyze_behavior(request.text, entity_name=request.entity_name)
            result.psychological_analysis = psych_result if isinstance(psych_result, dict) else psych_result.__dict__
        
        elif module_name == 'gaslighting' and request.text:
            gaslighting = self.module_instances['gaslighting']
            # Build features from available analyses
            features = self._build_gaslighting_features(result, request)
            gaslight_result = gaslighting.evaluate({
                'text_id': f"{request.entity_name}_{datetime.now().timestamp()}",
                'features': features,
                'metadata': {'entity': request.entity_name, 'context': request.context}
            })
            result.gaslighting_analysis = gaslight_result if isinstance(gaslight_result, dict) else gaslight_result.__dict__
        
        elif module_name == 'reasoning' and request.text:
            # Reasoning uses evaluate_claim() method with evidence
            reasoning = self.module_instances['reasoning']
            reasoning_result = reasoning.evaluate_claim(
                claim=request.text,
                evidence=[],  # Empty evidence in unified mode
                entity_id=request.entity_name
            )
            result.reasoning_analysis = reasoning_result if isinstance(reasoning_result, dict) else reasoning_result.__dict__
        
        elif module_name == 'fingerprint':
            # Fingerprint uses get_fingerprint() method with params
            fingerprint = self.module_instances['fingerprint']
            # Build minimal params
            from politigon_fingerprint_service import FingerprintRequest
            fp_request = FingerprintRequest(
                entity_name=request.entity_name,
                role=request.context.get('role', 'citizen') if request.context else 'citizen',
                lifecycle_phase=request.context.get('lifecycle_phase', 'active') if request.context else 'active',
                axes={'x': 0.0, 'y': 0.0, 'z': 0.0}  # Default coordinates
            )
            fp_result = fingerprint.get_fingerprint(fp_request)
            result.fingerprint_analysis = fp_result if isinstance(fp_result, dict) else fp_result.__dict__
        
        elif module_name == 'feed':
            # Feed scanner uses get_claim_history() method
            feed = self.module_instances['feed']
            # Store current claim if text provided
            if request.text:
                from social_feed_scanner import SocialPost, Platform
                post = SocialPost(
                    platform=Platform.GENERIC,
                    author=request.entity_name,  # Fixed: use 'author' not 'username'
                    content=request.text,
                    timestamp=datetime.now(),
                    post_id=f"unified_{datetime.now().timestamp()}"
                )
                feed.scan_posts([post])
            # Get history
            history = feed.get_claim_history(request.entity_name)
            result.feed_analysis = {
                'total_claims': len(history),
                'claims': [{'content': c.content, 'timestamp': c.timestamp.isoformat()} for c in history[:5]]  # Latest 5
            }
    
    def _build_gaslighting_features(self, result: UnifiedAnalysisResult, 
                                   request: UnifiedAnalysisRequest) -> Dict[str, Any]:
        """Build gaslighting features from other module results"""
        features = {}
        
        # Helper to safely extract from dict or object
        def safe_get(obj, key, default=0.0):
            if isinstance(obj, dict):
                return obj.get(key, default)
            return getattr(obj, key, default)
        
        # Extract from ESA if available
        if result.esa_analysis:
            features['factuality_score'] = safe_get(result.esa_analysis, 'factuality_score', 0.5)
        
        # Extract from Politigon if available
        if result.politigon_analysis:
            features['propaganda_score'] = safe_get(result.politigon_analysis, 'propaganda_score', 0.0)
        
        # Extract from NPRS if available
        if result.nprs_analysis:
            # NPRS returns IntegratedNPRSAnalysis object
            if hasattr(result.nprs_analysis, 'claims'):
                features['contradiction_score'] = len(getattr(result.nprs_analysis, 'contradictions', [])) * 0.2
            else:
                features['contradiction_score'] = safe_get(result.nprs_analysis, 'contradiction_score', 0.0)
        
        # Extract from Psychology if available
        if result.psychological_analysis:
            features['emotional_similarity'] = safe_get(result.psychological_analysis, 'manipulation_score', 0.0)
        
        # Defaults for missing features
        features.setdefault('factuality_score', 0.5)
        features.setdefault('contradiction_score', 0.0)
        features.setdefault('propaganda_score', 0.0)
        features.setdefault('emotional_similarity', 0.0)
        features.setdefault('deflection_score', 0.0)
        features.setdefault('fallacy_count', 0)
        features.setdefault('ad_hominem_detected', False)
        features.setdefault('whataboutism_detected', False)
        
        return features
    
    def _synthesize_results(self, result: UnifiedAnalysisResult):
        """Synthesize overall scores and recommendations from all modules"""
        
        # Helper to safely extract from dict or object
        def safe_get(obj, key, default=0.0):
            if isinstance(obj, dict):
                return obj.get(key, default)
            return getattr(obj, key, default)
        
        scores = []
        flags = []
        recommendations = []
        
        # ESA synthesis
        if result.esa_analysis:
            esa_score = safe_get(result.esa_analysis, 'overall_score', 0.5)
            scores.append(esa_score)
            if esa_score < 0.3:
                flags.append("Low ESA score - ethical concerns")
                recommendations.append("Review ethical stance and policy consistency")
        
        # Politigon synthesis
        if result.politigon_analysis:
            pol_consistency = safe_get(result.politigon_analysis, 'consistency_score', 0.5)
            scores.append(pol_consistency)
            if pol_consistency < 0.4:
                flags.append("Low political consistency")
        
        # Corruption synthesis
        if result.corruption_analysis:
            corruption_score = safe_get(result.corruption_analysis, 'cei_score', 0.0)
            if corruption_score > 2.5:
                flags.append("High corruption indicators")
                recommendations.append("Investigate campaign finance and lobbying connections")
        
        # Gaslighting synthesis
        if result.gaslighting_analysis:
            gaslight_index = safe_get(result.gaslighting_analysis, 'gaslighting_index', 0.0)
            if gaslight_index > 0.6:
                flags.append("Gaslighting patterns detected")
                recommendations.append("Cross-reference historical statements for contradictions")
        
        # Religious synthesis
        if result.religious_analysis:
            faith_exploitation = safe_get(result.religious_analysis, 'exploitation_score', 0.0)
            if faith_exploitation > 0.7:
                flags.append("Faith exploitation detected")
        
        # Calculate overall score (average of available scores, inverted for corruption)
        if scores:
            result.overall_score = sum(scores) / len(scores)
        
        # Classify risk level
        if result.overall_score < 0.3 or len(flags) >= 3:
            result.risk_level = "high"
        elif result.overall_score < 0.5 or len(flags) >= 2:
            result.risk_level = "moderate"
        elif result.overall_score < 0.7 or len(flags) >= 1:
            result.risk_level = "low"
        else:
            result.risk_level = "minimal"
        
        result.flags = flags
        result.recommendations = recommendations if recommendations else ["No major issues detected"]
    
    def get_available_modules(self) -> Dict[str, bool]:
        """Get status of all modules"""
        return self.available_modules.copy()
    
    def get_module_stats(self) -> Dict[str, Any]:
        """Get orchestrator statistics"""
        return {
            "total_modules": len(self.available_modules),
            "available_modules": sum(self.available_modules.values()),
            "unavailable_modules": len(self.available_modules) - sum(self.available_modules.values()),
            "modules": self.available_modules,
            "status": "operational" if sum(self.available_modules.values()) > 0 else "degraded"
        }


# ============================================================================
# SINGLETON INSTANCE
# ============================================================================

_orchestrator_instance = None

def get_unified_orchestrator() -> UnifiedOrchestrator:
    """Get or create singleton orchestrator instance"""
    global _orchestrator_instance
    if _orchestrator_instance is None:
        _orchestrator_instance = UnifiedOrchestrator()
    return _orchestrator_instance


if __name__ == "__main__":
    # Example usage
    orchestrator = UnifiedOrchestrator()
    
    print("\n🎯 Unified Orchestrator Test")
    print("=" * 70)
    
    # Show available modules
    stats = orchestrator.get_module_stats()
    print(f"\nModules: {stats['available_modules']}/{stats['total_modules']} available")
    
    # Test analysis
    request = UnifiedAnalysisRequest(
        target_type="person",
        entity_name="Test Politician",
        text="I support universal healthcare and believe everyone deserves access to medical care.",
        context={"source": "campaign_speech"}
    )
    
    result = orchestrator.analyze(request)
    
    print(f"\n✅ Analysis Complete")
    print(f"   Entity: {result.entity_name}")
    print(f"   Modules executed: {len(result.modules_executed)}")
    print(f"   Overall score: {result.overall_score:.2f}")
    print(f"   Risk level: {result.risk_level}")
    print(f"   Execution time: {result.execution_time_ms:.0f}ms")
    
    if result.flags:
        print(f"\n   ⚠️ Flags:")
        for flag in result.flags:
            print(f"      • {flag}")
