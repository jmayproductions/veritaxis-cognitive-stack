# friction_analysis_engine.py
# Detects friction points: long forms, unclear CTAs, multi-step checkouts.

from typing import List, Dict
from dataclasses import dataclass

@dataclass
class FrictionIssue:
    id: str
    category: str
    description: str
    severity: int  # 1..5

class FrictionAnalysisEngine:
    def __init__(self):
        self.issues: List[FrictionIssue] = []

    def analyze_step(self, step_id: str, metadata: Dict):
        if metadata.get("form_fields", 0) > 8:
            self.issues.append(FrictionIssue(f"{step_id}_form", "forms",
                                             "Too many form fields (>8).", 4))
        if not metadata.get("cta_text"):
            self.issues.append(FrictionIssue(f"{step_id}_cta", "cta",
                                             "CTA missing or unclear.", 5))
        if metadata.get("checkout_steps", 0) > 3:
            self.issues.append(FrictionIssue(f"{step_id}_checkout", "checkout",
                                             "Checkout has too many steps (>3).", 5))

    def report(self) -> List[FrictionIssue]:
        return sorted(self.issues, key=lambda i: i.severity, reverse=True)
