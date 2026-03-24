"""
Integration adapter for Assumption-to-System-Translator module.

Provides unified interface for converting LLM assumptions to system specifications.
"""

try:
    from .assumption import AssumptionAnalyzer
    from .compiler import SpecificationCompiler
    from .extractor import SpecificationExtractor
    from .classifier import AssumptionClassifier
    HAS_CORE = True
except ImportError:
    HAS_CORE = False


class AssumptionToSystemTranslatorAdapter:
    """Integration adapter for assumption translation."""
    
    def __init__(self):
        self.analyzer = AssumptionAnalyzer() if HAS_CORE else None
        self.compiler = SpecificationCompiler() if HAS_CORE else None
        self.extractor = SpecificationExtractor() if HAS_CORE else None
        self.classifier = AssumptionClassifier() if HAS_CORE else None
    
    def translate_assumption_to_spec(self, assumption: str) -> dict:
        """Translate assumption to system specification."""
        if not HAS_CORE:
            return {"error": "Module not fully initialized"}
        
        try:
            # Classify assumption
            classification = self.classifier.classify(assumption)
            
            # Extract specification
            spec = self.extractor.extract(assumption)
            
            # Compile to executable
            compiled = self.compiler.compile(spec)
            
            return {
                "assumption": assumption,
                "classification": classification,
                "specification": spec,
                "compiled": compiled,
                "status": "success"
            }
        except Exception as e:
            return {
                "error": str(e),
                "status": "failed"
            }
    
    def batch_translate(self, assumptions: list) -> list:
        """Translate multiple assumptions."""
        return [self.translate_assumption_to_spec(a) for a in assumptions]


def get_translator():
    """Get assumption translator adapter."""
    return AssumptionToSystemTranslatorAdapter()
