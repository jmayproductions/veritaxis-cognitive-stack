"""
Model Manager Module - LLM version control and structured output

Based on production patterns from "What We Learned from a Year of Building with LLMs":
- Model versioning and pinning (avoid "changing anything changes everything")
- Shadow pipeline for safe testing of new models
- Structured output generation (Postel's law: liberal input, conservative output)
- Model migration management (10% drop risk when switching versions)
- Smallest model selection (cost/latency optimization)
- Automated evals before/after migration

Key insights:
- Prompts often fail when migrating between models/versions
- Pin model versions in production (e.g., gpt-4-turbo-1106)
- Maintain shadow pipeline with latest models for testing
- Structured output (JSON/YAML) eases downstream integration
- Smaller models + techniques (CoT, n-shot) can match larger models
- Always run evals before/after model migration
- "Changing anything changes everything" in ML pipelines
"""

import json
import hashlib
from typing import Dict, List, Any, Optional, Callable, Tuple
from datetime import datetime
from enum import Enum

try:
    from core.intelligence.base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config: Optional[Dict[str, Any]] = None):
            self.config = config or {}


class OutputFormat(Enum):
    """Supported structured output formats"""
    JSON = "json"
    YAML = "yaml"
    XML = "xml"
    MARKDOWN = "markdown"
    PLAIN = "plain"


