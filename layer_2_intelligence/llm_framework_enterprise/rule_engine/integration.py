"""
Integration adapter for If-This-Then-That++ Rule Engine.

Provides unified interface for rule-based decision making.
"""

try:
    from .itt_engine.core import RuleEngine
    from .itt_engine.compiler import RuleCompiler
    HAS_CORE = True
except ImportError:
    HAS_CORE = False


class ITTPlusEngineAdapter:
    """Integration adapter for If-This-Then-That++ engine."""
    
    def __init__(self):
        self.engine = RuleEngine() if HAS_CORE else None
        self.compiler = RuleCompiler() if HAS_CORE else None
    
    def define_rule(self, name: str, condition: str, action: str, priority: int = 0) -> dict:
        """Define a new rule."""
        if not HAS_CORE:
            return {"error": "Engine not initialized"}
        
        try:
            rule = {
                "name": name,
                "condition": condition,
                "action": action,
                "priority": priority
            }
            self.engine.add_rule(rule)
            return {"status": "success", "rule": rule}
        except Exception as e:
            return {"error": str(e), "status": "failed"}
    
    def evaluate(self, context: dict) -> dict:
        """Evaluate rules against context."""
        if not HAS_CORE:
            return {"error": "Engine not initialized"}
        
        try:
            results = self.engine.evaluate(context)
            return {
                "context": context,
                "matched_rules": results,
                "status": "success"
            }
        except Exception as e:
            return {"error": str(e), "status": "failed"}
    
    def compile_rules(self, rules: list) -> dict:
        """Compile rule set."""
        if not HAS_CORE:
            return {"error": "Compiler not initialized"}
        
        try:
            compiled = self.compiler.compile(rules)
            return {
                "rules": len(rules),
                "compiled": compiled,
                "status": "success"
            }
        except Exception as e:
            return {"error": str(e), "status": "failed"}


def get_rule_engine():
    """Get ITT++ engine adapter."""
    return ITTPlusEngineAdapter()
