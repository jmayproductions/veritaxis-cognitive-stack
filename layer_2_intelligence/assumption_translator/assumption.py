"""
Core assumption data models for the AST framework.
"""

from dataclasses import dataclass, asdict
from typing import Optional, Literal
from datetime import datetime
import json


AssumptionType = Literal[
    "User Behavior",
    "Technical",
    "Business",
    "Data",
    "Legal",
    "Operational"
]

Clarity = Literal["Explicit", "Implied"]

Severity = Literal["Low", "Medium", "High", "Existential"]


@dataclass
class Assumption:
    """Represents a single assumption in the ledger."""
    
    id: str
    statement: str
    type: AssumptionType
    clarity: Clarity  # Explicit or Implied
    why_it_exists: str
    what_breaks: str
    severity: Severity
    created_at: datetime = None
    notes: Optional[str] = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()
    
    def to_dict(self) -> dict:
        """Convert assumption to dictionary."""
        d = asdict(self)
        d["created_at"] = self.created_at.isoformat()
        return d
    
    @classmethod
    def from_dict(cls, data: dict) -> "Assumption":
        """Create assumption from dictionary."""
        if isinstance(data.get("created_at"), str):
            data["created_at"] = datetime.fromisoformat(data["created_at"])
        return cls(**data)
    
    def to_markdown(self) -> str:
        """Convert assumption to markdown format."""
        return f"""### Assumption {self.id}

**Statement:**  
{self.statement}

**Type:** {self.type}  
**Clarity:** {self.clarity}  
**Severity:** {self.severity}

**Why This Assumption Exists:**  
{self.why_it_exists}

**What Breaks If It's Wrong:**  
{self.what_breaks}

{f'**Notes:** {self.notes}' if self.notes else ''}

---
"""

    def __str__(self) -> str:
        """CLI-friendly representation."""
        return f"[{self.id}] {self.statement} ({self.severity})"