class ModelManagerModule(BaseModule):
    """
    Manage LLM model versions, migrations, and structured output
    
    Ensures safe model upgrades and consistent structured outputs
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.config = config or {}
        
        # Model registry
        self._models = {}  # model_id -> model_info
        self._pinned_versions = {}  # task_name -> model_version
        self._migration_history = []  # Track model changes
        
        # Shadow pipeline (test new models safely)
        self.shadow_enabled = self.config.get('shadow_enabled', True)
        self.shadow_traffic_pct = self.config.get('shadow_traffic_pct', 0.05)  # 5% of traffic
        
        # Model selection preferences
        self.prefer_smallest = self.config.get('prefer_smallest', True)
        self.latency_budget_ms = self.config.get('latency_budget_ms', 2000)
        self.cost_budget_per_call = self.config.get('cost_budget_per_call', 0.05)
        
        # Structured output configuration
        self.default_format = OutputFormat(self.config.get('default_format', 'json'))
        self.validate_output = self.config.get('validate_output', True)
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Return schema for model manager results"""
        return {
            "type": "object",
            "properties": {
                "model_id": {"type": "string"},
                "model_version": {"type": "string"},
                "output_format": {"type": "string"},
                "structured_output": {"type": "object"},
                "validation_passed": {"type": "boolean"},
                "migration_safe": {"type": "boolean"}
            }
        }
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute model management (required by BaseModule)
        
        Args:
            input_data: Dict with command and parameters
        
        Returns:
            Management result
        """
        command = input_data.get('command', 'select_model')
        
        if command == 'select_model':
            return self.select_model(
                input_data.get('task', ''),
                input_data.get('constraints', {})
            )
        elif command == 'migrate_model':
            return self.migrate_model(
                input_data.get('from_model', ''),
                input_data.get('to_model', ''),
                input_data.get('eval_func', None)
            )
        elif command == 'generate_structured':
            return self.generate_structured_output(
                input_data.get('raw_output', ''),
                input_data.get('schema', {}),
                input_data.get('format', 'json')
            )
        else:
            return {'error': f'Unknown command: {command}'}
    
    def register_model(self, 
                      model_id: str, 
                      model_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Register a model in the model registry
        
        Args:
            model_id: Unique model identifier (e.g., "gpt-4-turbo-1106")
            model_info: Model metadata (cost, latency, capabilities, size)
        
        Returns:
            Registration result
        """
        # Validate required fields
        required_fields = ['version', 'cost_per_1k_tokens', 'avg_latency_ms', 'capabilities']
        missing = [f for f in required_fields if f not in model_info]
        if missing:
            return {'registered': False, 'error': f'Missing fields: {missing}'}
        
        self._models[model_id] = {
            **model_info,
            'registered_at': datetime.now().isoformat(),
            'model_id': model_id
        }
        
        return {
            'registered': True,
            'model_id': model_id,
            'version': model_info['version']
        }
    
    def pin_model_version(self, task_name: str, model_id: str) -> Dict[str, Any]:
        """
        Pin a specific model version for a task
        
        Pattern: Pin model versions in production to avoid unexpected behavior changes
        Example: gpt-4-turbo-1106 instead of gpt-4-turbo (which auto-updates)
        
        Args:
            task_name: Task identifier
            model_id: Model to pin (must be registered)
        
        Returns:
            Pinning result
        """
        if model_id not in self._models:
            return {'pinned': False, 'error': f'Model {model_id} not registered'}
        
        old_model = self._pinned_versions.get(task_name)
        self._pinned_versions[task_name] = model_id
        
        # Log the change
        self._migration_history.append({
            'timestamp': datetime.now().isoformat(),
            'task': task_name,
            'from_model': old_model,
            'to_model': model_id,
            'action': 'pin'
        })
        
        return {
            'pinned': True,
            'task': task_name,
            'model_id': model_id,
            'previous_model': old_model
        }
    
    def get_pinned_model(self, task_name: str) -> Optional[str]:
        """Get pinned model for a task"""
        return self._pinned_versions.get(task_name)
    
    def select_model(self, 
                    task: str, 
                    constraints: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Select optimal model for task
        
        Pattern: Choose smallest model that gets job done (lower latency/cost)
        
        Args:
            task: Task description or name
            constraints: Budget constraints (max_latency_ms, max_cost, required_capabilities)
        
        Returns:
            Selected model info
        """
        constraints = constraints or {}
        
        # Check if task has pinned model
        pinned = self.get_pinned_model(task)
        if pinned:
            return {
                'selected': True,
                'model_id': pinned,
                'reason': 'pinned_version',
                'model_info': self._models.get(pinned, {})
            }
        
        # Filter models by constraints
        max_latency = constraints.get('max_latency_ms', self.latency_budget_ms)
        max_cost = constraints.get('max_cost', self.cost_budget_per_call)
        required_caps = set(constraints.get('required_capabilities', []))
        
        candidates = []
        for model_id, info in self._models.items():
            # Check latency
            if info['avg_latency_ms'] > max_latency:
                continue
            
            # Check cost (estimate for 1k tokens)
            if info['cost_per_1k_tokens'] > max_cost:
                continue
            
            # Check capabilities
            model_caps = set(info.get('capabilities', []))
            if required_caps and not required_caps.issubset(model_caps):
                continue
            
            candidates.append((model_id, info))
        
        if not candidates:
            return {
                'selected': False,
                'error': 'No models meet constraints',
                'constraints': constraints
            }
        
        # Select smallest model (prefer_smallest pattern)
        if self.prefer_smallest:
            # Sort by parameters (smaller first), then cost, then latency
            candidates.sort(key=lambda x: (
                x[1].get('parameters_millions', 1000000),
                x[1]['cost_per_1k_tokens'],
                x[1]['avg_latency_ms']
            ))
        else:
            # Sort by performance/quality (if available)
            candidates.sort(key=lambda x: x[1].get('quality_score', 0), reverse=True)
        
        selected_id, selected_info = candidates[0]
        
        return {
            'selected': True,
            'model_id': selected_id,
            'reason': 'smallest_capable' if self.prefer_smallest else 'highest_quality',
            'model_info': selected_info,
            'alternatives': len(candidates) - 1
        }
    
    def migrate_model(self,
                     from_model: str,
                     to_model: str,
                     eval_func: Optional[Callable] = None,
                     test_prompts: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Migrate from one model to another with safety checks
        
        Pattern: Migration can cause 10% performance drop - always run evals!
        Example: gpt-3.5-turbo-0301 -> gpt-3.5-turbo-1106 caused 10% drop
        
        Args:
            from_model: Current model ID
            to_model: Target model ID
            eval_func: Function to evaluate outputs (prompt -> score)
            test_prompts: Prompts to test with
        
        Returns:
            Migration report with safety assessment
        """
        if from_model not in self._models:
            return {'migration_safe': False, 'error': f'Model {from_model} not registered'}
        
        if to_model not in self._models:
            return {'migration_safe': False, 'error': f'Model {to_model} not registered'}
        
        migration_report = {
            'from_model': from_model,
            'to_model': to_model,
            'timestamp': datetime.now().isoformat(),
            'migration_safe': True,
            'warnings': []
        }
        
        # Compare model specs
        from_info = self._models[from_model]
        to_info = self._models[to_model]
        
        # Check for potential issues
        latency_change = to_info['avg_latency_ms'] - from_info['avg_latency_ms']
        cost_change = to_info['cost_per_1k_tokens'] - from_info['cost_per_1k_tokens']
        
        if latency_change > from_info['avg_latency_ms'] * 0.5:  # >50% increase
            migration_report['warnings'].append(
                f"Latency may increase by {latency_change:.0f}ms ({latency_change/from_info['avg_latency_ms']*100:.0f}%)"
            )
        
        if cost_change > from_info['cost_per_1k_tokens'] * 0.5:  # >50% increase
            migration_report['warnings'].append(
                f"Cost may increase by ${cost_change:.4f} per 1k tokens ({cost_change/from_info['cost_per_1k_tokens']*100:.0f}%)"
            )
        
        # Run evals if provided
        if eval_func and test_prompts:
            from_scores = []
            to_scores = []
            
            for prompt in test_prompts:
                # Simulate calling models (in real implementation, call actual models)
                from_score = eval_func(prompt, from_model)
                to_score = eval_func(prompt, to_model)
                
                from_scores.append(from_score)
                to_scores.append(to_score)
            
            avg_from = sum(from_scores) / len(from_scores)
            avg_to = sum(to_scores) / len(to_scores)
            performance_change = ((avg_to - avg_from) / avg_from) * 100
            
            migration_report['eval_results'] = {
                'from_avg_score': avg_from,
                'to_avg_score': avg_to,
                'performance_change_pct': round(performance_change, 2),
                'test_count': len(test_prompts)
            }
            
            # Check for significant performance drop (>5%)
            if performance_change < -5:
                migration_report['migration_safe'] = False
                migration_report['warnings'].append(
                    f"Performance dropped by {abs(performance_change):.1f}% - migration NOT recommended"
                )
            elif performance_change < 0:
                migration_report['warnings'].append(
                    f"Minor performance drop of {abs(performance_change):.1f}% detected"
                )
        else:
            migration_report['warnings'].append(
                "No evals provided - unable to verify performance parity"
            )
        
        # Log migration
        self._migration_history.append(migration_report)
        
        return migration_report
    
    def create_shadow_pipeline(self, 
                               production_model: str, 
                               shadow_model: str) -> Dict[str, Any]:
        """
        Set up shadow pipeline to test new models safely
        
        Pattern: Mirror production with latest model, validate before promoting
        
        Args:
            production_model: Current production model
            shadow_model: New model to test in shadow
        
        Returns:
            Shadow pipeline configuration
        """
        if not self.shadow_enabled:
            return {'created': False, 'reason': 'shadow pipelines disabled'}
        
        shadow_config = {
            'production_model': production_model,
            'shadow_model': shadow_model,
            'traffic_pct': self.shadow_traffic_pct,
            'created_at': datetime.now().isoformat(),
            'status': 'active'
        }
        
        return {
            'created': True,
            'shadow_config': shadow_config,
            'instructions': [
                f"Route {self.shadow_traffic_pct*100}% of traffic to shadow",
                "Compare outputs and metrics between production and shadow",
                "Validate quality and performance before promoting shadow to production"
            ]
        }
    
    def generate_structured_output(self,
                                   raw_output: str,
                                   schema: Dict[str, Any],
                                   output_format: str = "json") -> Dict[str, Any]:
        """
        Generate structured output from LLM response
        
        Pattern: Postel's Law - liberal input (natural language), conservative output (typed structures)
        
        Used by: Rechat (widgets), Boba (product ideas), LinkedIn (YAML for skill selection)
        
        Args:
            raw_output: Raw LLM text response
            schema: Expected output schema
            output_format: Target format (json, yaml, xml, markdown)
        
        Returns:
            Structured output with validation
        """
        format_enum = OutputFormat(output_format.lower())
        
        result = {
            'format': output_format,
            'validation_passed': False,
            'structured_output': None,
            'errors': []
        }
        
        try:
            # Parse based on format
            if format_enum == OutputFormat.JSON:
                structured = self._parse_json(raw_output, schema)
            elif format_enum == OutputFormat.YAML:
                structured = self._parse_yaml(raw_output, schema)
            elif format_enum == OutputFormat.XML:
                structured = self._parse_xml(raw_output, schema)
            elif format_enum == OutputFormat.MARKDOWN:
                structured = self._parse_markdown(raw_output, schema)
            else:
                structured = {'raw': raw_output}
            
            result['structured_output'] = structured
            
            # Validate against schema
            if self.validate_output:
                validation = self._validate_schema(structured, schema)
                result['validation_passed'] = validation['passed']
                result['errors'] = validation.get('errors', [])
            else:
                result['validation_passed'] = True
        
        except Exception as e:
            result['errors'].append(f'Parsing failed: {str(e)}')
        
        return result
    
    def _parse_json(self, text: str, schema: Dict[str, Any]) -> Dict[str, Any]:
        """Extract JSON from text"""
        # Try to find JSON in text
        import re
        
        # Look for JSON object
        json_match = re.search(r'\{.*\}', text, re.DOTALL)
        if json_match:
            return json.loads(json_match.group(0))
        
        # If no JSON found, try parsing entire text
        return json.loads(text)
    
    def _parse_yaml(self, text: str, schema: Dict[str, Any]) -> Dict[str, Any]:
        """Extract YAML from text (simplified)"""
        # In production, use PyYAML
        # For demo, convert simple key:value format
        result = {}
        for line in text.split('\n'):
            if ':' in line:
                key, value = line.split(':', 1)
                result[key.strip()] = value.strip()
        return result
    
    def _parse_xml(self, text: str, schema: Dict[str, Any]) -> Dict[str, Any]:
        """Extract XML from text (simplified)"""
        # In production, use xml.etree or lxml
        import re
        result = {}
        
        # Simple tag extraction
        tags = re.findall(r'<(\w+)>(.*?)</\1>', text)
        for tag, value in tags:
            result[tag] = value
        
        return result
    
    def _parse_markdown(self, text: str, schema: Dict[str, Any]) -> Dict[str, Any]:
        """Extract structured data from markdown"""
        result = {'sections': []}
        current_section = None
        
        for line in text.split('\n'):
            if line.startswith('#'):
                # New section
                level = len(line) - len(line.lstrip('#'))
                title = line.lstrip('#').strip()
                current_section = {'level': level, 'title': title, 'content': []}
                result['sections'].append(current_section)
            elif current_section is not None:
                current_section['content'].append(line)
        
        return result
    
    def _validate_schema(self, data: Dict[str, Any], schema: Dict[str, Any]) -> Dict[str, Any]:
        """Validate data against schema"""
        errors = []
        
        # Check required fields
        required = schema.get('required', [])
        for field in required:
            if field not in data:
                errors.append(f"Missing required field: {field}")
        
        # Check field types
        properties = schema.get('properties', {})
        for field, field_schema in properties.items():
            if field in data:
                expected_type = field_schema.get('type')
                actual_value = data[field]
                
                # Simple type checking
                type_map = {
                    'string': str,
                    'number': (int, float),
                    'integer': int,
                    'boolean': bool,
                    'array': list,
                    'object': dict
                }
                
                expected_python_type = type_map.get(expected_type)
                if expected_python_type and not isinstance(actual_value, expected_python_type):
                    errors.append(
                        f"Field {field} has type {type(actual_value).__name__}, expected {expected_type}"
                    )
        
        return {
            'passed': len(errors) == 0,
            'errors': errors
        }
    
    def get_migration_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent model migration history"""
        return self._migration_history[-limit:]
