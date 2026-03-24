"""
Dataset Manager
================

Tools for preparing and managing training datasets.
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Union
from pathlib import Path
import json


@dataclass
class DatasetEntry:
    """Single training example."""
    text: str
    metadata: Dict[str, Any] = None
    
    # For chat format
    messages: Optional[List[Dict[str, str]]] = None
    
    # For preference training
    chosen: Optional[str] = None
    rejected: Optional[str] = None


class DatasetManager:
    """
    Manage training datasets.
    
    Supports:
    - Text datasets (plain text, one example per line)
    - JSONL datasets (structured examples)
    - Chat format (OpenAI-style messages)
    - Preference datasets (chosen/rejected pairs)
    
    Usage:
        manager = DatasetManager()
        
        # Add examples
        manager.add("This is a training example")
        manager.add_chat([
            {"role": "user", "content": "Hello"},
            {"role": "assistant", "content": "Hi there!"}
        ])
        
        # Save
        manager.save("./my_dataset.jsonl")
        
        # Load existing
        manager.load("./existing_data.jsonl")
    """
    
    def __init__(self):
        self.entries: List[DatasetEntry] = []
    
    def add(
        self,
        text: str,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Add a text training example."""
        self.entries.append(DatasetEntry(text=text, metadata=metadata or {}))
    
    def add_chat(
        self,
        messages: List[Dict[str, str]],
        metadata: Optional[Dict[str, Any]] = None
    ):
        """
        Add a chat-format example.
        
        messages: [
            {"role": "system", "content": "You are helpful"},
            {"role": "user", "content": "Hello"},
            {"role": "assistant", "content": "Hi!"}
        ]
        """
        # Convert to text using standard template
        text = self._messages_to_text(messages)
        self.entries.append(DatasetEntry(
            text=text,
            messages=messages,
            metadata=metadata or {}
        ))
    
    def add_preference(
        self,
        prompt: str,
        chosen: str,
        rejected: str,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Add a preference pair for RLHF/DPO training."""
        self.entries.append(DatasetEntry(
            text=prompt,
            chosen=chosen,
            rejected=rejected,
            metadata=metadata or {}
        ))
    
    def _messages_to_text(self, messages: List[Dict[str, str]]) -> str:
        """Convert chat messages to training text."""
        parts = []
        for msg in messages:
            role = msg["role"]
            content = msg["content"]
            
            if role == "system":
                parts.append(f"<|system|>\n{content}")
            elif role == "user":
                parts.append(f"<|user|>\n{content}")
            elif role == "assistant":
                parts.append(f"<|assistant|>\n{content}")
        
        return "\n".join(parts) + "<|end|>"
    
    def save(self, path: Union[str, Path], format: str = "jsonl"):
        """Save dataset to file."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        if format == "jsonl":
            with open(path, "w", encoding="utf-8") as f:
                for entry in self.entries:
                    record = {"text": entry.text}
                    if entry.messages:
                        record["messages"] = entry.messages
                    if entry.chosen:
                        record["chosen"] = entry.chosen
                        record["rejected"] = entry.rejected
                    if entry.metadata:
                        record["metadata"] = entry.metadata
                    f.write(json.dumps(record, ensure_ascii=False) + "\n")
        
        elif format == "json":
            data = []
            for entry in self.entries:
                record = {"text": entry.text}
                if entry.messages:
                    record["messages"] = entry.messages
                if entry.metadata:
                    record["metadata"] = entry.metadata
                data.append(record)
            
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        
        elif format == "text":
            with open(path, "w", encoding="utf-8") as f:
                for entry in self.entries:
                    f.write(entry.text + "\n\n")
        
        else:
            raise ValueError(f"Unknown format: {format}")
    
    def load(self, path: Union[str, Path]):
        """Load dataset from file."""
        path = Path(path)
        
        if path.suffix == ".jsonl":
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        record = json.loads(line)
                        self.entries.append(DatasetEntry(
                            text=record.get("text", ""),
                            messages=record.get("messages"),
                            chosen=record.get("chosen"),
                            rejected=record.get("rejected"),
                            metadata=record.get("metadata", {}),
                        ))
        
        elif path.suffix == ".json":
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            for record in data:
                self.entries.append(DatasetEntry(
                    text=record.get("text", ""),
                    messages=record.get("messages"),
                    metadata=record.get("metadata", {}),
                ))
        
        elif path.suffix == ".txt":
            with open(path, "r", encoding="utf-8") as f:
                text = f.read()
            # Split on double newlines
            for chunk in text.split("\n\n"):
                if chunk.strip():
                    self.entries.append(DatasetEntry(text=chunk.strip()))
        
        else:
            raise ValueError(f"Unknown file format: {path.suffix}")
    
    def split(self, train_ratio: float = 0.9) -> tuple:
        """Split dataset into train/test."""
        import random
        
        entries = self.entries.copy()
        random.shuffle(entries)
        
        split_idx = int(len(entries) * train_ratio)
        
        train_manager = DatasetManager()
        train_manager.entries = entries[:split_idx]
        
        test_manager = DatasetManager()
        test_manager.entries = entries[split_idx:]
        
        return train_manager, test_manager
    
    def __len__(self) -> int:
        return len(self.entries)
    
    def __iter__(self):
        return iter(self.entries)
    
    @classmethod
    def from_huggingface(cls, dataset_name: str, text_field: str = "text") -> "DatasetManager":
        """Load from HuggingFace datasets."""
        from datasets import load_dataset
        
        manager = cls()
        dataset = load_dataset(dataset_name)["train"]
        
        for example in dataset:
            text = example.get(text_field, "")
            manager.add(text)
        
        return manager
