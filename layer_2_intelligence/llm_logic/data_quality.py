"""
Data Quality & Observability Module - Production data monitoring

Based on production patterns from "What We Learned from a Year of Building with LLMs":
- Development-prod skew detection (structural & content-based)
- Daily vibe checks (genchi genbutsu: "real things, real places")
- Input/output logging for all LLM calls
- Criteria drift detection (developers' standards evolve)
- Structural skew: formatting, casing, typos, sentence fragments
- Content/semantic skew: topic drift via embeddings
- Nondeterministic skew checks (run multiple times)
- Immediate assertion writing when new issues spotted
- Focus on process over tools (avoid accidental complexity)

Key insights:
- Quality of input data constrains ML performance
- Authors spend HOURS PER WEEK reviewing input/output samples
- Dev-prod skew similar to train-serve skew in traditional ML
- LLMs sensitive to structural changes (JSON format, casing, typos)
- Clustering embeddings detects semantic drift (new topics)
- Holdout data must reflect production (include typos if prod has them)
- Vibe checks → code assertions (operationalize observations)
- Criteria drift is real: "good" and "bad" definitions evolve
- Log everything, review daily samples, write evals immediately
"""

import json
import hashlib
from typing import Dict, List, Any, Optional, Tuple, Set, Callable
from datetime import datetime, timedelta
from collections import defaultdict, Counter
from enum import Enum

try:
    from core.intelligence.base_module import BaseModule
except ImportError:
    try:
        from ..base_module import BaseModule
    except ImportError:
        class BaseModule:
            """Fallback BaseModule"""
            pass


class SkewType(Enum):
    """Types of data skew"""
    STRUCTURAL = "structural"  # Format, casing, typos
    CONTENT = "content"  # Semantic/topic drift
    LENGTH = "length"  # Input/output length changes
    FORMAT = "format"  # JSON/XML/Markdown changes


class DataSource(Enum):
    """Data source type"""
    DEVELOPMENT = "development"
    PRODUCTION = "production"
    HOLDOUT = "holdout"


