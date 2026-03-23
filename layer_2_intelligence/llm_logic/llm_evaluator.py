"""
LLM Evaluation Module

Provides comprehensive evaluation capabilities for LLM outputs including:
- Assertion-based unit testing
- LLM-as-Judge evaluation
- Hallucination detection and filtering

Based on Veritaxis LLMEvaluationEngine system.
"""

from typing import Dict, List, Any, Optional, Callable, Tuple
import re
import json

try:
    from ..base_module import BaseModule
except ImportError:
    try:
        from core.intelligence.base_module import BaseModule
    except ImportError:
        class BaseModule:
            def __init__(self, config: Optional[Dict[str, Any]] = None):
                self.config = config or {}


class LLMEvaluatorModule(BaseModule):
    """
    Module for evaluating LLM outputs using multiple evaluation strategies.
    
    Supports:
    - Assertion-based testing (exact match, contains, regex, custom functions)
    - LLM-as-Judge evaluation (using another LLM to score outputs)
    - Hallucination detection (factual consistency, source grounding, contradiction detection)
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(
            name="LLMEvaluatorModule",
            version="1.0.0",
            category="llm_logic"
        )
        self.config = config or {}
        self.eval_history: List[Dict[str, Any]] = []
        self.judge_disagreements: List[Dict[str, Any]] = []
        self.description = "LLM evaluation system with assertion testing, LLM-as-judge, and hallucination detection"
        self.tags = ["evaluation", "testing", "quality", "hallucination"]
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Return the expected output schema for evaluation results."""
        return {
            "type": "object",
            "properties": {
                "overall_pass": {"type": "boolean"},
                "pass_rate": {"type": "number"},
                "passed": {"type": "array"},
                "failed": {"type": "array"},
                "total_assertions": {"type": "integer"},
                "warnings": {"type": "array"},
                "confidence_score": {"type": "number"},
                "hallucination_detected": {"type": "boolean"},
                "overall_score": {"type": "number"}
            }
        }
        
    def execute(self, task_type: str, **kwargs) -> Dict[str, Any]:
        """
        Execute an evaluation task.
        
        Args:
            task_type: Type of evaluation ('assertion', 'judge', 'hallucination')
            **kwargs: Task-specific parameters
            
        Returns:
            Evaluation results with pass/fail status and details
        """
        if task_type == "assertion":
            return self._run_assertion_tests(**kwargs)
        elif task_type == "judge":
            return self._run_llm_as_judge(**kwargs)
        elif task_type == "hallucination":
            return self._detect_hallucinations(**kwargs)
        elif task_type == "batch_eval":
            return self._run_batch_evaluation(**kwargs)
        else:
            raise ValueError(f"Unknown evaluation task_type: {task_type}")
    
    # ========== Assertion-Based Testing ==========
    
    def _run_assertion_tests(
        self,
        output: str,
        assertions: List[Dict[str, Any]],
        strict_mode: bool = True
    ) -> Dict[str, Any]:
        """
        Run assertion-based unit tests on LLM output.
        
        Args:
            output: The LLM output to test
            assertions: List of assertion dicts with 'type' and 'value' keys
            strict_mode: If True, all assertions must pass
            
        Returns:
            Results dict with passed/failed assertions and overall status
        """
        results = {
            "passed": [],
            "failed": [],
            "total_assertions": len(assertions),
            "pass_rate": 0.0,
            "overall_pass": False
        }
        
        for idx, assertion in enumerate(assertions):
            assertion_type = assertion.get("type")
            expected = assertion.get("value")
            description = assertion.get("description", f"Assertion {idx + 1}")
            
            passed, message = self._evaluate_assertion(
                output, assertion_type, expected, assertion
            )
            
            result_entry = {
                "description": description,
                "type": assertion_type,
                "expected": expected,
                "passed": passed,
                "message": message
            }
            
            if passed:
                results["passed"].append(result_entry)
            else:
                results["failed"].append(result_entry)
        
        # Calculate pass rate
        if results["total_assertions"] > 0:
            results["pass_rate"] = len(results["passed"]) / results["total_assertions"]
        
        # Overall pass determination
        if strict_mode:
            results["overall_pass"] = len(results["failed"]) == 0
        else:
            results["overall_pass"] = results["pass_rate"] >= 0.8
        
        # Store in history
        self.eval_history.append({
            "type": "assertion",
            "results": results,
            "timestamp": self._get_timestamp()
        })
        
        return results
    
    def _evaluate_assertion(
        self,
        output: str,
        assertion_type: str,
        expected: Any,
        assertion_config: Dict[str, Any]
    ) -> Tuple[bool, str]:
        """
        Evaluate a single assertion.
        
        Returns:
            (passed, message) tuple
        """
        if assertion_type == "exact_match":
            passed = output.strip() == str(expected).strip()
            message = "Exact match" if passed else f"Expected '{expected}', got '{output[:100]}...'"
            return passed, message
        
        elif assertion_type == "contains":
            passed = str(expected) in output
            message = f"Contains '{expected}'" if passed else f"Does not contain '{expected}'"
            return passed, message
        
        elif assertion_type == "not_contains":
            passed = str(expected) not in output
            message = f"Does not contain '{expected}'" if passed else f"Should not contain '{expected}'"
            return passed, message
        
        elif assertion_type == "regex":
            pattern = re.compile(str(expected))
            match = pattern.search(output)
            passed = match is not None
            message = f"Matches regex '{expected}'" if passed else f"Does not match regex '{expected}'"
            return passed, message
        
        elif assertion_type == "length":
            min_len = assertion_config.get("min_length", 0)
            max_len = assertion_config.get("max_length", float('inf'))
            output_len = len(output)
            passed = min_len <= output_len <= max_len
            message = f"Length {output_len} in range [{min_len}, {max_len}]" if passed else \
                      f"Length {output_len} out of range [{min_len}, {max_len}]"
            return passed, message
        
        elif assertion_type == "json_valid":
            try:
                json.loads(output)
                return True, "Valid JSON"
            except json.JSONDecodeError as e:
                return False, f"Invalid JSON: {str(e)}"
        
        elif assertion_type == "json_schema":
            try:
                data = json.loads(output)
                schema = assertion_config.get("schema", {})
                passed = self._validate_json_schema(data, schema)
                message = "Matches JSON schema" if passed else "Does not match JSON schema"
                return passed, message
            except json.JSONDecodeError:
                return False, "Invalid JSON"
        
        elif assertion_type == "custom":
            # Custom function evaluation
            custom_func = assertion_config.get("function")
            if callable(custom_func):
                try:
                    result = custom_func(output)
                    passed = bool(result)
                    message = "Custom assertion passed" if passed else "Custom assertion failed"
                    return passed, message
                except Exception as e:
                    return False, f"Custom function error: {str(e)}"
            return False, "No custom function provided"
        
        else:
            return False, f"Unknown assertion type: {assertion_type}"
    
    def _validate_json_schema(self, data: Any, schema: Dict[str, Any]) -> bool:
        """
        Simple JSON schema validation (basic implementation).
        For production, use jsonschema library.
        """
        if "required_keys" in schema:
            if not isinstance(data, dict):
                return False
            for key in schema["required_keys"]:
                if key not in data:
                    return False
        
        if "type" in schema:
            expected_type = schema["type"]
            if expected_type == "object" and not isinstance(data, dict):
                return False
            elif expected_type == "array" and not isinstance(data, list):
                return False
            elif expected_type == "string" and not isinstance(data, str):
                return False
            elif expected_type == "number" and not isinstance(data, (int, float)):
                return False
        
        return True
    
    # ========== LLM-as-Judge Evaluation ==========
    
    def _run_llm_as_judge(
        self,
        output: str,
        question: str,
        criteria: List[str],
        reference_answer: Optional[str] = None,
        judge_model: Optional[Callable] = None,
        scoring_rubric: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Use an LLM to evaluate another LLM's output.
        
        Args:
            output: The LLM output to judge
            question: Original question/prompt
            criteria: List of evaluation criteria (e.g., "accuracy", "relevance", "coherence")
            reference_answer: Optional gold standard answer
            judge_model: Optional callable that takes prompt and returns LLM response
            scoring_rubric: Optional dict defining scoring scale
            
        Returns:
            Judgment results with scores and explanations
        """
        if scoring_rubric is None:
            scoring_rubric = {
                "scale": [1, 2, 3, 4, 5],
                "descriptions": {
                    1: "Poor - Does not meet criteria",
                    2: "Fair - Partially meets criteria",
                    3: "Good - Meets criteria adequately",
                    4: "Very Good - Exceeds criteria",
                    5: "Excellent - Far exceeds criteria"
                }
            }
        
        # Build judge prompt
        judge_prompt = self._build_judge_prompt(
            output, question, criteria, reference_answer, scoring_rubric
        )
        
        # Get judgment (simulated if no judge_model provided)
        if judge_model and callable(judge_model):
            judgment_text = judge_model(judge_prompt)
        else:
            # Simulated judgment for testing
            judgment_text = self._simulate_judgment(output, criteria, scoring_rubric)
        
        # Parse judgment
        scores = self._parse_judgment(judgment_text, criteria, scoring_rubric)
        
        # Calculate overall score
        overall_score = sum(scores.values()) / len(scores) if scores else 0.0
        
        results = {
            "overall_score": overall_score,
            "criteria_scores": scores,
            "judgment_text": judgment_text,
            "passed": overall_score >= 3.0,  # Default threshold
            "rubric": scoring_rubric
        }
        
        # Store in history
        self.eval_history.append({
            "type": "judge",
            "results": results,
            "timestamp": self._get_timestamp()
        })
        
        return results
    
    def _build_judge_prompt(
        self,
        output: str,
        question: str,
        criteria: List[str],
        reference_answer: Optional[str],
        scoring_rubric: Dict[str, Any]
    ) -> str:
        """Build prompt for LLM judge."""
        prompt = f"""You are an expert evaluator. Evaluate the following LLM output.

ORIGINAL QUESTION:
{question}

LLM OUTPUT TO EVALUATE:
{output}
"""
        
        if reference_answer:
            prompt += f"\nREFERENCE ANSWER:\n{reference_answer}\n"
        
        prompt += f"\nEVALUATION CRITERIA: {', '.join(criteria)}\n"
        prompt += f"\nSCORING SCALE:\n"
        
        for score, desc in scoring_rubric["descriptions"].items():
            prompt += f"{score}: {desc}\n"
        
        prompt += f"\nFor each criterion, provide a score from {scoring_rubric['scale'][0]} to {scoring_rubric['scale'][-1]} and explain your reasoning.\n"
        prompt += "Format: [CRITERION]: [SCORE] - [EXPLANATION]\n"
        
        return prompt
    
    def _simulate_judgment(
        self,
        output: str,
        criteria: List[str],
        scoring_rubric: Dict[str, Any]
    ) -> str:
        """
        Simulate LLM judgment for testing (heuristic-based scoring).
        """
        judgments = []
        
        for criterion in criteria:
            # Simple heuristics
            score = 3  # Default to "Good"
            
            if criterion.lower() in ["accuracy", "correctness"]:
                if len(output) > 50 and "?" not in output:
                    score = 4
                elif len(output) < 20:
                    score = 2
            
            elif criterion.lower() in ["relevance", "coherence"]:
                if len(output) > 30:
                    score = 4
                else:
                    score = 3
            
            elif criterion.lower() in ["completeness", "thoroughness"]:
                if len(output) > 100:
                    score = 4
                elif len(output) < 30:
                    score = 2
            
            explanation = scoring_rubric["descriptions"].get(score, "Adequate response")
            judgments.append(f"{criterion}: {score} - {explanation}")
        
        return "\n".join(judgments)
    
    def _parse_judgment(
        self,
        judgment_text: str,
        criteria: List[str],
        scoring_rubric: Dict[str, Any]
    ) -> Dict[str, float]:
        """
        Parse judgment text to extract scores.
        Expected format: "CRITERION: SCORE - EXPLANATION"
        """
        scores = {}
        
        for line in judgment_text.split("\n"):
            line = line.strip()
            if not line:
                continue
            
            # Try to parse "criterion: score - explanation"
            match = re.match(r"([^:]+):\s*(\d+(?:\.\d+)?)", line, re.IGNORECASE)
            if match:
                criterion = match.group(1).strip()
                score = float(match.group(2))
                
                # Match to known criteria (case-insensitive)
                for c in criteria:
                    if c.lower() in criterion.lower():
                        scores[c] = score
                        break
        
        return scores
    
    # ========== Hallucination Detection ==========
    
    def _detect_hallucinations(
        self,
        output: str,
        context: Optional[str] = None,
        source_documents: Optional[List[str]] = None,
        detection_strategies: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Detect potential hallucinations in LLM output.
        
        Args:
            output: The LLM output to check
            context: Optional context/prompt that was provided
            source_documents: Optional list of source documents for grounding check
            detection_strategies: List of strategies to use
            
        Returns:
            Detection results with hallucination indicators
        """
        if detection_strategies is None:
            detection_strategies = [
                "unsupported_claims",
                "contradiction_detection",
                "source_grounding",
                "confidence_markers"
            ]
        
        results = {
            "hallucination_detected": False,
            "confidence_score": 1.0,  # 1.0 = no hallucination, 0.0 = definite hallucination
            "warnings": [],
            "details": {}
        }
        
        # Strategy 1: Detect unsupported claims (confidence markers)
        if "confidence_markers" in detection_strategies:
            markers = self._check_confidence_markers(output)
            results["details"]["confidence_markers"] = markers
            if markers["low_confidence_detected"]:
                results["warnings"].append("Output contains low-confidence language")
                results["confidence_score"] *= 0.9
        
        # Strategy 2: Check for contradictions within output
        if "contradiction_detection" in detection_strategies:
            contradictions = self._detect_contradictions(output)
            results["details"]["contradictions"] = contradictions
            if contradictions["contradictions_found"]:
                results["warnings"].append("Potential contradictions detected")
                results["confidence_score"] *= 0.7
                results["hallucination_detected"] = True
        
        # Strategy 3: Source grounding check
        if "source_grounding" in detection_strategies and source_documents:
            grounding = self._check_source_grounding(output, source_documents)
            results["details"]["source_grounding"] = grounding
            if grounding["ungrounded_statements"] > 0:
                results["warnings"].append(f"{grounding['ungrounded_statements']} statements not grounded in sources")
                results["confidence_score"] *= (1.0 - grounding["ungrounded_ratio"] * 0.5)
                if grounding["ungrounded_ratio"] > 0.5:
                    results["hallucination_detected"] = True
        
        # Strategy 4: Detect factual claim patterns without evidence
        if "unsupported_claims" in detection_strategies and context:
            unsupported = self._detect_unsupported_claims(output, context)
            results["details"]["unsupported_claims"] = unsupported
            if unsupported["count"] > 0:
                results["warnings"].append(f"{unsupported['count']} potentially unsupported claims")
                results["confidence_score"] *= 0.85
        
        # Final determination
        if results["confidence_score"] < 0.6:
            results["hallucination_detected"] = True
        
        # Store in history
        self.eval_history.append({
            "type": "hallucination",
            "results": results,
            "timestamp": self._get_timestamp()
        })
        
        return results
    
    def _check_confidence_markers(self, output: str) -> Dict[str, Any]:
        """
        Check for confidence markers in output.
        Low-confidence phrases suggest potential uncertainty or hallucination.
        """
        low_confidence_phrases = [
            "i think", "i believe", "maybe", "perhaps", "possibly",
            "might be", "could be", "not sure", "uncertain",
            "i'm not certain", "it seems", "appears to be"
        ]
        
        output_lower = output.lower()
        detected_phrases = [phrase for phrase in low_confidence_phrases if phrase in output_lower]
        
        return {
            "low_confidence_detected": len(detected_phrases) > 0,
            "detected_phrases": detected_phrases,
            "count": len(detected_phrases)
        }
    
    def _detect_contradictions(self, output: str) -> Dict[str, Any]:
        """
        Detect contradictory statements in output (basic implementation).
        """
        # Simple contradiction detection: look for negation patterns
        sentences = re.split(r'[.!?]+', output)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        contradiction_patterns = [
            (r'\bnot\b', r'\bis\b'),
            (r'\bno\b', r'\byes\b'),
            (r'\balways\b', r'\bnever\b'),
            (r'\btrue\b', r'\bfalse\b')
        ]
        
        contradictions_found = False
        potential_contradictions = []
        
        for i, sent1 in enumerate(sentences):
            for j, sent2 in enumerate(sentences[i+1:], start=i+1):
                for pattern1, pattern2 in contradiction_patterns:
                    if re.search(pattern1, sent1, re.IGNORECASE) and re.search(pattern2, sent2, re.IGNORECASE):
                        # Check if sentences share common terms (simple heuristic)
                        words1 = set(sent1.lower().split())
                        words2 = set(sent2.lower().split())
                        if len(words1.intersection(words2)) > 2:
                            contradictions_found = True
                            potential_contradictions.append({
                                "sentence1": sent1,
                                "sentence2": sent2
                            })
        
        return {
            "contradictions_found": contradictions_found,
            "count": len(potential_contradictions),
            "examples": potential_contradictions[:3]  # Limit to 3 examples
        }
    
    def _check_source_grounding(
        self,
        output: str,
        source_documents: List[str]
    ) -> Dict[str, Any]:
        """
        Check if statements in output are grounded in source documents.
        """
        # Split output into statements
        statements = re.split(r'[.!?]+', output)
        statements = [s.strip() for s in statements if s.strip() and len(s) > 20]
        
        grounded_count = 0
        ungrounded_count = 0
        
        # Combine all source documents
        combined_sources = " ".join(source_documents).lower()
        
        for statement in statements:
            statement_lower = statement.lower()
            # Check if key terms from statement appear in sources
            words = [w for w in statement_lower.split() if len(w) > 4]
            
            if len(words) == 0:
                continue
            
            # Count how many significant words appear in sources
            matches = sum(1 for word in words if word in combined_sources)
            match_ratio = matches / len(words) if words else 0
            
            if match_ratio > 0.3:  # If 30%+ of words found in sources
                grounded_count += 1
            else:
                ungrounded_count += 1
        
        total = grounded_count + ungrounded_count
        ungrounded_ratio = ungrounded_count / total if total > 0 else 0.0
        
        return {
            "total_statements": total,
            "grounded_statements": grounded_count,
            "ungrounded_statements": ungrounded_count,
            "ungrounded_ratio": ungrounded_ratio
        }
    
    def _detect_unsupported_claims(self, output: str, context: str) -> Dict[str, Any]:
        """
        Detect factual claims that are not supported by context.
        """
        # Look for definitive claim patterns
        claim_patterns = [
            r'\b(is|are|was|were)\s+\w+',
            r'\baccording to\b',
            r'\bstudies show\b',
            r'\bresearch indicates\b',
            r'\bexperts say\b'
        ]
        
        claims = []
        for pattern in claim_patterns:
            matches = re.finditer(pattern, output, re.IGNORECASE)
            for match in matches:
                # Extract surrounding context
                start = max(0, match.start() - 30)
                end = min(len(output), match.end() + 30)
                claim_text = output[start:end].strip()
                claims.append(claim_text)
        
        # Check which claims are not in context
        context_lower = context.lower()
        unsupported = []
        
        for claim in claims:
            claim_words = [w for w in claim.lower().split() if len(w) > 4]
            matches = sum(1 for word in claim_words if word in context_lower)
            
            if len(claim_words) > 0 and matches / len(claim_words) < 0.3:
                unsupported.append(claim)
        
        return {
            "count": len(unsupported),
            "examples": unsupported[:3]
        }
    
    # ========== Batch Evaluation ==========
    
    def _run_batch_evaluation(
        self,
        test_cases: List[Dict[str, Any]],
        evaluation_type: str = "assertion"
    ) -> Dict[str, Any]:
        """
        Run evaluation on multiple test cases.
        
        Args:
            test_cases: List of test case dicts
            evaluation_type: Type of evaluation to run
            
        Returns:
            Batch results with aggregate statistics
        """
        results = {
            "total_cases": len(test_cases),
            "passed_cases": 0,
            "failed_cases": 0,
            "individual_results": [],
            "aggregate_score": 0.0
        }
        
        for idx, test_case in enumerate(test_cases):
            case_result = self.execute(evaluation_type, **test_case)
            
            results["individual_results"].append({
                "case_id": idx,
                "result": case_result
            })
            
            # Determine pass/fail
            if case_result.get("overall_pass") or case_result.get("passed"):
                results["passed_cases"] += 1
            else:
                results["failed_cases"] += 1
        
        # Calculate aggregate score
        if results["total_cases"] > 0:
            results["aggregate_score"] = results["passed_cases"] / results["total_cases"]
        
        return results
    
    # ========== Utility Methods ==========
    
    def get_eval_history(self, eval_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get evaluation history, optionally filtered by type."""
        if eval_type:
            return [e for e in self.eval_history if e["type"] == eval_type]
        return self.eval_history
    
    def get_judge_disagreements(self) -> List[Dict[str, Any]]:
        """Get tracked judge disagreements."""
        return self.judge_disagreements
    
    def clear_history(self):
        """Clear evaluation history."""
        self.eval_history.clear()
        self.judge_disagreements.clear()
    
    def _get_timestamp(self) -> str:
        """Get current timestamp (simplified)."""
        import time
        return str(int(time.time()))
