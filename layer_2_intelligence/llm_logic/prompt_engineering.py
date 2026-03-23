"""Prompt engineering and technique selection module."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

try:
    from ..base_module import BaseModule
except ImportError:
    try:
        from core.intelligence.base_module import BaseModule
    except ImportError:
        class BaseModule:
            def __init__(self, config: Optional[Dict[str, Any]] = None):
                self.config = config or {}


class PromptEngineeringModule(BaseModule):
    """
    Prompt technique selector and optimizer for LLM applications.
    
    Based on PromptingTechniquesMatrix from prompting.md documentation.
    Selects optimal prompting strategy (zero-shot, CoT, RAG, tool calling, few-shot)
    based on task type, context, and desired output format.
    
    Capabilities:
    - Zero-shot prompting for simple factual queries
    - Chain-of-Thought (CoT) for reasoning tasks
    - RAG context injection for knowledge-grounded responses
    - Tool calling integration for external computation
    - Few-shot example selection (static or dynamic)
    - Composite strategy combining multiple techniques
    - Schema validation and guardrails
    """

    def __init__(self) -> None:
        super().__init__(
            name="PromptEngineeringModule",
            version="1.0.0",
            category="llm_logic",
        )
        self.description = (
            "Intelligent prompt technique selection and construction "
            "for optimal LLM performance across task types"
        )
        self.required_inputs = ["user_query", "task_type"]
        self.tags = ["prompting", "llm", "optimization", "techniques"]
        self.dependencies = []

        # Technique definitions
        self.techniques = {
            "zero_shot": {
                "description": "Direct prompting without examples",
                "use_cases": ["factual_qa", "simple_classification", "direct_response"],
                "confidence_threshold": 0.85,
                "augmentation": None,
            },
            "chain_of_thought": {
                "description": "Add reasoning steps with 'Think step by step' guidance",
                "use_cases": ["reasoning", "math", "logic", "complex_analysis"],
                "confidence_threshold": 0.92,
                "augmentation": "\n\nThink step by step.",
            },
            "rag": {
                "description": "Inject retrieved context from knowledge base",
                "use_cases": ["knowledge_retrieval", "factual_grounding", "documentation"],
                "confidence_threshold": 0.95,
                "augmentation": "context_injection",
            },
            "tool_calling": {
                "description": "Enable external function/tool invocation",
                "use_cases": ["computation", "search", "api_interaction", "data_fetch"],
                "confidence_threshold": 0.90,
                "augmentation": "tool_definitions",
            },
            "few_shot_static": {
                "description": "Include fixed examples in prompt",
                "use_cases": ["format_learning", "pattern_matching", "style_transfer"],
                "confidence_threshold": 0.88,
                "augmentation": "static_examples",
            },
            "few_shot_dynamic": {
                "description": "Select examples based on query similarity",
                "use_cases": ["adaptive_learning", "context_specific", "semantic_matching"],
                "confidence_threshold": 0.91,
                "augmentation": "dynamic_examples",
            },
            "composite": {
                "description": "Combine RAG + CoT + tool calling for complex tasks",
                "use_cases": ["multi_step", "research", "complex_reasoning"],
                "confidence_threshold": 0.96,
                "augmentation": "multiple",
            },
        }

        self.input_schema = {
            "user_query": {
                "type": "string",
                "description": "User's input question or request",
            },
            "task_type": {
                "type": "string",
                "description": "Type of task (factual_qa, reasoning, knowledge_retrieval, etc.)",
            },
            "desired_output_type": {
                "type": "string",
                "description": "Expected format (text, json, code, list, etc.)",
            },
            "external_context": {
                "type": "array",
                "description": "Optional RAG documents or knowledge snippets",
            },
            "available_tools": {
                "type": "array",
                "description": "Optional tool/function definitions",
            },
            "examples": {
                "type": "array",
                "description": "Optional few-shot examples",
            },
            "temperature": {
                "type": "number",
                "description": "LLM temperature setting (0-1, default: 0 for deterministic)",
            },
        }

    def get_output_schema(self) -> Dict[str, Any]:
        return {
            "status": "success|error",
            "technique": "str",
            "confidence": "float",
            "prompt": "str",
            "metadata": {
                "augmentations_applied": ["str"],
                "reasoning": "str",
                "fallback_available": "boolean",
            },
            "guardrails": {
                "temperature": "float",
                "schema_validation": "boolean",
                "retry_strategy": "str",
            },
        }

    def execute(self, **kwargs: Any) -> Dict[str, Any]:
        user_query = kwargs.get("user_query", "")
        task_type = kwargs.get("task_type", "")
        desired_output = kwargs.get("desired_output_type", "text")
        external_context = kwargs.get("external_context", [])
        available_tools = kwargs.get("available_tools", [])
        examples = kwargs.get("examples", [])
        temperature = kwargs.get("temperature", 0.0)

        if not user_query:
            return {"status": "error", "message": "user_query is required"}

        if not task_type:
            return {"status": "error", "message": "task_type is required"}

        # Select technique
        technique_result = self._select_technique(
            task_type, bool(external_context), bool(available_tools), bool(examples)
        )

        # Build prompt
        prompt_result = self._build_prompt(
            user_query,
            technique_result["technique"],
            external_context,
            available_tools,
            examples,
            desired_output,
        )

        # Apply guardrails
        guardrails = self._apply_guardrails(desired_output, temperature)

        return {
            "status": "success",
            "technique": technique_result["technique"],
            "confidence": technique_result["confidence"],
            "prompt": prompt_result["prompt"],
            "metadata": {
                "augmentations_applied": prompt_result["augmentations"],
                "reasoning": technique_result["reasoning"],
                "fallback_available": True,
            },
            "guardrails": guardrails,
        }

    def _select_technique(
        self,
        task_type: str,
        has_context: bool,
        has_tools: bool,
        has_examples: bool,
    ) -> Dict[str, Any]:
        """Select optimal prompting technique based on task and available resources."""
        
        # Composite strategy if multiple resources available
        if has_context and has_tools and task_type in ["multi_step", "research", "complex_reasoning"]:
            return {
                "technique": "composite",
                "confidence": self.techniques["composite"]["confidence_threshold"],
                "reasoning": "Complex task with context and tools available",
            }

        # RAG for knowledge tasks
        if has_context and task_type in ["knowledge_retrieval", "factual_grounding", "documentation"]:
            return {
                "technique": "rag",
                "confidence": self.techniques["rag"]["confidence_threshold"],
                "reasoning": "External context available for knowledge grounding",
            }

        # Tool calling for computation/search
        if has_tools and task_type in ["computation", "search", "api_interaction", "data_fetch"]:
            return {
                "technique": "tool_calling",
                "confidence": self.techniques["tool_calling"]["confidence_threshold"],
                "reasoning": "Tools available for external operations",
            }

        # CoT for reasoning tasks
        if task_type in ["reasoning", "math", "logic", "complex_analysis"]:
            return {
                "technique": "chain_of_thought",
                "confidence": self.techniques["chain_of_thought"]["confidence_threshold"],
                "reasoning": "Reasoning task benefits from step-by-step guidance",
            }

        # Few-shot if examples provided
        if has_examples:
            return {
                "technique": "few_shot_static",
                "confidence": self.techniques["few_shot_static"]["confidence_threshold"],
                "reasoning": "Examples provided for pattern learning",
            }

        # Default to zero-shot
        return {
            "technique": "zero_shot",
            "confidence": self.techniques["zero_shot"]["confidence_threshold"],
            "reasoning": "Simple task, direct prompting sufficient",
        }

    def _build_prompt(
        self,
        user_query: str,
        technique: str,
        external_context: List[Any],
        available_tools: List[Any],
        examples: List[Any],
        desired_output: str,
    ) -> Dict[str, Any]:
        """Construct prompt with appropriate augmentations."""
        parts = []
        augmentations = []

        # System instruction based on output type
        if desired_output == "json":
            parts.append("You must respond with valid JSON only.")
            augmentations.append("json_instruction")
        elif desired_output == "code":
            parts.append("Provide code only, no explanations unless asked.")
            augmentations.append("code_instruction")

        # RAG context injection
        if technique in ["rag", "composite"] and external_context:
            context_str = "\n\n".join(
                [f"Document {i+1}: {doc}" for i, doc in enumerate(external_context[:5])]
            )
            parts.append(f"Use the following context to answer:\n\n{context_str}")
            augmentations.append("rag_context")

        # Tool definitions
        if technique in ["tool_calling", "composite"] and available_tools:
            tool_str = "\n".join(
                [f"- {tool.get('name', 'tool')}: {tool.get('description', '')}"
                 for tool in available_tools[:10]]
            )
            parts.append(f"Available tools:\n{tool_str}")
            augmentations.append("tool_definitions")

        # Few-shot examples
        if technique.startswith("few_shot") and examples:
            example_str = "\n\n".join(
                [f"Example {i+1}:\nQ: {ex.get('input', '')}\nA: {ex.get('output', '')}"
                 for i, ex in enumerate(examples[:5])]
            )
            parts.append(f"Examples:\n{example_str}")
            augmentations.append("few_shot_examples")

        # Main query
        parts.append(f"\nQuestion: {user_query}")

        # CoT augmentation
        if technique in ["chain_of_thought", "composite"]:
            parts.append(self.techniques["chain_of_thought"]["augmentation"])
            augmentations.append("chain_of_thought")

        # Guardrails
        parts.append("\n\nIf you don't know the answer, say 'I don't know.'")
        augmentations.append("uncertainty_guardrail")

        prompt = "\n".join(parts)

        return {
            "prompt": prompt,
            "augmentations": augmentations,
        }

    def _apply_guardrails(
        self, desired_output: str, temperature: float
    ) -> Dict[str, Any]:
        """Define guardrails and validation strategy."""
        return {
            "temperature": temperature,
            "schema_validation": desired_output in ["json", "code"],
            "retry_strategy": "fallback_to_deterministic" if temperature > 0 else "none",
        }
