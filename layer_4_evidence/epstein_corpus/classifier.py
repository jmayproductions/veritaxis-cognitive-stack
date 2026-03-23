"""
Document Classifier — lifted from epstein_extract/tools/document_classifier.py

Classifies text by document type using regex pattern matching.
Works entirely on plain text — no database required.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Tuple


class DocumentType(str, Enum):
    EMPLOYEE_ROSTER = "employee_roster"
    FINANCIAL = "financial"
    LEGAL = "legal"
    CORRESPONDENCE = "correspondence"
    FLIGHT_LOG = "flight_log"
    PHONE_RECORDS = "phone_records"
    VISITOR_LOG = "visitor_log"
    PROPERTY = "property"
    MEDICAL = "medical"
    THANK_YOU_LETTER = "thank_you_letter"
    CONTACT_INFO = "contact_info"
    CORPORATE = "corporate"
    SCHEDULE = "schedule"
    PHOTO_METADATA = "photo_metadata"
    UNKNOWN = "unknown"


# Pattern bank: document_type → [regex patterns]
_PATTERNS: Dict[str, List[str]] = {
    "employee_roster":  [r"employee", r"staff", r"payroll", r"roster", r"personnel"],
    "financial":        [r"invoice", r"payment", r"account", r"balance", r"transfer",
                         r"bank", r"\$\d+", r"amount"],
    "legal":            [r"attorney", r"contract", r"agreement", r"notary", r"witness",
                         r"court", r"deposition"],
    "correspondence":   [r"dear\s", r"sincerely", r"regards", r"letter", r"memo",
                         r"from:", r"to:"],
    "flight_log":       [r"flight", r"passenger", r"pilot", r"aircraft", r"departure",
                         r"arrival", r"tail\s*number"],
    "phone_records":    [r"phone", r"call", r"voicemail", r"\d{3}[-.\s]?\d{3}[-.\s]?\d{4}",
                         r"dial"],
    "visitor_log":      [r"visitor", r"guest", r"arrival", r"check.?in"],
    "property":         [r"property", r"deed", r"real estate", r"mortgage", r"title"],
    "medical":          [r"medical", r"prescription", r"doctor", r"patient", r"diagnosis",
                         r"rx"],
    "thank_you_letter": [r"thank you", r"thanks", r"grateful", r"appreciate"],
    "contact_info":     [r"emergency contact", r"address", r"phone number", r"email"],
    "corporate":        [r"corporation", r"llc", r"inc\.", r"board", r"director",
                         r"shareholder"],
    "schedule":         [r"schedule", r"calendar", r"appointment", r"meeting", r"agenda"],
    "photo_metadata":   [r"photo", r"image", r"picture", r"camera"],
}

# High-priority indicators (VIP mentions, victim language, cover-up signals)
_HIGH_PRIORITY: List[str] = [
    r"minor", r"underage", r"young", r"girl", r"teen",
    r"massage", r"recruit",
    r"prince", r"clinton", r"trump", r"president", r"senator", r"governor",
    r"settlement", r"nda", r"confidential",
    r"destroy", r"shred", r"delete", r"cover",
    r"victim", r"complaint", r"assault",
    r"passport", r"visa", r"immigration",
]


@dataclass
class ClassificationResult:
    primary_type: DocumentType
    secondary_types: List[DocumentType]
    scores: Dict[str, int]          # doc_type → pattern hit count
    high_priority: bool
    high_priority_hits: List[str]   # which HP patterns matched
    total_pattern_hits: int


class DocumentClassifier:
    """
    Classify document text by type using regex pattern banks.
    No external database required — operates on plain text.

    Usage:
        clf = DocumentClassifier()
        result = clf.classify("Dear Attorney Jones, re: flight log for October...")
        print(result.primary_type)   # DocumentType.CORRESPONDENCE or FLIGHT_LOG
        print(result.high_priority)  # True if VIP / victim / cover-up language detected
    """

    def __init__(self) -> None:
        # Compile all patterns once
        self._compiled: Dict[str, List[re.Pattern]] = {
            dt: [re.compile(p, re.IGNORECASE) for p in patterns]
            for dt, patterns in _PATTERNS.items()
        }
        self._hp_compiled = [re.compile(p, re.IGNORECASE) for p in _HIGH_PRIORITY]
        self._hp_patterns = _HIGH_PRIORITY

    def classify(self, text: str) -> ClassificationResult:
        """Classify a text string. Returns ClassificationResult."""
        scores: Dict[str, int] = {}
        for doc_type, patterns in self._compiled.items():
            hit = sum(1 for p in patterns if p.search(text))
            if hit:
                scores[doc_type] = hit

        # Sort by hit count
        ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)

        primary = DocumentType(ranked[0][0]) if ranked else DocumentType.UNKNOWN
        secondary = [DocumentType(dt) for dt, _ in ranked[1:4]]
        total_hits = sum(scores.values())

        # High-priority scan
        hp_hits = [
            p for p, compiled in zip(self._hp_patterns, self._hp_compiled)
            if compiled.search(text)
        ]

        return ClassificationResult(
            primary_type=primary,
            secondary_types=secondary,
            scores=scores,
            high_priority=bool(hp_hits),
            high_priority_hits=hp_hits,
            total_pattern_hits=total_hits,
        )

    def batch_classify(self, texts: List[str]) -> List[ClassificationResult]:
        return [self.classify(t) for t in texts]
