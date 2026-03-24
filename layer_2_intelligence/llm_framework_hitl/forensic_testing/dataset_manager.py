"""
Dataset Management

Create, manage, and validate test datasets.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import random
import json


class DatasetType(Enum):
    """Dataset types"""
    TRAINING = "training"
    VALIDATION = "validation"
    TEST = "test"
    PRODUCTION = "production"
    SYNTHETIC = "synthetic"
    EDGE_CASE = "edge_case"


class DatasetSplit(Enum):
    """Dataset split ratios"""
    TRAIN_80_VAL_10_TEST_10 = (0.8, 0.1, 0.1)
    TRAIN_70_VAL_15_TEST_15 = (0.7, 0.15, 0.15)
    TRAIN_60_VAL_20_TEST_20 = (0.6, 0.2, 0.2)


@dataclass
class DataExample:
    """Individual data example"""
    example_id: str
    input_data: Any
    expected_output: Any
    metadata: Dict[str, Any] = field(default_factory=dict)
    tags: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    source: str = "manual"


@dataclass
class Dataset:
    """Dataset collection"""
    dataset_id: str
    name: str
    dataset_type: DatasetType
    description: str = ""
    examples: List[DataExample] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    
    def add_example(self, example: DataExample) -> None:
        """Add example to dataset"""
        self.examples.append(example)
    
    def get_examples_by_tag(self, tag: str) -> List[DataExample]:
        """Get examples with specific tag"""
        return [ex for ex in self.examples if tag in ex.tags]
    
    @property
    def size(self) -> int:
        """Get dataset size"""
        return len(self.examples)


class SyntheticDataGenerator:
    """
    Generate synthetic test data.
    
    Features:
    - Template-based generation
    - Variation injection
    - Edge case synthesis
    - Data augmentation
    """
    
    def __init__(self):
        self.templates: Dict[str, Dict[str, Any]] = {}
        self.generation_history: List[Dict[str, Any]] = []
    
    def add_template(
        self,
        template_id: str,
        template: Dict[str, Any],
        variations: Optional[List[Any]] = None
    ) -> None:
        """Add generation template"""
        self.templates[template_id] = {
            'template': template,
            'variations': variations or []
        }
    
    def generate_from_template(
        self,
        template_id: str,
        count: int = 10
    ) -> List[DataExample]:
        """Generate examples from template"""
        if template_id not in self.templates:
            return []
        
        template_data = self.templates[template_id]
        template = template_data['template']
        variations = template_data['variations']
        
        examples = []
        
        for i in range(count):
            # Apply variation if available
            if variations:
                variation = random.choice(variations)
                input_data = {**template.get('input', {}), **variation.get('input', {})}
                expected_output = variation.get('output', template.get('output'))
            else:
                input_data = template.get('input', {})
                expected_output = template.get('output')
            
            example = DataExample(
                example_id=f"{template_id}_synthetic_{i}",
                input_data=input_data,
                expected_output=expected_output,
                source="synthetic",
                tags=["synthetic", template_id]
            )
            
            examples.append(example)
        
        self.generation_history.append({
            'template_id': template_id,
            'count': count,
            'timestamp': datetime.now()
        })
        
        return examples
    
    def augment_example(
        self,
        example: DataExample,
        augmentation_strategies: Optional[List[str]] = None
    ) -> List[DataExample]:
        """Augment existing example with variations"""
        augmented = []
        
        strategies = augmentation_strategies or ['paraphrase', 'add_noise', 'edge_case']
        
        for i, strategy in enumerate(strategies):
            augmented_example = DataExample(
                example_id=f"{example.example_id}_aug_{i}",
                input_data=self._apply_augmentation(example.input_data, strategy),
                expected_output=example.expected_output,
                source=f"augmented_{strategy}",
                tags=example.tags + ['augmented', strategy]
            )
            augmented.append(augmented_example)
        
        return augmented
    
    def _apply_augmentation(self, data: Any, strategy: str) -> Any:
        """Apply augmentation strategy"""
        # Simplified augmentation (in production, use more sophisticated methods)
        if isinstance(data, str):
            if strategy == 'paraphrase':
                # In production, use LLM or paraphrasing model
                return data + " [paraphrased]"
            elif strategy == 'add_noise':
                # Add typos or variations
                return data + " [with variation]"
            elif strategy == 'edge_case':
                # Create edge case
                return data + " [edge case]"
        
        return data
    
    def generate_edge_cases(
        self,
        base_example: DataExample,
        edge_case_types: Optional[List[str]] = None
    ) -> List[DataExample]:
        """Generate edge case examples"""
        edge_cases = []
        
        case_types = edge_case_types or [
            'empty_input',
            'very_long_input',
            'special_characters',
            'unicode',
            'extreme_values'
        ]
        
        for i, case_type in enumerate(case_types):
            edge_example = DataExample(
                example_id=f"{base_example.example_id}_edge_{i}",
                input_data=self._create_edge_case(base_example.input_data, case_type),
                expected_output=base_example.expected_output,  # May need adjustment
                source="edge_case",
                tags=base_example.tags + ['edge_case', case_type]
            )
            edge_cases.append(edge_example)
        
        return edge_cases
    
    def _create_edge_case(self, data: Any, case_type: str) -> Any:
        """Create edge case variant"""
        if case_type == 'empty_input':
            return ""
        elif case_type == 'very_long_input':
            if isinstance(data, str):
                return data * 100
            return data
        elif case_type == 'special_characters':
            return "!@#$%^&*()_+-=[]{}|;':\",./<>?"
        elif case_type == 'unicode':
            return "こんにちは 🌍 Привет"
        elif case_type == 'extreme_values':
            return 999999999
        
        return data


class DatasetManager:
    """
    Comprehensive dataset management.
    
    Features:
    - Create and manage datasets
    - Manual curation
    - Synthetic generation
    - Dataset splitting
    - Version control
    - Export/import
    """
    
    def __init__(self):
        self.datasets: Dict[str, Dataset] = {}
        self.synthetic_generator = SyntheticDataGenerator()
        
        self.stats = {
            'total_datasets': 0,
            'total_examples': 0,
            'by_type': {},
            'by_source': {}
        }
    
    def create_dataset(
        self,
        dataset_id: str,
        name: str,
        dataset_type: DatasetType,
        description: str = ""
    ) -> Dataset:
        """Create new dataset"""
        dataset = Dataset(
            dataset_id=dataset_id,
            name=name,
            dataset_type=dataset_type,
            description=description
        )
        
        self.datasets[dataset_id] = dataset
        
        self.stats['total_datasets'] += 1
        type_key = dataset_type.value
        self.stats['by_type'][type_key] = self.stats['by_type'].get(type_key, 0) + 1
        
        return dataset
    
    def add_example(
        self,
        dataset_id: str,
        example_id: str,
        input_data: Any,
        expected_output: Any,
        tags: Optional[List[str]] = None
    ) -> Optional[DataExample]:
        """Add example to dataset"""
        if dataset_id not in self.datasets:
            return None
        
        example = DataExample(
            example_id=example_id,
            input_data=input_data,
            expected_output=expected_output,
            tags=tags or []
        )
        
        self.datasets[dataset_id].add_example(example)
        
        self.stats['total_examples'] += 1
        self.stats['by_source'][example.source] = \
            self.stats['by_source'].get(example.source, 0) + 1
        
        return example
    
    def import_from_logs(
        self,
        dataset_id: str,
        logs: List[Dict[str, Any]],
        input_key: str = 'input',
        output_key: str = 'output'
    ) -> int:
        """Import examples from application logs"""
        if dataset_id not in self.datasets:
            return 0
        
        count = 0
        
        for i, log in enumerate(logs):
            if input_key in log and output_key in log:
                example = DataExample(
                    example_id=f"{dataset_id}_log_{i}",
                    input_data=log[input_key],
                    expected_output=log[output_key],
                    source="production_logs",
                    tags=["production", "real_data"]
                )
                
                self.datasets[dataset_id].add_example(example)
                count += 1
                self.stats['total_examples'] += 1
        
        self.stats['by_source']['production_logs'] = \
            self.stats['by_source'].get('production_logs', 0) + count
        
        return count
    
    def generate_synthetic(
        self,
        dataset_id: str,
        template_id: str,
        count: int = 10
    ) -> int:
        """Generate synthetic examples"""
        if dataset_id not in self.datasets:
            return 0
        
        examples = self.synthetic_generator.generate_from_template(template_id, count)
        
        for example in examples:
            self.datasets[dataset_id].add_example(example)
            self.stats['total_examples'] += 1
        
        self.stats['by_source']['synthetic'] = \
            self.stats['by_source'].get('synthetic', 0) + len(examples)
        
        return len(examples)
    
    def split_dataset(
        self,
        source_dataset_id: str,
        split: DatasetSplit = DatasetSplit.TRAIN_80_VAL_10_TEST_10
    ) -> Dict[str, Dataset]:
        """Split dataset into train/val/test"""
        if source_dataset_id not in self.datasets:
            return {}
        
        source = self.datasets[source_dataset_id]
        examples = source.examples.copy()
        random.shuffle(examples)
        
        # Get split ratios
        train_ratio, val_ratio, test_ratio = split.value
        
        train_size = int(len(examples) * train_ratio)
        val_size = int(len(examples) * val_ratio)
        
        # Split examples
        train_examples = examples[:train_size]
        val_examples = examples[train_size:train_size + val_size]
        test_examples = examples[train_size + val_size:]
        
        # Create new datasets
        train_ds = self.create_dataset(
            f"{source_dataset_id}_train",
            f"{source.name} (Train)",
            DatasetType.TRAINING
        )
        train_ds.examples = train_examples
        
        val_ds = self.create_dataset(
            f"{source_dataset_id}_val",
            f"{source.name} (Validation)",
            DatasetType.VALIDATION
        )
        val_ds.examples = val_examples
        
        test_ds = self.create_dataset(
            f"{source_dataset_id}_test",
            f"{source.name} (Test)",
            DatasetType.TEST
        )
        test_ds.examples = test_examples
        
        return {
            'train': train_ds,
            'validation': val_ds,
            'test': test_ds
        }
    
    def export_dataset(
        self,
        dataset_id: str,
        format: str = "json"
    ) -> str:
        """Export dataset"""
        if dataset_id not in self.datasets:
            return ""
        
        dataset = self.datasets[dataset_id]
        
        export_data = {
            'dataset_id': dataset.dataset_id,
            'name': dataset.name,
            'type': dataset.dataset_type.value,
            'description': dataset.description,
            'size': dataset.size,
            'examples': [
                {
                    'example_id': ex.example_id,
                    'input': ex.input_data,
                    'output': ex.expected_output,
                    'tags': ex.tags,
                    'source': ex.source,
                    'created_at': ex.created_at.isoformat()
                }
                for ex in dataset.examples
            ]
        }
        
        if format == "json":
            return json.dumps(export_data, indent=2)
        
        return str(export_data)
    
    def get_dataset_summary(self, dataset_id: str) -> Dict[str, Any]:
        """Get dataset summary"""
        if dataset_id not in self.datasets:
            return {}
        
        dataset = self.datasets[dataset_id]
        
        # Count by source
        by_source = {}
        for example in dataset.examples:
            by_source[example.source] = by_source.get(example.source, 0) + 1
        
        # Count by tags
        tag_counts = {}
        for example in dataset.examples:
            for tag in example.tags:
                tag_counts[tag] = tag_counts.get(tag, 0) + 1
        
        return {
            'dataset_id': dataset.dataset_id,
            'name': dataset.name,
            'type': dataset.dataset_type.value,
            'size': dataset.size,
            'created_at': dataset.created_at.isoformat(),
            'examples_by_source': by_source,
            'common_tags': tag_counts,
            'description': dataset.description
        }
