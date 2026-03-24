"""
Example integration: Using Vertical Intelligence Packs with LLM Framework

This script demonstrates how to integrate vertical packs into production workflows.
"""

import logging
from typing import Dict, Any, Optional
from pathlib import Path

# Configure logging per JMAY constitution
logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(message)s'
)
logger = logging.getLogger(__name__)

# Import vertical intelligence packs
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

try:
    from vertical_intelligence_packs import load_pack, list_available_packs
    from vertical_intelligence_packs.core import VerticalPack
    logger.info("[OK] Vertical Intelligence Packs loaded")
except ImportError as e:
    logger.error(f"[ERROR] Failed to import vertical_intelligence_packs: {e}")
    raise


class VerticalAIApplication:
    """
    Production application using Vertical Intelligence Packs
    
    Demonstrates integration patterns for enterprise deployment.
    """
    
    def __init__(self, pack_id: str, llm_provider: str = "openai"):
        """Initialize application with a vertical pack"""
        logger.info(f"[INFO] Initializing application with pack: {pack_id}")
        
        # Load the vertical pack
        self.pack = load_pack(pack_id)
        if not self.pack:
            raise ValueError(f"Pack not found: {pack_id}")
        
        # Validate pack
        errors = self.pack.validate()
        if errors:
            logger.warning(f"[WARN] Pack validation warnings: {errors}")
        
        self.llm_provider = llm_provider
        logger.info(f"[OK] Application initialized with {self.pack.pack_name}")
    
    def generate_with_compliance(
        self,
        prompt_id: str,
        variables: Dict[str, Any],
        enable_compliance: bool = True
    ) -> Dict[str, Any]:
        """
        Generate content using pack prompts with compliance checks
        
        Args:
            prompt_id: ID of prompt template from pack
            variables: Variables to render in template
            enable_compliance: Whether to run compliance checks
        
        Returns:
            Dict with generated content and compliance status
        """
        logger.info(f"[INFO] Generating content with prompt: {prompt_id}")
        
        # Get prompt template
        if prompt_id not in self.pack.prompt_library:
            raise ValueError(f"Prompt not found: {prompt_id}")
        
        prompt_template = self.pack.prompt_library[prompt_id]
        
        # Render prompt
        try:
            rendered_prompt = prompt_template.render(**variables)
            logger.info("[OK] Prompt rendered successfully")
        except Exception as e:
            logger.error(f"[ERROR] Failed to render prompt: {e}")
            raise
        
        # Generate content (mock for example)
        # In production, integrate with actual LLM provider
        generated_content = self._call_llm(
            prompt=rendered_prompt,
            temperature=prompt_template.temperature,
            max_tokens=prompt_template.max_tokens
        )
        
        # Run compliance checks if enabled
        compliance_results = []
        if enable_compliance:
            compliance_results = self._check_compliance(generated_content)
        
        return {
            "content": generated_content,
            "prompt_id": prompt_id,
            "compliance_passed": all(r["passed"] for r in compliance_results),
            "compliance_results": compliance_results,
            "metadata": {
                "pack_id": self.pack.pack_id,
                "pack_version": self.pack.version,
                "template_used": prompt_id
            }
        }
    
    def route_to_agent(
        self,
        task: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Route task to appropriate agent from pack
        
        Args:
            task: Description of task
            context: Context information
        
        Returns:
            Agent routing decision
        """
        logger.info(f"[INFO] Routing task: {task}")
        
        # Simple routing logic (in production, use more sophisticated routing)
        best_agent = None
        best_score = 0
        
        for agent_id, agent in self.pack.agent_roles.items():
            score = self._calculate_agent_match_score(task, agent)
            if score > best_score:
                best_score = score
                best_agent = agent
        
        if not best_agent:
            logger.warning("[WARN] No suitable agent found for task")
            return {"error": "No suitable agent"}
        
        logger.info(f"[OK] Routed to agent: {best_agent.role_name}")
        
        return {
            "agent_id": best_agent.role_id,
            "agent_name": best_agent.role_name,
            "confidence": best_score,
            "requires_approval": best_agent.requires_human_approval,
            "system_prompt": best_agent.system_prompt
        }
    
    def validate_against_rules(
        self,
        content: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Validate content against compliance rules
        
        Args:
            content: Content to validate
            context: Additional context for validation
        
        Returns:
            Validation results
        """
        logger.info("[INFO] Running compliance validation")
        
        violations = []
        warnings = []
        
        for rule_id, rule in self.pack.compliance_rules.items():
            result = self._validate_rule(content, rule, context)
            
            if result["violated"]:
                violations.append({
                    "rule_id": rule_id,
                    "rule_name": rule.rule_name,
                    "level": rule.level.value,
                    "message": rule.violation_message,
                    "remediation": rule.remediation_steps
                })
            elif result["warning"]:
                warnings.append({
                    "rule_id": rule_id,
                    "rule_name": rule.rule_name,
                    "message": result["message"]
                })
        
        passed = len(violations) == 0
        
        if passed:
            logger.info("[OK] All compliance checks passed")
        else:
            logger.warning(f"[WARN] {len(violations)} compliance violations detected")
        
        return {
            "passed": passed,
            "violations": violations,
            "warnings": warnings,
            "rules_checked": len(self.pack.compliance_rules)
        }
    
    def retrieve_knowledge(
        self,
        query: str,
        schema_id: str,
        top_k: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Retrieve relevant knowledge using RAG schema
        
        Args:
            query: Search query
            schema_id: ID of RAG schema to use
            top_k: Number of results to return
        
        Returns:
            Retrieved documents and metadata
        """
        logger.info(f"[INFO] Retrieving knowledge with schema: {schema_id}")
        
        if schema_id not in self.pack.rag_schemas:
            raise ValueError(f"RAG schema not found: {schema_id}")
        
        schema = self.pack.rag_schemas[schema_id]
        k = top_k or schema.top_k
        
        # Mock retrieval (in production, integrate with vector DB)
        results = self._retrieve_from_vector_db(
            query=query,
            schema=schema,
            top_k=k
        )
        
        logger.info(f"[OK] Retrieved {len(results)} documents")
        
        return {
            "query": query,
            "schema_id": schema_id,
            "results": results,
            "total_results": len(results),
            "retrieval_method": schema.retrieval_method
        }
    
    def run_benchmark(self, benchmark_id: str) -> Dict[str, Any]:
        """
        Run evaluation benchmark from pack
        
        Args:
            benchmark_id: ID of benchmark to run
        
        Returns:
            Benchmark results
        """
        logger.info(f"[INFO] Running benchmark: {benchmark_id}")
        
        if benchmark_id not in self.pack.benchmarks:
            raise ValueError(f"Benchmark not found: {benchmark_id}")
        
        benchmark = self.pack.benchmarks[benchmark_id]
        
        # Run test cases
        results = []
        for test_case in benchmark.test_cases:
            result = self._run_test_case(test_case)
            results.append(result)
        
        # Calculate metrics
        metrics = self._calculate_metrics(results, benchmark.metrics)
        
        # Check quality gates
        gates_passed = all(
            metrics.get(gate, 0) >= threshold
            for gate, threshold in benchmark.quality_gates.items()
        )
        
        logger.info(f"[OK] Benchmark complete. Gates passed: {gates_passed}")
        
        return {
            "benchmark_id": benchmark_id,
            "benchmark_name": benchmark.benchmark_name,
            "test_cases_run": len(results),
            "metrics": metrics,
            "quality_gates_passed": gates_passed,
            "quality_gates": benchmark.quality_gates
        }
    
    # Private helper methods (mock implementations)
    
    def _call_llm(self, prompt: str, temperature: float, max_tokens: Optional[int]) -> str:
        """Mock LLM call - replace with actual provider integration"""
        return f"[Mock LLM Response for: {prompt[:50]}...]"
    
    def _check_compliance(self, content: str) -> list:
        """Run all compliance checks"""
        results = []
        for rule_id, rule in self.pack.compliance_rules.items():
            results.append({
                "rule_id": rule_id,
                "passed": True,  # Mock - implement actual validation
                "level": rule.level.value
            })
        return results
    
    def _calculate_agent_match_score(self, task: str, agent) -> float:
        """Calculate how well an agent matches a task"""
        # Simple mock scoring
        return 0.8 if "analysis" in task.lower() else 0.5
    
    def _validate_rule(self, content: str, rule, context: Optional[Dict]) -> Dict:
        """Validate content against a specific rule"""
        # Mock validation - implement actual rule checking
        return {"violated": False, "warning": False}
    
    def _retrieve_from_vector_db(self, query: str, schema, top_k: int) -> list:
        """Mock vector DB retrieval"""
        return [
            {"text": f"Mock document {i}", "score": 0.9 - (i * 0.1)}
            for i in range(min(top_k, 3))
        ]
    
    def _run_test_case(self, test_case: Dict) -> Dict:
        """Run a single test case"""
        # Mock test execution
        return {"passed": True, "score": 0.92}
    
    def _calculate_metrics(self, results: list, metric_names: list) -> Dict:
        """Calculate metrics from test results"""
        # Mock metric calculation
        return {metric: 0.90 for metric in metric_names}


def example_healthcare_workflow():
    """Example: Healthcare clinical note summarization workflow"""
    logger.info("\n" + "="*60)
    logger.info("EXAMPLE: Healthcare Workflow")
    logger.info("="*60 + "\n")
    
    # Initialize application with healthcare pack
    app = VerticalAIApplication("healthcare_enterprise_v1")
    
    # Example 1: Generate clinical note summary
    logger.info("[INFO] Example 1: Clinical Note Summary")
    result = app.generate_with_compliance(
        prompt_id="clinical_note_summary",
        variables={
            "clinical_note": "Patient presents with chest pain, duration 2 hours...",
            "patient_context": "65yo male with history of CAD",
            "encounter_type": "Emergency Department"
        }
    )
    logger.info(f"[OK] Generated content (compliance passed: {result['compliance_passed']})")
    
    # Example 2: Route to appropriate agent
    logger.info("\n[INFO] Example 2: Agent Routing")
    routing = app.route_to_agent(
        task="Analyze patient symptoms for triage",
        context={"urgency": "moderate"}
    )
    logger.info(f"[OK] Routed to: {routing['agent_name']}")
    
    # Example 3: Compliance validation
    logger.info("\n[INFO] Example 3: Compliance Validation")
    validation = app.validate_against_rules(
        content="Patient John Doe, MRN 12345...",
        context={"document_type": "clinical_note"}
    )
    logger.info(f"[OK] Compliance check: {'PASSED' if validation['passed'] else 'FAILED'}")
    
    # Example 4: Knowledge retrieval
    logger.info("\n[INFO] Example 4: Knowledge Retrieval")
    knowledge = app.retrieve_knowledge(
        query="chest pain treatment guidelines",
        schema_id="clinical_guidelines"
    )
    logger.info(f"[OK] Retrieved {knowledge['total_results']} documents")
    
    logger.info("\n" + "="*60 + "\n")


def example_financial_workflow():
    """Example: Financial fraud detection workflow"""
    logger.info("\n" + "="*60)
    logger.info("EXAMPLE: Financial Services Workflow")
    logger.info("="*60 + "\n")
    
    app = VerticalAIApplication("financial_services_enterprise_v1")
    
    # Example: Fraud detection
    logger.info("[INFO] Example: Fraud Detection Analysis")
    result = app.generate_with_compliance(
        prompt_id="fraud_detection",
        variables={
            "transaction_data": {"amount": 50000, "location": "overseas"},
            "customer_profile": {"avg_transaction": 500, "location": "USA"},
            "historical_patterns": {"flagged_before": False}
        }
    )
    logger.info(f"[OK] Fraud analysis complete")
    
    # Run compliance validation
    validation = app.validate_against_rules(
        content="Transaction analysis results...",
        context={"transaction_type": "wire_transfer"}
    )
    logger.info(f"[OK] AML/KYC compliance: {'PASSED' if validation['passed'] else 'FAILED'}")
    
    logger.info("\n" + "="*60 + "\n")


def main():
    """Main example runner"""
    logger.info("[OK] Vertical Intelligence Packs - Integration Examples\n")
    
    # List available packs
    packs = list_available_packs()
    logger.info(f"[INFO] Available packs: {', '.join(packs)}\n")
    
    # Run examples if packs are available
    if "healthcare_enterprise_v1" in packs:
        example_healthcare_workflow()
    else:
        logger.warning("[WARN] Healthcare pack not found. Run 'cli.py create healthcare' first")
    
    if "financial_services_enterprise_v1" in packs:
        example_financial_workflow()
    else:
        logger.warning("[WARN] Financial pack not found. Run 'cli.py create financial' first")
    
    logger.info("[OK] Examples complete")


if __name__ == "__main__":
    main()