class DataQualityModule(BaseModule):
    """
    Data quality and observability for LLM systems
    
    Implements production-grade data monitoring and skew detection
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.config = config or {}
        
        # Data storage
        self._input_output_logs = []  # All I/O pairs
        self._daily_samples = {}  # Date -> sample pairs
        self._skew_measurements = []  # Historical skew measurements
        self._criteria_history = {}  # Track evolving criteria
        
        # Configuration
        self.daily_sample_size = self.config.get('daily_sample_size', 100)
        self.skew_threshold = self.config.get('skew_threshold', 0.15)  # 15%
        self.semantic_drift_threshold = self.config.get('semantic_drift_threshold', 0.20)
        self.nondeterministic_runs = self.config.get('nondeterministic_runs', 3)
        
        # Metrics
        self._metrics = {
            'total_logs': 0,
            'daily_reviews': 0,
            'structural_skew_detected': 0,
            'semantic_skew_detected': 0,
            'assertions_written': 0,
            'criteria_updates': 0
        }
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Return schema for data quality results"""
        return {
            "type": "object",
            "properties": {
                "skew_detected": {"type": "boolean"},
                "skew_type": {"type": "string"},
                "skew_magnitude": {"type": "number"},
                "recommendation": {"type": "string"}
            }
        }
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute data quality check (required by BaseModule)
        
        Args:
            input_data: Dict with command and parameters
        
        Returns:
            Quality check result
        """
        command = input_data.get('command', 'log_io')
        
        if command == 'log_io':
            return self.log_input_output(
                input_data.get('input', ''),
                input_data.get('output', ''),
                input_data.get('source', 'production')
            )
        elif command == 'detect_skew':
            return self.detect_skew(
                input_data.get('dev_samples', []),
                input_data.get('prod_samples', [])
            )
        elif command == 'daily_vibe_check':
            return self.daily_vibe_check(
                input_data.get('date', datetime.now().date().isoformat())
            )
        else:
            return {'error': f'Unknown command: {command}'}
    
    def log_input_output(self,
                        input_text: str,
                        output_text: str,
                        source: str = "production",
                        metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Log LLM input-output pair
        
        Pattern: Genchi genbutsu - "real things, real places"
        
        Args:
            input_text: Input to LLM
            output_text: Output from LLM
            source: Data source (development/production/holdout)
            metadata: Optional metadata
        
        Returns:
            Log confirmation
        """
        log_entry = {
            'log_id': hashlib.md5(
                f"{input_text}{output_text}{datetime.now().timestamp()}".encode()
            ).hexdigest()[:16],
            'timestamp': datetime.now().isoformat(),
            'source': source,
            'input': input_text,
            'output': output_text,
            'input_length': len(input_text),
            'output_length': len(output_text),
            'input_hash': hashlib.md5(input_text.encode()).hexdigest()[:8],
            'output_hash': hashlib.md5(output_text.encode()).hexdigest()[:8],
            'metadata': metadata or {}
        }
        
        # Extract structural features
        log_entry['structural_features'] = self._extract_structural_features(
            input_text, output_text
        )
        
        self._input_output_logs.append(log_entry)
        self._metrics['total_logs'] += 1
        
        # Add to daily sample
        date_key = datetime.now().date().isoformat()
        if date_key not in self._daily_samples:
            self._daily_samples[date_key] = []
        self._daily_samples[date_key].append(log_entry)
        
        return {
            'logged': True,
            'log_id': log_entry['log_id'],
            'source': source,
            'total_logs': self._metrics['total_logs']
        }
    
    def _extract_structural_features(self, input_text: str, output_text: str) -> Dict[str, Any]:
        """Extract structural features for skew detection"""
        return {
            'input_is_json': self._is_json(input_text),
            'output_is_json': self._is_json(output_text),
            'input_is_xml': '<' in input_text and '>' in input_text,
            'output_is_xml': '<' in output_text and '>' in output_text,
            'input_has_typos': self._has_typos(input_text),
            'output_has_typos': self._has_typos(output_text),
            'input_casing': self._detect_casing(input_text),
            'output_casing': self._detect_casing(output_text),
            'input_fragments': not input_text.strip().endswith(('.', '!', '?')) if input_text else False,
            'output_fragments': not output_text.strip().endswith(('.', '!', '?')) if output_text else False
        }
    
    def _is_json(self, text: str) -> bool:
        """Check if text is JSON"""
        try:
            json.loads(text)
            return True
        except:
            return False
    
    def _has_typos(self, text: str) -> bool:
        """Detect potential typos (simplified)"""
        # Look for common patterns: repeated chars, missing spaces
        indicators = [
            '  ',  # Double spaces
            '..',  # Repeated punctuation
            '??',
            '!!',
        ]
        return any(indicator in text for indicator in indicators)
    
    def _detect_casing(self, text: str) -> str:
        """Detect text casing style"""
        if not text:
            return 'empty'
        if text.isupper():
            return 'upper'
        if text.islower():
            return 'lower'
        if text[0].isupper():
            return 'sentence_case'
        return 'mixed'
    
    def detect_skew(self,
                   dev_samples: List[Dict[str, str]],
                   prod_samples: List[Dict[str, str]]) -> Dict[str, Any]:
        """
        Detect development-production skew
        
        Pattern: Similar to train-serve skew in traditional ML
        
        Args:
            dev_samples: Development/test samples
            prod_samples: Production samples
        
        Returns:
            Skew analysis
        """
        skew_results = {
            'structural_skew': self._detect_structural_skew(dev_samples, prod_samples),
            'length_skew': self._detect_length_skew(dev_samples, prod_samples),
            'format_skew': self._detect_format_skew(dev_samples, prod_samples),
            'content_skew': self._detect_content_skew(dev_samples, prod_samples)
        }
        
        # Determine overall skew
        max_skew = max([
            skew_results['structural_skew']['magnitude'],
            skew_results['length_skew']['magnitude'],
            skew_results['format_skew']['magnitude'],
            skew_results['content_skew']['magnitude']
        ])
        
        skew_detected = max_skew > self.skew_threshold
        
        if skew_detected:
            self._metrics['structural_skew_detected'] += 1
        
        # Store measurement
        measurement = {
            'timestamp': datetime.now().isoformat(),
            'max_skew': max_skew,
            'skew_detected': skew_detected,
            'details': skew_results
        }
        self._skew_measurements.append(measurement)
        
        return {
            'skew_detected': skew_detected,
            'max_skew': max_skew,
            'threshold': self.skew_threshold,
            'skew_breakdown': skew_results,
            'recommendation': self._generate_skew_recommendation(skew_results)
        }
    
    def _detect_structural_skew(self,
                               dev_samples: List[Dict[str, str]],
                               prod_samples: List[Dict[str, str]]) -> Dict[str, Any]:
        """Detect structural differences (formatting, casing, typos)"""
        dev_features = [self._extract_structural_features(s.get('input', ''), s.get('output', '')) 
                       for s in dev_samples]
        prod_features = [self._extract_structural_features(s.get('input', ''), s.get('output', '')) 
                        for s in prod_samples]
        
        # Compare feature distributions
        differences = []
        
        for feature in ['input_is_json', 'input_has_typos', 'input_fragments']:
            dev_rate = sum(1 for f in dev_features if f.get(feature, False)) / max(len(dev_features), 1)
            prod_rate = sum(1 for f in prod_features if f.get(feature, False)) / max(len(prod_features), 1)
            diff = abs(dev_rate - prod_rate)
            if diff > 0:
                differences.append({
                    'feature': feature,
                    'dev_rate': dev_rate,
                    'prod_rate': prod_rate,
                    'difference': diff
                })
        
        max_diff = max([d['difference'] for d in differences]) if differences else 0.0
        
        return {
            'magnitude': max_diff,
            'differences': differences,
            'note': 'Structural skew includes format, casing, typos, fragments'
        }
    
    def _detect_length_skew(self,
                           dev_samples: List[Dict[str, str]],
                           prod_samples: List[Dict[str, str]]) -> Dict[str, Any]:
        """Detect length distribution skew"""
        dev_lengths = [len(s.get('input', '')) for s in dev_samples]
        prod_lengths = [len(s.get('input', '')) for s in prod_samples]
        
        dev_avg = sum(dev_lengths) / max(len(dev_lengths), 1)
        prod_avg = sum(prod_lengths) / max(len(prod_lengths), 1)
        
        magnitude = abs(dev_avg - prod_avg) / max(dev_avg, 1) if dev_avg > 0 else 0.0
        
        return {
            'magnitude': magnitude,
            'dev_avg_length': dev_avg,
            'prod_avg_length': prod_avg,
            'note': 'Length skew indicates input distribution changes'
        }
    
    def _detect_format_skew(self,
                           dev_samples: List[Dict[str, str]],
                           prod_samples: List[Dict[str, str]]) -> Dict[str, Any]:
        """Detect format distribution skew (JSON/XML/text)"""
        dev_formats = Counter([self._detect_format(s.get('input', '')) for s in dev_samples])
        prod_formats = Counter([self._detect_format(s.get('input', '')) for s in prod_samples])
        
        # Compare distributions
        all_formats = set(dev_formats.keys()) | set(prod_formats.keys())
        max_diff = 0.0
        
        for fmt in all_formats:
            dev_rate = dev_formats.get(fmt, 0) / max(len(dev_samples), 1)
            prod_rate = prod_formats.get(fmt, 0) / max(len(prod_samples), 1)
            diff = abs(dev_rate - prod_rate)
            max_diff = max(max_diff, diff)
        
        return {
            'magnitude': max_diff,
            'dev_formats': dict(dev_formats),
            'prod_formats': dict(prod_formats),
            'note': 'Format skew: JSON vs XML vs plain text'
        }
    
    def _detect_format(self, text: str) -> str:
        """Detect text format"""
        if self._is_json(text):
            return 'json'
        if '<' in text and '>' in text:
            return 'xml'
        if '#' in text or '**' in text:
            return 'markdown'
        return 'text'
    
    def _detect_content_skew(self,
                            dev_samples: List[Dict[str, str]],
                            prod_samples: List[Dict[str, str]]) -> Dict[str, Any]:
        """
        Detect semantic/content drift
        
        Pattern: Cluster embeddings to detect topic shifts
        """
        # Simplified semantic analysis via word overlap
        dev_vocab = set()
        prod_vocab = set()
        
        for sample in dev_samples:
            dev_vocab.update(sample.get('input', '').lower().split())
        
        for sample in prod_samples:
            prod_vocab.update(sample.get('input', '').lower().split())
        
        # Calculate vocabulary overlap
        overlap = len(dev_vocab & prod_vocab)
        union = len(dev_vocab | prod_vocab)
        
        similarity = overlap / union if union > 0 else 1.0
        magnitude = 1.0 - similarity  # Higher magnitude = more drift
        
        return {
            'magnitude': magnitude,
            'vocabulary_similarity': similarity,
            'dev_unique_words': len(dev_vocab - prod_vocab),
            'prod_unique_words': len(prod_vocab - dev_vocab),
            'note': 'Content skew indicates users exploring new topics/areas'
        }
    
    def _generate_skew_recommendation(self, skew_results: Dict[str, Any]) -> str:
        """Generate recommendation based on skew analysis"""
        recommendations = []
        
        if skew_results['structural_skew']['magnitude'] > self.skew_threshold:
            recommendations.append("Update holdout data to match production formatting (include typos if present)")
        
        if skew_results['length_skew']['magnitude'] > self.skew_threshold:
            recommendations.append("Regenerate test data to match production input length distribution")
        
        if skew_results['format_skew']['magnitude'] > self.skew_threshold:
            recommendations.append("Ensure test data has same JSON/XML/text mix as production")
        
        if skew_results['content_skew']['magnitude'] > self.semantic_drift_threshold:
            recommendations.append("Users exploring new topics - consider expanding training/eval data")
        
        return '; '.join(recommendations) if recommendations else "No significant skew detected"
    
    def daily_vibe_check(self, date: Optional[str] = None) -> Dict[str, Any]:
        """
        Perform daily vibe check on samples
        
        Pattern: Review samples daily to spot new patterns/failures
        
        Args:
            date: Date to check (ISO format)
        
        Returns:
            Vibe check results
        """
        date_key = date or datetime.now().date().isoformat()
        
        if date_key not in self._daily_samples:
            return {
                'error': f'No samples for date {date_key}',
                'note': 'Log input-output pairs first'
            }
        
        samples = self._daily_samples[date_key]
        
        # Randomly select samples (genchi genbutsu)
        import random
        sample_size = min(self.daily_sample_size, len(samples))
        review_samples = random.sample(samples, sample_size)
        
        # Analyze samples
        issues = []
        patterns = defaultdict(int)
        
        for sample in review_samples:
            # Check for common issues
            if sample['structural_features']['input_has_typos']:
                issues.append({'type': 'typos', 'log_id': sample['log_id']})
                patterns['typos'] += 1
            
            if sample['structural_features']['output_fragments']:
                issues.append({'type': 'incomplete_output', 'log_id': sample['log_id']})
                patterns['incomplete'] += 1
            
            if sample['output_length'] < 10:
                issues.append({'type': 'too_short', 'log_id': sample['log_id']})
                patterns['too_short'] += 1
            
            if sample['output_length'] > 2000:
                issues.append({'type': 'too_long', 'log_id': sample['log_id']})
                patterns['too_long'] += 1
        
        self._metrics['daily_reviews'] += 1
        
        return {
            'date': date_key,
            'samples_reviewed': sample_size,
            'total_samples': len(samples),
            'issues_found': len(issues),
            'issue_patterns': dict(patterns),
            'top_issues': sorted(patterns.items(), key=lambda x: x[1], reverse=True)[:3],
            'recommendation': 'Write assertions for new issues immediately',
            'note': 'Genchi genbutsu: Real things, real places - cannot be substituted'
        }
    
    def track_criteria_drift(self,
                            criterion_name: str,
                            current_definition: str) -> Dict[str, Any]:
        """
        Track evolving evaluation criteria
        
        Pattern: Developers' perceptions of "good" and "bad" shift with data exposure
        
        Args:
            criterion_name: Name of criterion
            current_definition: Current definition
        
        Returns:
            Drift analysis
        """
        if criterion_name not in self._criteria_history:
            self._criteria_history[criterion_name] = []
        
        history = self._criteria_history[criterion_name]
        
        # Add current definition
        entry = {
            'timestamp': datetime.now().isoformat(),
            'definition': current_definition,
            'version': len(history) + 1
        }
        
        history.append(entry)
        
        # Detect drift
        drift_detected = len(history) > 1
        
        if drift_detected:
            self._metrics['criteria_updates'] += 1
        
        return {
            'criterion': criterion_name,
            'version': entry['version'],
            'drift_detected': drift_detected,
            'total_updates': len(history),
            'note': 'Criteria drift is normal - update evals as understanding evolves',
            'best_practice': 'Iterative process: evaluate → reevaluate → update criteria'
        }
    
    def nondeterministic_skew_check(self,
                                   input_text: str,
                                   llm_callable: Callable[[str], str]) -> Dict[str, Any]:
        """
        Run pipeline multiple times to catch occasional anomalies
        
        Pattern: Nondeterminism useful for skew detection
        
        Args:
            input_text: Input to test
            llm_callable: Function that calls LLM
        
        Returns:
            Nondeterministic analysis
        """
        outputs = []
        
        for run in range(self.nondeterministic_runs):
            output = llm_callable(input_text)
            outputs.append({
                'run': run + 1,
                'output': output,
                'length': len(output),
                'hash': hashlib.md5(output.encode()).hexdigest()[:8]
            })
        
        # Analyze variance
        unique_outputs = len(set(o['hash'] for o in outputs))
        lengths = [o['length'] for o in outputs]
        avg_length = sum(lengths) / len(lengths)
        length_variance = sum((l - avg_length) ** 2 for l in lengths) / len(lengths)
        
        high_variance = unique_outputs == self.nondeterministic_runs  # All different
        
        return {
            'runs': self.nondeterministic_runs,
            'unique_outputs': unique_outputs,
            'determinism': f"{(1 - unique_outputs/self.nondeterministic_runs)*100:.0f}%",
            'avg_length': avg_length,
            'length_variance': length_variance,
            'high_variance': high_variance,
            'outputs': outputs,
            'note': 'Multiple runs increase likelihood of catching occasional anomalies'
        }
    
    def operationalize_vibe_check(self, observation: str) -> Dict[str, Any]:
        """
        Convert vibe check observation to assertion
        
        Pattern: Vibe checks are signals → assertions operationalize them
        
        Args:
            observation: Qualitative observation
        
        Returns:
            Assertion code
        """
        # Map common observations to assertions
        assertion_templates = {
            'output too short': {
                'code': 'assert len(output) >= 50, "Output too short"',
                'type': 'length'
            },
            'incomplete sentences': {
                'code': 'assert output.strip().endswith((".", "!", "?")), "Incomplete sentence"',
                'type': 'format'
            },
            'contains placeholders': {
                'code': 'assert "[" not in output and "{" not in output, "Contains placeholders"',
                'type': 'content'
            },
            'factual inconsistency': {
                'code': 'assert check_factual_consistency(output, context) > 0.3, "Factual inconsistency"',
                'type': 'factual'
            }
        }
        
        # Find matching template
        assertion = None
        for pattern, template in assertion_templates.items():
            if pattern.lower() in observation.lower():
                assertion = template
                break
        
        if not assertion:
            assertion = {
                'code': f'# TODO: Create assertion for: {observation}',
                'type': 'custom'
            }
        
        self._metrics['assertions_written'] += 1
        
        return {
            'observation': observation,
            'assertion_code': assertion['code'],
            'assertion_type': assertion['type'],
            'note': 'Write assertion immediately when new issue spotted',
            'best_practice': 'Vibe checks → code assertions (operationalize observations)'
        }
    
    def get_data_quality_metrics(self) -> Dict[str, Any]:
        """Get data quality metrics summary"""
        return {
            'total_logs': self._metrics['total_logs'],
            'daily_reviews': self._metrics['daily_reviews'],
            'structural_skew_detected': self._metrics['structural_skew_detected'],
            'semantic_skew_detected': self._metrics['semantic_skew_detected'],
            'assertions_written': self._metrics['assertions_written'],
            'criteria_updates': self._metrics['criteria_updates'],
            'skew_threshold': self.skew_threshold,
            'daily_sample_size': self.daily_sample_size,
            'best_practices': [
                'Log all LLM input-output pairs',
                'Review samples DAILY (hours per week)',
                'Check dev-prod skew regularly',
                'Include typos in test data if present in prod',
                'Cluster embeddings for semantic drift',
                'Run nondeterministic checks',
                'Write assertions immediately for new issues',
                'Track criteria drift (definitions evolve)',
                'Focus on process, not tools'
            ]
        }
