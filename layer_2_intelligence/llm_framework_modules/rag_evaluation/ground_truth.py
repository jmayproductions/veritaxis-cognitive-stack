"""
Ground Truth Management

Manage evaluation datasets with queries, relevant documents, and reference answers.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from enum import Enum
import json
from pathlib import Path


class RelevanceLabel(Enum):
    """Document relevance levels"""
    NOT_RELEVANT = 0
    PARTIALLY_RELEVANT = 1
    RELEVANT = 2
    HIGHLY_RELEVANT = 3


@dataclass
class QueryAnswerPair:
    """Query with reference answer"""
    query: str
    answer: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class GroundTruthItem:
    """
    Single evaluation item.
    
    Includes:
    - Query
    - Relevant document IDs with relevance scores
    - Reference answer (optional)
    - Metadata
    """
    query_id: str
    query: str
    relevant_docs: List[str]  # Document IDs
    relevance_scores: Optional[Dict[str, float]] = None  # doc_id -> score
    reference_answer: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Initialize relevance scores"""
        if self.relevance_scores is None and self.relevant_docs:
            # Default: all relevant docs have score 1.0
            self.relevance_scores = {doc_id: 1.0 for doc_id in self.relevant_docs}


@dataclass
class GroundTruthDataset:
    """
    Collection of ground truth items.
    
    Used for evaluation and benchmarking.
    """
    name: str
    items: List[GroundTruthItem]
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __len__(self) -> int:
        return len(self.items)
    
    def __getitem__(self, idx: int) -> GroundTruthItem:
        return self.items[idx]
    
    def __iter__(self):
        return iter(self.items)
    
    def get_by_id(self, query_id: str) -> Optional[GroundTruthItem]:
        """Get item by query ID"""
        for item in self.items:
            if item.query_id == query_id:
                return item
        return None


