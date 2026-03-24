"""
Phase 2: Logic Compilation
Convert extracted content into:
- ITT rules (If-Then-That logic)
- Scoring logic
- State machines
- DAG execution graphs
"""

from typing import Dict, List, Any
from datetime import datetime
import uuid
from ..core.compiler import CompilationResult, CompilationPhase


class LogicCompilationPhase:
    """
    Phase 2: Logic Compilation
    
    Transforms extracted logic entities into executable logic nodes:
    - IF-THEN-THAT rules with conditions and actions
    - Scoring systems with weights and formulas
    - State machines for stateful logic
    - Classification rules
    - Validation rules
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        
    def execute(self, ingestion_artifacts: Dict[str, Any]) -> CompilationResult:
        """
        Execute logic compilation phase
        
        Args:
            ingestion_artifacts: Output from Phase 1
            
        Returns:
            Compilation result with logic nodes, rules, schemas
        """
        extracted_logic = ingestion_artifacts.get("extracted_logic", {})
        
        # Compile different logic types
        logic_nodes = self._compile_logic_nodes(extracted_logic)
        rules = self._compile_rules(extracted_logic)
        scorers = self._compile_scorers(extracted_logic)
        schemas = self._generate_schemas(logic_nodes, rules)
        
        #Detect gaps during compilation
        gaps = self._detect_compilation_gaps(logic_nodes, rules)
        
        return CompilationResult(
            phase=CompilationPhase.COMPILATION,
            status="complete",
            artifacts={
                "logic_nodes": logic_nodes,
                "rules": rules,
                "scorers": scorers,
                "schemas": schemas,
                "total_nodes": len(logic_nodes),
                "total_rules": len(rules)
            },
            gaps_detected=gaps,
            warnings=[],
            errors=[],
            timestamp=datetime.utcnow().isoformat()
        )
    
    def _compile_logic_nodes(self, extracted_logic: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Compile extracted entities into logic nodes"""
        nodes = []
        
        # Convert rules to logic nodes
        for rule in extracted_logic.get("rules", []):
            node = {
                "id": str(uuid.uuid4()),
                "type": "rule",
                "logic": {
                    "algorithm": "if_then_rule",
                    "parameters": {
                        "condition": rule.get("content", ""),
                        "confidence": rule.get("confidence", 0.5)
                    },
                    "formula": None,
                    "pseudocode": f"IF {rule.get('content', '')} THEN execute_action()"
                },
                "inputs": [
                    {
                        "name": "context",
                        "type": "object",
                        "schema": {"type": "object"},
                        "required": True
                    }
                ],
                "outputs": [
                    {
                        "name": "result",
                        "type": "boolean",
                        "schema": {"type": "boolean"},
                        "required": True
                    }
                ],
                "metadata": {
                    "description": rule.get("context", ""),
                    "source_line": rule.get("line_number", 0),
                    "confidence": rule.get("confidence", 0.5)
                },
                "fail_safes": [
                    {
                        "condition": "input_invalid",
                        "action": "fallback",
                        "severity": "medium",
                        "fallback_value": False
                    }
                ]
            }
            nodes.append(node)
        
        # Convert metrics to scorer nodes
        for metric in extracted_logic.get("metrics", []):
            node = {
                "id": str(uuid.uuid4()),
                "type": "scorer",
                "logic": {
                    "algorithm": "weighted_score",
                    "parameters": {
                        "metric_content": metric.get("content", ""),
                        "confidence": metric.get("confidence", 0.8)
                    },
                    "formula": "score = Σ(weight_i * value_i)",
                    "pseudocode": "Calculate weighted sum of input factors"
                },
                "inputs": [
                    {
                        "name": "factors",
                        "type": "object",
                        "schema": {"type": "object"},
                        "required": True
                    }
                ],
                "outputs": [
                    {
                        "name": "score",
                        "type": "number",
                        "schema": {"type": "number", "minimum": 0, "maximum": 1},
                        "required": True
                    }
                ],
                "metadata": {
                    "description": metric.get("context", ""),
                    "source_line": metric.get("line_number", 0),
                    "confidence": metric.get("confidence", 0.8)
                },
                "fail_safes": [
                    {
                        "condition": "invalid_input",
                        "action": "fallback",
                        "severity": "low",
                        "fallback_value": 0.5
                    }
                ]
            }
            nodes.append(node)
        
        # Convert constraints to validator nodes
        for constraint in extracted_logic.get("constraints", []):
            node = {
                "id": str(uuid.uuid4()),
                "type": "validator",
                "logic": {
                    "algorithm": "constraint_validation",
                    "parameters": {
                        "constraint": constraint.get("content", ""),
                        "strict": True
                    },
                    "formula": None,
                    "pseudocode": f"VALIDATE: {constraint.get('content', '')}"
                },
                "inputs": [
                    {
                        "name": "data",
                        "type": "any",
                        "schema": {},
                        "required": True
                    }
                ],
                "outputs": [
                    {
                        "name": "valid",
                        "type": "boolean",
                        "schema": {"type": "boolean"},
                        "required": True
                    },
                    {
                        "name": "violations",
                        "type": "array",
                        "schema": {"type": "array", "items": {"type": "string"}},
                        "required": False
                    }
                ],
                "metadata": {
                    "description": constraint.get("context", ""),
                    "source_line": constraint.get("line_number", 0),
                    "confidence": constraint.get("confidence", 0.95)
                },
                "fail_safes": [
                    {
                        "condition": "validation_error",
                        "action": "alert",
                        "severity": "high"
                    }
                ]
            }
            nodes.append(node)
        
        return nodes
    
    def _compile_rules(self, extracted_logic: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Compile ITT (If-Then-That) rules with conflict resolution"""
        rules = []
        
        for idx, rule_entity in enumerate(extracted_logic.get("rules", []), 1):
            rule = {
                "id": f"rule_{idx:03d}",
                "condition": {
                    "expression": rule_entity.get("content", ""),
                    "variables": self._extract_variables(rule_entity.get("content", "")),
                    "threshold": None
                },
                "action": {
                    "type": "execute",
                    "parameters": {
                        "action": "evaluate_rule",
                        "priority": 100 - idx  # Higher priority for earlier rules
                    }
                },
                "priority": 100 - idx,
                "conflict_resolution": "priority_based",
                "metadata": {
                    "source_line": rule_entity.get("line_number", 0),
                    "confidence": rule_entity.get("confidence", 0.7)
                }
            }
            rules.append(rule)
        
        return rules
    
    def _compile_scorers(self, extracted_logic: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Compile scoring systems with formulas"""
        scorers = []
        
        thresholds = extracted_logic.get("thresholds", [])
        metrics = extracted_logic.get("metrics", [])
        
        if metrics:
            scorer = {
                "id": "main_scorer",
                "formula": "score = Σ(weight_i * component_i)",
                "components": [
                    {
                        "name": f"metric_{i}",
                        "value": 0,
                        "weight": 1.0 / len(metrics) if metrics else 1.0,
                        "decay_factor": 1.0
                    }
                    for i in range(len(metrics))
                ],
                "thresholds": {
                    "high": max([self._extract_number(t.get("content", "0")) 
                                for t in thresholds]) if thresholds else 0.8,
                    "medium": 0.5,
                    "low": 0.2
                },
                "confidence": 0.85
            }
            scorers.append(scorer)
        
        return scorers
    
    def _generate_schemas(
        self, 
        logic_nodes: List[Dict[str, Any]], 
        rules: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Generate JSON schemas for the compiled system"""
        return {
            "logic_node_schema": {
                "$schema": "http://json-schema.org/draft-07/schema#",
                "type": "object",
                "required": ["id", "type", "logic"],
                "properties": {
                    "id": {"type": "string"},
                    "type": {"type": "string", "enum": ["rule", "scorer", "validator", "transformer"]},
                    "logic": {"type": "object"}
                }
            },
            "rule_schema": {
                "$schema": "http://json-schema.org/draft-07/schema#",
                "type": "object",
                "required": ["id", "condition", "action"],
                "properties": {
                    "id": {"type": "string"},
                    "condition": {"type": "object"},
                    "action": {"type": "object"},
                    "priority": {"type": "integer"}
                }
            }
        }
    
    def _extract_variables(self, text: str) -> List[str]:
        """Extract variable names from text"""
        import re
        # Simple variable extraction - matches common patterns
        variables = set()
        # Match words that look like variables
        for word in re.findall(r'\b[a-z_][a-z0-9_]*\b', text.lower()):
            if word not in ['if', 'then', 'and', 'or', 'not', 'when', 'the', 'a', 'an']:
                variables.add(word)
        return list(variables)
    
    def _extract_number(self, text: str) -> float:
        """Extract first number from text"""
        import re
        matches = re.findall(r'[\d.]+', text)
        return float(matches[0]) if matches else 0.0
    
    def _detect_compilation_gaps(
        self, 
        logic_nodes: List[Dict[str, Any]], 
        rules: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Detect gaps in compiled logic"""
        gaps = []
        
        # Gap: No default action
        if not any(r.get("action", {}).get("type") == "default" for r in rules):
            gaps.append({
                "type": "missing_default_action",
                "severity": "medium",
                "description": "No default action defined for unmatched cases",
                "recommendation": "Add a fallback rule that handles all unmatched inputs"
            })
        
        # Gap: No scoring normalization
        scorer_nodes = [n for n in logic_nodes if n.get("type") == "scorer"]
        if scorer_nodes and not any("normalization" in n.get("logic", {}).get("algorithm", "") 
                                    for n in scorer_nodes):
            gaps.append({
                "type": "missing_normalization",
                "severity": "low",
                "description": "Scoring logic lacks normalization strategy",
                "recommendation": "Add min-max or z-score normalization to ensure consistent output ranges"
            })
        
        return gaps
