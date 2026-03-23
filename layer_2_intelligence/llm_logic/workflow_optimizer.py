"""
Workflow Optimization Module - Efficient LLM pipeline design

Based on production patterns from "What We Learned from a Year of Building with LLMs":
- Prompt decomposition (avoid "God Prompts")
- Context optimization (Michaelangelo approach - chisel away excess)
- Caching strategies (reduce redundant API calls)
- Development-production skew detection
- Workflow splitting for focused evaluation
- Experimental iteration patterns

Key insights:
- Single 2000-token "God Prompt" performs worse than split workflow
- Context redundancy, contradictions, and poor formatting are common
- Prompt decomposition enables individual component evaluation
- Structure matters: bag-of-docs isn't helpful for humans or LLMs
- Experimentation is cheap now - try multiple approaches
- Regular "vibe checks" on outputs are essential
"""

import hashlib
import json
import re
from typing import Dict, List, Any, Optional, Tuple, Callable
from datetime import datetime, timedelta

try:
    from core.intelligence.base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config: Optional[Dict[str, Any]] = None):
            self.config = config or {}


class WorkflowOptimizerModule(BaseModule):
    """
    Optimize LLM workflows through decomposition, caching, and context management
    
    Transforms monolithic prompts into efficient multi-step pipelines
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.config = config or {}
        
        # Cache configuration
        self.cache_enabled = self.config.get('cache_enabled', True)
        self.cache_ttl_seconds = self.config.get('cache_ttl_seconds', 3600)
        self.cache_max_size = self.config.get('cache_max_size', 1000)
        self._cache = {}  # Simple in-memory cache: {prompt_hash: (result, timestamp)}
        
        # Decomposition settings
        self.max_prompt_tokens = self.config.get('max_prompt_tokens', 500)
        self.enable_auto_decomposition = self.config.get('enable_auto_decomposition', True)
        
        # Context optimization
        self.remove_redundancy = self.config.get('remove_redundancy', True)
        self.optimize_structure = self.config.get('optimize_structure', True)
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Return schema for workflow optimization results"""
        return {
            "type": "object",
            "properties": {
                "original_complexity": {"type": "number"},
                "optimized_complexity": {"type": "number"},
                "steps": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "step_id": {"type": "string"},
                            "prompt": {"type": "string"},
                            "dependencies": {"type": "array"},
                            "cacheable": {"type": "boolean"},
                            "estimated_tokens": {"type": "number"}
                        }
                    }
                },
                "cache_hits": {"type": "number"},
                "total_calls": {"type": "number"},
                "optimization_notes": {"type": "array"}
            }
        }
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute workflow optimization (required by BaseModule)
        
        Args:
            input_data: Dict with 'prompt' or 'workflow' to optimize
        
        Returns:
            Optimized workflow configuration
        """
        if 'workflow' in input_data:
            return self.optimize_workflow(input_data['workflow'])
        elif 'prompt' in input_data:
            return self.decompose_prompt(input_data['prompt'])
        else:
            return {'error': 'Must provide either "prompt" or "workflow" in input_data'}
    
    def decompose_prompt(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Decompose a complex "God Prompt" into focused sub-prompts
        
        Pattern: Instead of single 2000-token prompt that handles everything,
        break into multiple simple, focused prompts that can be:
        - Evaluated individually
        - Cached independently
        - Iterated on separately
        
        Example transformation:
        God Prompt: "Summarize meeting, extract action items, identify decisions, assign owners..."
        Decomposed:
        1. Extract structured data (decisions, action items, owners)
        2. Validate extracted data against transcript
        3. Generate summary from structured data
        """
        context = context or {}
        
        # Estimate complexity (simple heuristic: tokens + instructions count)
        estimated_tokens = len(prompt) // 4
        instruction_count = len(re.findall(r'\n\d+\.|\n-|\*', prompt))
        complexity = estimated_tokens + (instruction_count * 50)
        
        steps = []
        optimization_notes = []
        
        # Check if decomposition is needed
        if estimated_tokens < self.max_prompt_tokens and instruction_count < 5:
            optimization_notes.append("Prompt is already simple, no decomposition needed")
            steps.append({
                'step_id': 'single_step',
                'prompt': prompt,
                'dependencies': [],
                'cacheable': True,
                'estimated_tokens': estimated_tokens
            })
        else:
            # Automatic decomposition heuristics
            optimization_notes.append(f"God Prompt detected: {estimated_tokens} tokens, {instruction_count} instructions")
            
            # Strategy 1: Split by explicit steps (numbered lists, etc.)
            if re.search(r'\n\d+\.', prompt):
                steps = self._decompose_by_steps(prompt)
                optimization_notes.append("Decomposed by numbered steps")
            
            # Strategy 2: Split by task types (extract, validate, generate)
            elif 'extract' in prompt.lower() and 'summarize' in prompt.lower():
                steps = self._decompose_by_task_type(prompt)
                optimization_notes.append("Decomposed by task types (extract, validate, generate)")
            
            # Strategy 3: Split by sections
            else:
                steps = self._decompose_by_sections(prompt)
                optimization_notes.append("Decomposed by sections")
        
        return {
            'original_complexity': complexity,
            'optimized_complexity': sum(s['estimated_tokens'] for s in steps),
            'steps': steps,
            'cache_hits': 0,
            'total_calls': len(steps),
            'optimization_notes': optimization_notes
        }
    
    def _decompose_by_steps(self, prompt: str) -> List[Dict[str, Any]]:
        """Split prompt by numbered steps"""
        # Find numbered sections
        parts = re.split(r'\n(\d+\.)', prompt)
        steps = []
        
        # Reconstruct steps
        for i in range(1, len(parts), 2):
            if i + 1 < len(parts):
                step_text = parts[i] + parts[i + 1]
                steps.append({
                    'step_id': f'step_{i//2 + 1}',
                    'prompt': step_text.strip(),
                    'dependencies': [f'step_{i//2}'] if i > 1 else [],
                    'cacheable': True,
                    'estimated_tokens': len(step_text) // 4
                })
        
        return steps if steps else [{'step_id': 'step_1', 'prompt': prompt, 'dependencies': [], 'cacheable': True, 'estimated_tokens': len(prompt) // 4}]
    
    def _decompose_by_task_type(self, prompt: str) -> List[Dict[str, Any]]:
        """Split by extract -> validate -> generate pattern"""
        steps = []
        
        # Step 1: Extract structured data
        extract_prompt = "Extract key information into structured format:\n"
        extract_prompt += re.search(r'extract[^\n]*', prompt, re.IGNORECASE).group(0) if re.search(r'extract[^\n]*', prompt, re.IGNORECASE) else "Extract relevant data."
        steps.append({
            'step_id': 'extract',
            'prompt': extract_prompt,
            'dependencies': [],
            'cacheable': True,
            'estimated_tokens': len(extract_prompt) // 4
        })
        
        # Step 2: Validate extracted data
        validate_prompt = "Verify extracted data is consistent with source material."
        steps.append({
            'step_id': 'validate',
            'prompt': validate_prompt,
            'dependencies': ['extract'],
            'cacheable': False,  # Validation depends on extract output
            'estimated_tokens': len(validate_prompt) // 4
        })
        
        # Step 3: Generate final output
        generate_prompt = "Generate final output from validated structured data."
        steps.append({
            'step_id': 'generate',
            'prompt': generate_prompt,
            'dependencies': ['validate'],
            'cacheable': True,
            'estimated_tokens': len(generate_prompt) // 4
        })
        
        return steps
    
    def _decompose_by_sections(self, prompt: str) -> List[Dict[str, Any]]:
        """Split by paragraph/section breaks"""
        sections = [s.strip() for s in prompt.split('\n\n') if s.strip()]
        steps = []
        
        for i, section in enumerate(sections):
            steps.append({
                'step_id': f'section_{i+1}',
                'prompt': section,
                'dependencies': [f'section_{i}'] if i > 0 else [],
                'cacheable': True,
                'estimated_tokens': len(section) // 4
            })
        
        return steps
    
    def optimize_workflow(self, workflow: Dict[str, Any]) -> Dict[str, Any]:
        """
        Optimize existing workflow for caching and efficiency
        
        Args:
            workflow: Dict with 'steps', each step having 'id', 'prompt', 'dependencies'
        
        Returns:
            Optimized workflow with caching recommendations
        """
        steps = workflow.get('steps', [])
        optimized_steps = []
        optimization_notes = []
        
        for step in steps:
            optimized_step = dict(step)
            
            # Identify cacheable steps (no dependencies on dynamic data)
            if not step.get('dependencies') or step.get('static_context', False):
                optimized_step['cacheable'] = True
                optimization_notes.append(f"Step {step['id']}: Cacheable (no dynamic dependencies)")
            else:
                optimized_step['cacheable'] = False
            
            # Optimize prompt context (Michaelangelo approach)
            if 'prompt' in step:
                original_prompt = step['prompt']
                optimized_prompt = self._optimize_context(original_prompt)
                optimized_step['prompt'] = optimized_prompt
                
                original_tokens = len(original_prompt) // 4
                optimized_tokens = len(optimized_prompt) // 4
                if optimized_tokens < original_tokens:
                    savings = original_tokens - optimized_tokens
                    optimization_notes.append(f"Step {step['id']}: Reduced {savings} tokens via context optimization")
            
            optimized_steps.append(optimized_step)
        
        return {
            'original_complexity': sum(len(s.get('prompt', '')) // 4 for s in steps),
            'optimized_complexity': sum(len(s.get('prompt', '')) // 4 for s in optimized_steps),
            'steps': optimized_steps,
            'cache_hits': 0,
            'total_calls': len(optimized_steps),
            'optimization_notes': optimization_notes
        }
    
    def _optimize_context(self, context: str) -> str:
        """
        Michaelangelo approach: Chisel away superfluous material
        
        Removes:
        - Redundant sentences
        - Self-contradictory language
        - Poor formatting (excessive whitespace)
        - Bag-of-docs without structure
        """
        optimized = context
        
        if self.remove_redundancy:
            # Remove redundant sentences
            sentences = [s.strip() for s in optimized.split('.') if s.strip()]
            seen = set()
            unique_sentences = []
            for s in sentences:
                # Normalize for comparison
                normalized = re.sub(r'\s+', ' ', s.lower())
                if normalized not in seen:
                    seen.add(normalized)
                    unique_sentences.append(s)
            optimized = '. '.join(unique_sentences)
            if unique_sentences:
                optimized += '.'
        
        if self.optimize_structure:
            # Fix poor formatting
            optimized = re.sub(r'\n\n+', '\n\n', optimized)  # Multiple blank lines -> single
            optimized = re.sub(r'  +', ' ', optimized)  # Multiple spaces -> single
            optimized = optimized.strip()
            
            # Add structure markers if missing (for bag-of-docs)
            if optimized.count('\n') > 5 and not re.search(r'\n#|\n\d+\.|\n-', optimized):
                # Appears to be bag-of-docs without structure
                paragraphs = [p.strip() for p in optimized.split('\n\n') if p.strip()]
                optimized = '\n\n'.join(f"Document {i+1}:\n{p}" for i, p in enumerate(paragraphs))
        
        return optimized
    
    def cache_result(self, prompt: str, result: Any, ttl_seconds: Optional[int] = None) -> str:
        """
        Cache LLM result for reuse
        
        Args:
            prompt: The prompt used (cache key)
            result: The LLM result to cache
            ttl_seconds: Time to live in seconds (default: config value)
        
        Returns:
            Cache key (hash of prompt)
        """
        if not self.cache_enabled:
            return ""
        
        # Generate cache key
        cache_key = hashlib.md5(prompt.encode()).hexdigest()
        
        # Store with timestamp
        ttl = ttl_seconds or self.cache_ttl_seconds
        expiry = datetime.now() + timedelta(seconds=ttl)
        
        self._cache[cache_key] = {
            'result': result,
            'expiry': expiry,
            'prompt': prompt[:100]  # Store prefix for debugging
        }
        
        # Evict old entries if cache is full
        if len(self._cache) > self.cache_max_size:
            self._evict_oldest()
        
        return cache_key
    
    def get_cached_result(self, prompt: str) -> Optional[Any]:
        """
        Retrieve cached result if available and not expired
        
        Args:
            prompt: The prompt to look up
        
        Returns:
            Cached result or None
        """
        if not self.cache_enabled:
            return None
        
        cache_key = hashlib.md5(prompt.encode()).hexdigest()
        
        if cache_key in self._cache:
            entry = self._cache[cache_key]
            
            # Check expiry
            if datetime.now() < entry['expiry']:
                return entry['result']
            else:
                # Expired, remove from cache
                del self._cache[cache_key]
        
        return None
    
    def _evict_oldest(self):
        """Evict oldest cache entries when cache is full"""
        # Sort by expiry time
        sorted_entries = sorted(self._cache.items(), key=lambda x: x[1]['expiry'])
        
        # Remove oldest 20%
        evict_count = max(1, len(self._cache) // 5)
        for key, _ in sorted_entries[:evict_count]:
            del self._cache[key]
    
    def clear_cache(self):
        """Clear all cached results"""
        self._cache.clear()
    
    def detect_skew(self, dev_samples: List[str], prod_samples: List[str]) -> Dict[str, Any]:
        """
        Detect development-production skew
        
        Checks for:
        - Structural skew (formatting, casing, typos)
        - Content skew (semantic differences)
        
        Args:
            dev_samples: Samples from development/testing
            prod_samples: Samples from production
        
        Returns:
            Skew analysis with metrics
        """
        skew_report = {
            'structural_skew': {},
            'content_skew': {},
            'recommendations': []
        }
        
        # Structural skew: length distribution
        dev_lengths = [len(s) for s in dev_samples]
        prod_lengths = [len(s) for s in prod_samples]
        
        dev_avg_length = sum(dev_lengths) / len(dev_lengths) if dev_lengths else 0
        prod_avg_length = sum(prod_lengths) / len(prod_lengths) if prod_lengths else 0
        length_diff_pct = abs(dev_avg_length - prod_avg_length) / max(dev_avg_length, 1) * 100
        
        skew_report['structural_skew']['length_difference_pct'] = round(length_diff_pct, 2)
        
        if length_diff_pct > 20:
            skew_report['recommendations'].append(
                f"Significant length skew: dev avg {dev_avg_length:.0f}, prod avg {prod_avg_length:.0f}"
            )
        
        # Structural skew: formatting patterns
        dev_json_ratio = sum(1 for s in dev_samples if s.strip().startswith('{')) / len(dev_samples)
        prod_json_ratio = sum(1 for s in prod_samples if s.strip().startswith('{')) / len(prod_samples)
        
        skew_report['structural_skew']['json_format_diff'] = round(abs(dev_json_ratio - prod_json_ratio), 2)
        
        # Structural skew: typo/error patterns
        dev_typo_ratio = sum(1 for s in dev_samples if re.search(r'\s{2,}|\?\?', s)) / len(dev_samples)
        prod_typo_ratio = sum(1 for s in prod_samples if re.search(r'\s{2,}|\?\?', s)) / len(prod_samples)
        
        skew_report['structural_skew']['error_pattern_diff'] = round(abs(dev_typo_ratio - prod_typo_ratio), 2)
        
        if prod_typo_ratio > 0.1 and dev_typo_ratio < 0.05:
            skew_report['recommendations'].append(
                "Production has typos/errors that dev samples don't reflect. Add realistic errors to dev set."
            )
        
        # Content skew: vocabulary overlap (simple heuristic)
        dev_words = set()
        for sample in dev_samples:
            dev_words.update(re.findall(r'\b\w+\b', sample.lower()))
        
        prod_words = set()
        for sample in prod_samples:
            prod_words.update(re.findall(r'\b\w+\b', sample.lower()))
        
        overlap = len(dev_words & prod_words)
        total = len(dev_words | prod_words)
        vocabulary_overlap = overlap / total if total > 0 else 0
        
        skew_report['content_skew']['vocabulary_overlap'] = round(vocabulary_overlap, 2)
        
        if vocabulary_overlap < 0.5:
            skew_report['recommendations'].append(
                f"Low vocabulary overlap ({vocabulary_overlap:.2%}). Dev and prod may cover different topics."
            )
        
        return skew_report
    
    def run_vibe_check(self, outputs: List[str], criteria: Optional[Dict[str, Callable]] = None) -> Dict[str, Any]:
        """
        Qualitative assessment of outputs ("vibe check")
        
        Regular reviews of model outputs ensure alignment with expectations
        
        Args:
            outputs: Recent LLM outputs to review
            criteria: Optional dict of check_name -> check_function(output) -> bool
        
        Returns:
            Vibe check results
        """
        results = {
            'total_outputs': len(outputs),
            'checks_passed': 0,
            'checks_failed': 0,
            'issues': []
        }
        
        # Default criteria if none provided
        if not criteria:
            criteria = {
                'reasonable_length': lambda o: 10 < len(o) < 5000,
                'no_repetition': lambda o: not re.search(r'(.{20,})\1{2,}', o),
                'complete_sentences': lambda o: o.strip()[-1] in '.!?' if o.strip() else False,
                'no_placeholder_text': lambda o: not re.search(r'TODO|FIXME|XXX|\[.*\]', o, re.IGNORECASE)
            }
        
        for i, output in enumerate(outputs):
            for check_name, check_func in criteria.items():
                try:
                    if check_func(output):
                        results['checks_passed'] += 1
                    else:
                        results['checks_failed'] += 1
                        results['issues'].append({
                            'output_index': i,
                            'check': check_name,
                            'output_preview': output[:100]
                        })
                except Exception as e:
                    results['issues'].append({
                        'output_index': i,
                        'check': check_name,
                        'error': str(e)
                    })
        
        # Calculate pass rate
        total_checks = results['checks_passed'] + results['checks_failed']
        results['pass_rate'] = results['checks_passed'] / total_checks if total_checks > 0 else 0
        
        return results
