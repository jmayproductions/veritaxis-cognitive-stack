"""
LLM Context Management Module

Provides intelligent context construction and optimization for LLM prompts:
- Token budget management and context trimming
- Structured input/output formatting
- Context redundancy detection
- N-shot example selection and formatting
- Chain-of-thought scaffolding
- Resource grounding and citation

Based on "What We Learned from a Year of Building with LLMs" best practices.
"""

from typing import Dict, List, Any, Optional, Tuple, Callable
import json
import re

try:
    from core.intelligence.base_module import BaseModule
except ImportError:
    try:
        from ..base_module import BaseModule
    except ImportError:
        class BaseModule:
            """Fallback BaseModule"""
            def __init__(self, name=None, version=None, category=None):
                pass


class ContextManagerModule(BaseModule):
    """
    Module for managing LLM context construction, optimization, and token budgeting.
    
    Implements best practices:
    - Context sculpting (chisel away superfluous material)
    - Structured relationships between context parts
    - Token counting and budget enforcement
    - N-shot example curation (n ≥ 5 recommended)
    - Explicit chain-of-thought scaffolding
    - Resource grounding with citation requirements
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(
            name="ContextManagerModule",
            version="1.0.0",
            category="llm_logic"
        )
        self.config = config or {}
        self.default_token_budget = self.config.get("default_token_budget", 8000)
        self.chars_per_token = self.config.get("chars_per_token", 4)  # Rough estimate
        self.description = "LLM context construction and optimization with token management"
        self.tags = ["context", "tokens", "optimization", "prompting", "structured-io"]
        
    def get_output_schema(self) -> Dict[str, Any]:
        """Return the expected output schema for context operations."""
        return {
            "type": "object",
            "properties": {
                "context": {"type": "string"},
                "token_count": {"type": "integer"},
                "token_budget": {"type": "integer"},
                "sections": {"type": "array"},
                "optimizations_applied": {"type": "array"},
                "warnings": {"type": "array"}
            }
        }
    
    def execute(self, task_type: str, **kwargs) -> Dict[str, Any]:
        """
        Execute a context management task.
        
        Args:
            task_type: Type of operation ('build', 'optimize', 'format', 'trim', 'n_shot', 'cot_scaffold')
            **kwargs: Task-specific parameters
            
        Returns:
            Context operation results
        """
        if task_type == "build":
            return self._build_context(**kwargs)
        elif task_type == "optimize":
            return self._optimize_context(**kwargs)
        elif task_type == "format":
            return self._format_structured_io(**kwargs)
        elif task_type == "trim":
            return self._trim_context(**kwargs)
        elif task_type == "n_shot":
            return self._build_n_shot_examples(**kwargs)
        elif task_type == "cot_scaffold":
            return self._build_cot_scaffold(**kwargs)
        elif task_type == "ground_resources":
            return self._ground_with_resources(**kwargs)
        else:
            raise ValueError(f"Unknown task_type: {task_type}")
    
    # ========== Context Building ==========
    
    def _build_context(
        self,
        sections: List[Dict[str, Any]],
        token_budget: Optional[int] = None,
        priority_order: Optional[List[str]] = None,
        include_metadata: bool = True
    ) -> Dict[str, Any]:
        """
        Build structured context from multiple sections with token budget management.
        
        Args:
            sections: List of section dicts with 'name', 'content', 'priority' keys
            token_budget: Maximum tokens (chars/4 estimate)
            priority_order: Order of sections to preserve if trimming needed
            include_metadata: Whether to add structural markers
            
        Returns:
            Built context with token tracking
        """
        budget = token_budget or self.default_token_budget
        
        # Sort by priority if specified
        if priority_order:
            section_map = {s['name']: s for s in sections}
            sorted_sections = [section_map[name] for name in priority_order if name in section_map]
            # Add any remaining sections
            sorted_sections += [s for s in sections if s['name'] not in priority_order]
        else:
            # Sort by priority field (higher = more important)
            sorted_sections = sorted(sections, key=lambda s: s.get('priority', 0), reverse=True)
        
        # Build context incrementally
        context_parts = []
        total_chars = 0
        included_sections = []
        warnings = []
        
        for section in sorted_sections:
            section_name = section['name']
            section_content = section['content']
            
            # Add metadata markers if requested
            if include_metadata:
                header = f"\n### {section_name} ###\n"
                footer = f"\n### END {section_name} ###\n"
                full_section = header + section_content + footer
            else:
                full_section = section_content + "\n\n"
            
            section_chars = len(full_section)
            section_tokens = self._estimate_tokens(section_chars)
            
            # Check if we can fit this section
            if total_chars + section_chars <= budget * self.chars_per_token:
                context_parts.append(full_section)
                total_chars += section_chars
                included_sections.append(section_name)
            else:
                warnings.append(f"Section '{section_name}' excluded due to token budget ({section_tokens} tokens)")
        
        context = "".join(context_parts).strip()
        token_count = self._estimate_tokens(len(context))
        
        return {
            "context": context,
            "token_count": token_count,
            "token_budget": budget,
            "sections": included_sections,
            "excluded_sections": len(sections) - len(included_sections),
            "warnings": warnings
        }
    
    # ========== Context Optimization ==========
    
    def _optimize_context(
        self,
        context: str,
        optimization_strategies: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Optimize context by removing redundancy, poor formatting, and contradictions.
        
        Implements "Michaelangelo approach": chisel away superfluous material.
        
        Args:
            context: Raw context to optimize
            optimization_strategies: List of strategies to apply
            
        Returns:
            Optimized context with applied optimizations log
        """
        if optimization_strategies is None:
            optimization_strategies = [
                "remove_redundancy",
                "fix_formatting",
                "remove_contradictions",
                "compress_whitespace"
            ]
        
        optimized = context
        applied_optimizations = []
        
        for strategy in optimization_strategies:
            if strategy == "remove_redundancy":
                optimized, removed = self._remove_redundant_sentences(optimized)
                if removed > 0:
                    applied_optimizations.append(f"Removed {removed} redundant sentences")
            
            elif strategy == "fix_formatting":
                optimized = self._fix_formatting(optimized)
                applied_optimizations.append("Fixed formatting inconsistencies")
            
            elif strategy == "remove_contradictions":
                optimized, flagged = self._flag_contradictions(optimized)
                if flagged:
                    applied_optimizations.append(f"Flagged {len(flagged)} potential contradictions")
            
            elif strategy == "compress_whitespace":
                original_len = len(optimized)
                optimized = self._compress_whitespace(optimized)
                saved = original_len - len(optimized)
                if saved > 0:
                    applied_optimizations.append(f"Compressed whitespace (saved {saved} chars)")
        
        original_tokens = self._estimate_tokens(len(context))
        optimized_tokens = self._estimate_tokens(len(optimized))
        tokens_saved = original_tokens - optimized_tokens
        
        return {
            "original_context": context,
            "optimized_context": optimized,
            "original_tokens": original_tokens,
            "optimized_tokens": optimized_tokens,
            "tokens_saved": tokens_saved,
            "optimizations_applied": applied_optimizations,
            "compression_ratio": len(optimized) / len(context) if len(context) > 0 else 1.0
        }
    
    def _remove_redundant_sentences(self, text: str) -> Tuple[str, int]:
        """Remove sentences that are too similar to others."""
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        unique_sentences = []
        seen_normalized = set()
        removed_count = 0
        
        for sent in sentences:
            # Normalize for comparison (lowercase, remove extra spaces)
            normalized = ' '.join(sent.lower().split())
            
            # Check similarity with existing sentences
            is_duplicate = False
            for seen in seen_normalized:
                if self._sentence_similarity(normalized, seen) > 0.85:
                    is_duplicate = True
                    removed_count += 1
                    break
            
            if not is_duplicate:
                unique_sentences.append(sent)
                seen_normalized.add(normalized)
        
        return '. '.join(unique_sentences) + '.', removed_count
    
    def _sentence_similarity(self, sent1: str, sent2: str) -> float:
        """Calculate simple word overlap similarity."""
        words1 = set(sent1.split())
        words2 = set(sent2.split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union) if union else 0.0
    
    def _fix_formatting(self, text: str) -> str:
        """Fix common formatting issues."""
        # Fix multiple newlines
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        # Fix spacing around punctuation
        text = re.sub(r'\s+([.,!?;:])', r'\1', text)
        text = re.sub(r'([.,!?;:])\s*([a-zA-Z])', r'\1 \2', text)
        
        # Fix capitalization after periods
        text = re.sub(r'\.(\s+)([a-z])', lambda m: '.' + m.group(1) + m.group(2).upper(), text)
        
        return text
    
    def _flag_contradictions(self, text: str) -> Tuple[str, List[str]]:
        """Flag potential contradictions (simple heuristic)."""
        sentences = re.split(r'[.!?]+', text)
        contradictions = []
        
        # Simple patterns that might indicate contradiction
        negation_patterns = [
            (r'\bis\b', r'\bis\s+not\b'),
            (r'\bhas\b', r'\bhas\s+no\b'),
            (r'\bcan\b', r'\bcannot\b'),
            (r'\bwill\b', r'\bwill\s+not\b'),
            (r'\balways\b', r'\bnever\b')
        ]
        
        for i, sent1 in enumerate(sentences):
            for j, sent2 in enumerate(sentences[i+1:], start=i+1):
                for pos_pattern, neg_pattern in negation_patterns:
                    if re.search(pos_pattern, sent1, re.IGNORECASE) and \
                       re.search(neg_pattern, sent2, re.IGNORECASE):
                        # Check if they share common terms
                        words1 = set(sent1.lower().split())
                        words2 = set(sent2.lower().split())
                        if len(words1.intersection(words2)) > 3:
                            contradictions.append(f"Sentences {i+1} and {j+1}")
        
        return text, contradictions
    
    def _compress_whitespace(self, text: str) -> str:
        """Compress excessive whitespace."""
        # Replace multiple spaces with single space
        text = re.sub(r' {2,}', ' ', text)
        
        # Replace tabs with spaces
        text = text.replace('\t', ' ')
        
        # Limit to max 2 consecutive newlines
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        return text.strip()
    
    # ========== Structured I/O Formatting ==========
    
    def _format_structured_io(
        self,
        data: Any,
        format_type: str = "json",
        include_schema: bool = False,
        schema: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Format data with structured serialization for LLM consumption.
        
        Args:
            data: Data to format
            format_type: 'json', 'xml', 'yaml', or 'markdown'
            include_schema: Whether to include schema in output
            schema: Optional schema definition
            
        Returns:
            Formatted output
        """
        if format_type == "json":
            formatted = json.dumps(data, indent=2)
            if include_schema and schema:
                formatted = f"Schema:\n{json.dumps(schema, indent=2)}\n\nData:\n{formatted}"
        
        elif format_type == "xml":
            formatted = self._dict_to_xml(data)
            if include_schema and schema:
                formatted = f"<!-- Schema: {json.dumps(schema)} -->\n{formatted}"
        
        elif format_type == "yaml":
            formatted = self._dict_to_yaml(data)
            if include_schema and schema:
                formatted = f"# Schema: {json.dumps(schema)}\n{formatted}"
        
        elif format_type == "markdown":
            formatted = self._dict_to_markdown(data)
        
        else:
            raise ValueError(f"Unknown format_type: {format_type}")
        
        return {
            "formatted_data": formatted,
            "format_type": format_type,
            "token_count": self._estimate_tokens(len(formatted)),
            "includes_schema": include_schema
        }
    
    def _dict_to_xml(self, data: Dict[str, Any], root_name: str = "data") -> str:
        """Convert dict to simple XML."""
        def to_xml(obj, name="item"):
            if isinstance(obj, dict):
                items = "".join([to_xml(v, k) for k, v in obj.items()])
                return f"<{name}>{items}</{name}>"
            elif isinstance(obj, list):
                items = "".join([to_xml(item, "item") for item in obj])
                return f"<{name}>{items}</{name}>"
            else:
                return f"<{name}>{obj}</{name}>"
        
        return to_xml(data, root_name)
    
    def _dict_to_yaml(self, data: Dict[str, Any], indent: int = 0) -> str:
        """Convert dict to simple YAML."""
        lines = []
        indent_str = "  " * indent
        
        if isinstance(data, dict):
            for key, value in data.items():
                if isinstance(value, (dict, list)):
                    lines.append(f"{indent_str}{key}:")
                    lines.append(self._dict_to_yaml(value, indent + 1))
                else:
                    lines.append(f"{indent_str}{key}: {value}")
        elif isinstance(data, list):
            for item in data:
                lines.append(f"{indent_str}- {item}")
        
        return "\n".join(lines)
    
    def _dict_to_markdown(self, data: Dict[str, Any], level: int = 1) -> str:
        """Convert dict to markdown format."""
        lines = []
        
        for key, value in data.items():
            header = "#" * level
            lines.append(f"{header} {key}\n")
            
            if isinstance(value, dict):
                lines.append(self._dict_to_markdown(value, level + 1))
            elif isinstance(value, list):
                for item in value:
                    lines.append(f"- {item}")
                lines.append("")
            else:
                lines.append(f"{value}\n")
        
        return "\n".join(lines)
    
    # ========== N-Shot Example Building ==========
    
    def _build_n_shot_examples(
        self,
        examples: List[Dict[str, Any]],
        n: Optional[int] = None,
        selection_strategy: str = "representative",
        include_full_pairs: bool = True
    ) -> Dict[str, Any]:
        """
        Build n-shot examples following best practices (n ≥ 5 recommended).
        
        Args:
            examples: Pool of example input-output pairs
            n: Number of examples to include (None = use all, min 5 recommended)
            selection_strategy: 'representative', 'diverse', or 'random'
            include_full_pairs: If False, only include outputs
            
        Returns:
            Formatted n-shot examples
        """
        # Ensure minimum of 5 examples if n not specified
        if n is None:
            n = max(5, len(examples))
        elif n < 5:
            n = min(5, len(examples))  # Use available if fewer than 5
        
        # Select examples based on strategy
        if selection_strategy == "representative":
            selected = self._select_representative_examples(examples, n)
        elif selection_strategy == "diverse":
            selected = self._select_diverse_examples(examples, n)
        else:  # random
            import random
            selected = random.sample(examples, min(n, len(examples)))
        
        # Format examples
        formatted_examples = []
        for idx, example in enumerate(selected, 1):
            if include_full_pairs:
                formatted = f"Example {idx}:\nInput: {example.get('input', '')}\nOutput: {example.get('output', '')}"
            else:
                # Output-only format
                formatted = f"Example {idx}:\n{example.get('output', '')}"
            
            formatted_examples.append(formatted)
        
        examples_text = "\n\n".join(formatted_examples)
        
        return {
            "n_shot_examples": examples_text,
            "n": len(selected),
            "selection_strategy": selection_strategy,
            "token_count": self._estimate_tokens(len(examples_text)),
            "includes_inputs": include_full_pairs
        }
    
    def _select_representative_examples(self, examples: List[Dict[str, Any]], n: int) -> List[Dict[str, Any]]:
        """Select examples that represent expected input distribution."""
        # Simple heuristic: spread across different lengths/types
        if len(examples) <= n:
            return examples
        
        # Sort by input length
        sorted_examples = sorted(examples, key=lambda e: len(str(e.get('input', ''))))
        
        # Select evenly distributed
        step = len(sorted_examples) / n
        selected = [sorted_examples[int(i * step)] for i in range(n)]
        
        return selected
    
    def _select_diverse_examples(self, examples: List[Dict[str, Any]], n: int) -> List[Dict[str, Any]]:
        """Select diverse examples (simple implementation)."""
        # Use length variance as diversity metric
        if len(examples) <= n:
            return examples
        
        selected = [examples[0]]  # Start with first
        
        while len(selected) < n:
            # Find example most different from selected
            max_diff = -1
            best_candidate = None
            
            for candidate in examples:
                if candidate in selected:
                    continue
                
                # Calculate difference from selected (simple length-based)
                avg_diff = sum(abs(len(str(candidate.get('input', ''))) - len(str(s.get('input', '')))) 
                              for s in selected) / len(selected)
                
                if avg_diff > max_diff:
                    max_diff = avg_diff
                    best_candidate = candidate
            
            if best_candidate:
                selected.append(best_candidate)
            else:
                break
        
        return selected
    
    # ========== Chain-of-Thought Scaffolding ==========
    
    def _build_cot_scaffold(
        self,
        task_description: str,
        steps: Optional[List[str]] = None,
        include_verification: bool = True
    ) -> Dict[str, Any]:
        """
        Build explicit chain-of-thought scaffolding.
        
        More specific than generic "Let's think step-by-step".
        Reduces hallucination rates significantly.
        
        Args:
            task_description: Description of the task
            steps: Explicit steps to follow (if None, generates generic scaffold)
            include_verification: Whether to add verification step
            
        Returns:
            CoT scaffold text
        """
        if steps is None:
            # Generic scaffold
            scaffold_steps = [
                "First, identify the key information from the input.",
                "Then, analyze what needs to be done based on the task requirements.",
                "Next, work through the solution step by step in a sketchpad.",
                "Finally, synthesize your analysis into the final answer."
            ]
        else:
            scaffold_steps = steps
        
        # Add verification step if requested
        if include_verification:
            scaffold_steps.append(
                "Then, check that your answer is factually consistent and complete."
            )
        
        # Build scaffold text
        scaffold = f"Task: {task_description}\n\n"
        scaffold += "Please follow these steps:\n\n"
        for idx, step in enumerate(scaffold_steps, 1):
            scaffold += f"{idx}. {step}\n"
        
        scaffold += "\nUse a sketchpad to show your work before providing the final answer."
        
        return {
            "cot_scaffold": scaffold,
            "step_count": len(scaffold_steps),
            "includes_verification": include_verification,
            "token_count": self._estimate_tokens(len(scaffold))
        }
    
    # ========== Resource Grounding ==========
    
    def _ground_with_resources(
        self,
        query: str,
        resources: List[Dict[str, Any]],
        max_resources: int = 5,
        require_citations: bool = True
    ) -> Dict[str, Any]:
        """
        Ground prompt with relevant resources (RAG-style).
        
        Args:
            query: User query
            resources: List of resource dicts with 'content', 'source' keys
            max_resources: Maximum resources to include
            require_citations: Whether to require citing sources
            
        Returns:
            Grounded prompt with resources
        """
        selected_resources = resources[:max_resources]
        
        # Build resource section
        resource_text = "Relevant Resources:\n\n"
        for idx, resource in enumerate(selected_resources, 1):
            source = resource.get('source', f'Resource {idx}')
            content = resource.get('content', '')
            resource_text += f"[{idx}] From {source}:\n{content}\n\n"
        
        # Build instruction
        instruction = f"Query: {query}\n\n"
        instruction += resource_text
        instruction += "\nInstructions:\n"
        instruction += "- Prioritize using the provided resources to answer the query\n"
        
        if require_citations:
            instruction += "- Cite your sources using [1], [2], etc.\n"
            instruction += "- If none of the resources are sufficient, explicitly state this\n"
        
        instruction += "- Ground your response in the provided information"
        
        return {
            "grounded_prompt": instruction,
            "resource_count": len(selected_resources),
            "requires_citations": require_citations,
            "token_count": self._estimate_tokens(len(instruction))
        }
    
    # ========== Utility Methods ==========
    
    def _estimate_tokens(self, char_count: int) -> int:
        """Estimate token count from character count."""
        return int(char_count / self.chars_per_token)
    
    def _trim_context(
        self,
        context: str,
        token_budget: int,
        strategy: str = "end"
    ) -> Dict[str, Any]:
        """
        Trim context to fit token budget.
        
        Args:
            context: Context to trim
            token_budget: Maximum tokens allowed
            strategy: 'end' (keep start), 'start' (keep end), or 'middle' (keep start+end)
            
        Returns:
            Trimmed context
        """
        max_chars = token_budget * self.chars_per_token
        
        if len(context) <= max_chars:
            return {
                "trimmed_context": context,
                "was_trimmed": False,
                "original_tokens": self._estimate_tokens(len(context)),
                "final_tokens": self._estimate_tokens(len(context))
            }
        
        if strategy == "end":
            trimmed = context[:max_chars] + "\n[... content trimmed ...]"
        elif strategy == "start":
            trimmed = "[... content trimmed ...]\n" + context[-max_chars:]
        else:  # middle
            half = max_chars // 2
            trimmed = context[:half] + "\n[... middle content trimmed ...]\n" + context[-half:]
        
        return {
            "trimmed_context": trimmed,
            "was_trimmed": True,
            "original_tokens": self._estimate_tokens(len(context)),
            "final_tokens": self._estimate_tokens(len(trimmed)),
            "trim_strategy": strategy
        }