class GroundTruthManager:
    """
    Manage ground truth datasets for RAG evaluation.
    
    Supports:
    - Loading/saving datasets (JSON, JSONL)
    - Adding evaluation items
    - Relevance judgment management
    - Dataset statistics
    
    Example:
        manager = GroundTruthManager()
        
        # Create dataset
        dataset = manager.create_dataset("redis_qa")
        
        # Add items
        manager.add_item(
            dataset=dataset,
            query_id="q1",
            query="What is Redis?",
            relevant_docs=["doc1", "doc2"],
            reference_answer="Redis is an in-memory database..."
        )
        
        # Save dataset
        manager.save_dataset(dataset, "redis_qa.json")
        
        # Load dataset
        loaded = manager.load_dataset("redis_qa.json")
        
        # Get statistics
        stats = manager.get_statistics(dataset)
        print(f"Queries: {stats['num_queries']}")
        print(f"Avg relevant docs: {stats['avg_relevant_docs']:.1f}")
    """
    
    def __init__(self):
        """Initialize ground truth manager"""
        self.datasets: Dict[str, GroundTruthDataset] = {}
    
    def create_dataset(
        self,
        name: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> GroundTruthDataset:
        """
        Create new empty dataset.
        
        Args:
            name: Dataset name
            metadata: Optional metadata
            
        Returns:
            New dataset
        """
        dataset = GroundTruthDataset(
            name=name,
            items=[],
            metadata=metadata or {}
        )
        
        self.datasets[name] = dataset
        return dataset
    
    def add_item(
        self,
        dataset: GroundTruthDataset,
        query_id: str,
        query: str,
        relevant_docs: List[str],
        relevance_scores: Optional[Dict[str, float]] = None,
        reference_answer: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> GroundTruthItem:
        """
        Add evaluation item to dataset.
        
        Args:
            dataset: Target dataset
            query_id: Unique query ID
            query: Query text
            relevant_docs: List of relevant document IDs
            relevance_scores: Optional relevance scores per doc
            reference_answer: Optional reference answer
            metadata: Optional metadata
            
        Returns:
            Created item
        """
        item = GroundTruthItem(
            query_id=query_id,
            query=query,
            relevant_docs=relevant_docs,
            relevance_scores=relevance_scores,
            reference_answer=reference_answer,
            metadata=metadata or {}
        )
        
        dataset.items.append(item)
        return item
    
    def add_relevance_judgment(
        self,
        dataset: GroundTruthDataset,
        query_id: str,
        doc_id: str,
        relevance: RelevanceLabel
    ):
        """
        Add relevance judgment for a document.
        
        Args:
            dataset: Dataset
            query_id: Query ID
            doc_id: Document ID
            relevance: Relevance level
        """
        item = dataset.get_by_id(query_id)
        if not item:
            raise ValueError(f"Query {query_id} not found")
        
        # Convert relevance label to score
        score = relevance.value / 3.0  # Normalize to 0-1
        
        if item.relevance_scores is None:
            item.relevance_scores = {}
        
        item.relevance_scores[doc_id] = score
        
        # Add to relevant docs if highly/relevant
        if relevance in [RelevanceLabel.RELEVANT, RelevanceLabel.HIGHLY_RELEVANT]:
            if doc_id not in item.relevant_docs:
                item.relevant_docs.append(doc_id)
    
    def save_dataset(
        self,
        dataset: GroundTruthDataset,
        filepath: str
    ):
        """
        Save dataset to JSON file.
        
        Args:
            dataset: Dataset to save
            filepath: Output file path
        """
        data = {
            'name': dataset.name,
            'metadata': dataset.metadata,
            'items': [
                {
                    'query_id': item.query_id,
                    'query': item.query,
                    'relevant_docs': item.relevant_docs,
                    'relevance_scores': item.relevance_scores,
                    'reference_answer': item.reference_answer,
                    'metadata': item.metadata
                }
                for item in dataset.items
            ]
        }
        
        Path(filepath).write_text(json.dumps(data, indent=2))
    
    def load_dataset(
        self,
        filepath: str
    ) -> GroundTruthDataset:
        """
        Load dataset from JSON file.
        
        Args:
            filepath: Input file path
            
        Returns:
            Loaded dataset
        """
        data = json.loads(Path(filepath).read_text())
        
        dataset = GroundTruthDataset(
            name=data['name'],
            items=[],
            metadata=data.get('metadata', {})
        )
        
        for item_data in data['items']:
            item = GroundTruthItem(
                query_id=item_data['query_id'],
                query=item_data['query'],
                relevant_docs=item_data['relevant_docs'],
                relevance_scores=item_data.get('relevance_scores'),
                reference_answer=item_data.get('reference_answer'),
                metadata=item_data.get('metadata', {})
            )
            dataset.items.append(item)
        
        self.datasets[dataset.name] = dataset
        return dataset
    
    def save_jsonl(
        self,
        dataset: GroundTruthDataset,
        filepath: str
    ):
        """
        Save dataset in JSONL format (one item per line).
        
        Args:
            dataset: Dataset to save
            filepath: Output file path
        """
        lines = []
        for item in dataset.items:
            item_data = {
                'query_id': item.query_id,
                'query': item.query,
                'relevant_docs': item.relevant_docs,
                'relevance_scores': item.relevance_scores,
                'reference_answer': item.reference_answer,
                'metadata': item.metadata
            }
            lines.append(json.dumps(item_data))
        
        Path(filepath).write_text('\n'.join(lines))
    
    def load_jsonl(
        self,
        filepath: str,
        name: str
    ) -> GroundTruthDataset:
        """
        Load dataset from JSONL file.
        
        Args:
            filepath: Input file path
            name: Dataset name
            
        Returns:
            Loaded dataset
        """
        dataset = GroundTruthDataset(name=name, items=[])
        
        lines = Path(filepath).read_text().strip().split('\n')
        for line in lines:
            if not line:
                continue
            
            item_data = json.loads(line)
            item = GroundTruthItem(
                query_id=item_data['query_id'],
                query=item_data['query'],
                relevant_docs=item_data['relevant_docs'],
                relevance_scores=item_data.get('relevance_scores'),
                reference_answer=item_data.get('reference_answer'),
                metadata=item_data.get('metadata', {})
            )
            dataset.items.append(item)
        
        self.datasets[dataset.name] = dataset
        return dataset
    
    def get_statistics(
        self,
        dataset: GroundTruthDataset
    ) -> Dict[str, Any]:
        """
        Get dataset statistics.
        
        Args:
            dataset: Dataset
            
        Returns:
            Statistics dict
        """
        if not dataset.items:
            return {
                'num_queries': 0,
                'avg_relevant_docs': 0.0,
                'num_with_reference': 0,
                'num_with_scores': 0
            }
        
        num_queries = len(dataset.items)
        total_relevant = sum(len(item.relevant_docs) for item in dataset.items)
        num_with_reference = sum(1 for item in dataset.items if item.reference_answer)
        num_with_scores = sum(1 for item in dataset.items if item.relevance_scores)
        
        return {
            'num_queries': num_queries,
            'avg_relevant_docs': total_relevant / num_queries,
            'num_with_reference': num_with_reference,
            'pct_with_reference': num_with_reference / num_queries * 100,
            'num_with_scores': num_with_scores,
            'pct_with_scores': num_with_scores / num_queries * 100
        }
    
    def validate_dataset(
        self,
        dataset: GroundTruthDataset
    ) -> Dict[str, List[str]]:
        """
        Validate dataset for issues.
        
        Args:
            dataset: Dataset to validate
            
        Returns:
            Dict of issue type -> list of query IDs with issues
        """
        issues = {
            'no_relevant_docs': [],
            'no_reference_answer': [],
            'no_relevance_scores': [],
            'duplicate_query_id': []
        }
        
        seen_ids = set()
        for item in dataset.items:
            # Check for duplicates
            if item.query_id in seen_ids:
                issues['duplicate_query_id'].append(item.query_id)
            seen_ids.add(item.query_id)
            
            # Check for missing relevant docs
            if not item.relevant_docs:
                issues['no_relevant_docs'].append(item.query_id)
            
            # Check for missing reference
            if not item.reference_answer:
                issues['no_reference_answer'].append(item.query_id)
            
            # Check for missing scores
            if not item.relevance_scores:
                issues['no_relevance_scores'].append(item.query_id)
        
        return {k: v for k, v in issues.items() if v}
