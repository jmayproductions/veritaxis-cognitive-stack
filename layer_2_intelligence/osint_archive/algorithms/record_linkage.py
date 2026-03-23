"""
OSINT Record Linkage & Re-identification
========================================

Multi-database re-identification and privacy leakage analysis for OSINT.
Implements techniques from "Automating OSINT" (Narayanan & Shmatikov, Ch. 1, 2).

Key capabilities:
- Set-theoretic database intersection (Governor Weld attack)
- Quasi-identifier discovery and k-anonymity analysis
- Targeted re-identification attacks (Netflix Prize style)
- Privacy leakage risk assessment
- Multi-source record linkage with confidence scoring
- Fuzzy matching across heterogeneous databases

Usage:
    from core.intelligence.osint.algorithms.record_linkage import RecordLinker

    linker = RecordLinker()
    linker.add_database("voters", voter_records)
    linker.add_database("medical", medical_records)
    
    reidentified = linker.reidentify_records(
        quasi_identifiers=["zip_code", "birthdate", "gender"]
    )
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple
import hashlib
from collections import Counter

try:
    from ...base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class LinkageMethod(Enum):
    EXACT_MATCH = "exact_match"  # Direct identifier match
    QUASI_IDENTIFIER = "quasi_identifier"  # ZIP+DOB+Gender style
    PROBABILISTIC = "probabilistic"  # Fuzzy matching
    GRAPH_BASED = "graph_based"  # Social network overlap


class PrivacyRisk(Enum):
    CRITICAL = "critical"  # k=1, uniquely identifiable
    HIGH = "high"  # k<5, small anonymity set
    MEDIUM = "medium"  # 5≤k<20
    LOW = "low"  # k≥20
    SAFE = "safe"  # k≥100


@dataclass
class DatabaseRecord:
    """Single record from a database."""
    record_id: str
    database_name: str
    fields: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class LinkedRecord:
    """Linked records across databases."""
    linkage_id: str
    records: List[DatabaseRecord]
    confidence: float  # 0.0-1.0
    method: LinkageMethod
    matching_fields: Dict[str, Any]  # Fields that matched
    evidence: List[str]


@dataclass
class ReidentificationResult:
    """Result of re-identification attack."""
    target_record: DatabaseRecord
    identified_individual: Optional[str]  # Name if found
    confidence: float
    quasi_identifiers: List[str]
    k_anonymity: int  # Size of anonymity set
    privacy_risk: PrivacyRisk
    evidence_chain: List[str]


@dataclass
class PrivacyAnalysis:
    """Privacy leakage analysis for dataset."""
    database_name: str
    total_records: int
    unique_count: int  # Records with k=1
    uniqueness_rate: float  # Percentage unique
    avg_k_anonymity: float
    quasi_identifiers: List[str]
    risk_distribution: Dict[PrivacyRisk, int]
    vulnerable_records: List[DatabaseRecord]


class RecordLinker(BaseModule):
    """Multi-database record linkage and re-identification engine."""

    # Common quasi-identifiers (Sweeney, 2000)
    COMMON_QUASI_IDENTIFIERS = [
        "zip_code", "birth_date", "gender", "race", "ethnicity",
        "occupation", "employer", "education_level", "marital_status",
    ]

    # K-anonymity thresholds
    K_THRESHOLDS = {
        PrivacyRisk.CRITICAL: 1,
        PrivacyRisk.HIGH: 5,
        PrivacyRisk.MEDIUM: 20,
        PrivacyRisk.LOW: 100,
    }

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.databases: Dict[str, List[DatabaseRecord]] = {}
        self.linked_records: List[LinkedRecord] = []
        self.privacy_analyses: Dict[str, PrivacyAnalysis] = {}

    def add_database(
        self,
        database_name: str,
        records: List[Dict[str, Any]],
    ) -> None:
        """Add database for linkage analysis."""
        db_records = []
        for i, record_data in enumerate(records):
            record_id = f"{database_name}_{i}_{hashlib.sha256(str(record_data).encode()).hexdigest()[:8]}"
            record = DatabaseRecord(
                record_id=record_id,
                database_name=database_name,
                fields=record_data,
            )
            db_records.append(record)
        
        self.databases[database_name] = db_records

    def link_records(
        self,
        database1: str,
        database2: str,
        matching_fields: List[str],
        method: LinkageMethod = LinkageMethod.QUASI_IDENTIFIER,
        min_confidence: float = 0.8,
    ) -> List[LinkedRecord]:
        """Link records between two databases."""
        if database1 not in self.databases or database2 not in self.databases:
            return []
        
        links = []
        db1_records = self.databases[database1]
        db2_records = self.databases[database2]
        
        for record1 in db1_records:
            for record2 in db2_records:
                match_result = self._match_records(
                    record1,
                    record2,
                    matching_fields,
                    method,
                )
                
                if match_result and match_result.confidence >= min_confidence:
                    links.append(match_result)
        
        self.linked_records.extend(links)
        return links

    def _match_records(
        self,
        record1: DatabaseRecord,
        record2: DatabaseRecord,
        matching_fields: List[str],
        method: LinkageMethod,
    ) -> Optional[LinkedRecord]:
        """Attempt to match two records."""
        matched_fields = {}
        evidence = []
        
        # Check each matching field
        matches = 0
        for field in matching_fields:
            val1 = record1.fields.get(field)
            val2 = record2.fields.get(field)
            
            if val1 is None or val2 is None:
                continue
            
            if method == LinkageMethod.EXACT_MATCH:
                if val1 == val2:
                    matches += 1
                    matched_fields[field] = val1
                    evidence.append(f"Exact match on {field}: {val1}")
            
            elif method == LinkageMethod.QUASI_IDENTIFIER:
                # Normalize and compare
                val1_norm = self._normalize_value(val1, field)
                val2_norm = self._normalize_value(val2, field)
                
                if val1_norm == val2_norm:
                    matches += 1
                    matched_fields[field] = val1
                    evidence.append(f"Quasi-ID match on {field}: {val1}")
            
            elif method == LinkageMethod.PROBABILISTIC:
                # Fuzzy matching
                similarity = self._fuzzy_match(val1, val2, field)
                if similarity >= 0.85:
                    matches += 1
                    matched_fields[field] = val1
                    evidence.append(f"Fuzzy match on {field}: {similarity:.2f} similarity")
        
        # Calculate confidence
        confidence = matches / len(matching_fields) if matching_fields else 0.0
        
        if confidence > 0:
            linkage_id = hashlib.sha256(
                f"{record1.record_id}{record2.record_id}".encode()
            ).hexdigest()[:12]
            
            return LinkedRecord(
                linkage_id=linkage_id,
                records=[record1, record2],
                confidence=confidence,
                method=method,
                matching_fields=matched_fields,
                evidence=evidence,
            )
        
        return None

    def _normalize_value(self, value: Any, field_name: str) -> Any:
        """Normalize value for comparison."""
        if field_name in ["zip_code", "postal_code"]:
            # ZIP codes: keep only first 5 digits
            return str(value)[:5]
        
        elif field_name in ["birth_date", "dob", "date_of_birth"]:
            # Dates: normalize to YYYY-MM-DD
            if isinstance(value, str):
                # Try to parse common formats
                for fmt in ["%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y"]:
                    try:
                        from datetime import datetime as dt
                        parsed = dt.strptime(value, fmt)
                        return parsed.strftime("%Y-%m-%d")
                    except ValueError:
                        continue
            return str(value)
        
        elif field_name in ["gender", "sex"]:
            # Gender: normalize to M/F/O
            value_str = str(value).upper()
            if value_str in ["M", "MALE", "MAN"]:
                return "M"
            elif value_str in ["F", "FEMALE", "WOMAN"]:
                return "F"
            else:
                return "O"
        
        # Default: lowercase string
        return str(value).lower().strip()

    def _fuzzy_match(self, val1: Any, val2: Any, field_name: str) -> float:
        """Calculate fuzzy match score."""
        from difflib import SequenceMatcher
        
        str1 = str(val1).lower()
        str2 = str(val2).lower()
        
        return SequenceMatcher(None, str1, str2).ratio()

    def reidentify_records(
        self,
        anonymous_database: str,
        identified_database: str,
        quasi_identifiers: List[str],
    ) -> List[ReidentificationResult]:
        """
        Perform re-identification attack (Sweeney's Governor attack).
        
        Links anonymous database to identified database using quasi-identifiers.
        """
        if anonymous_database not in self.databases or identified_database not in self.databases:
            return []
        
        # First, link the databases
        links = self.link_records(
            anonymous_database,
            identified_database,
            quasi_identifiers,
            method=LinkageMethod.QUASI_IDENTIFIER,
            min_confidence=0.9,
        )
        
        # For each link, create re-identification result
        results = []
        for link in links:
            # Find the anonymous record
            anon_record = None
            id_record = None
            for rec in link.records:
                if rec.database_name == anonymous_database:
                    anon_record = rec
                elif rec.database_name == identified_database:
                    id_record = rec
            
            if not anon_record or not id_record:
                continue
            
            # Calculate k-anonymity for this record
            k = self._calculate_k_anonymity(
                anon_record,
                anonymous_database,
                quasi_identifiers,
            )
            
            # Determine privacy risk
            privacy_risk = self._assess_privacy_risk(k)
            
            # Extract identified name
            identified_name = id_record.fields.get("name", id_record.fields.get("full_name"))
            
            result = ReidentificationResult(
                target_record=anon_record,
                identified_individual=identified_name,
                confidence=link.confidence,
                quasi_identifiers=quasi_identifiers,
                k_anonymity=k,
                privacy_risk=privacy_risk,
                evidence_chain=link.evidence,
            )
            results.append(result)
        
        return results

    def _calculate_k_anonymity(
        self,
        record: DatabaseRecord,
        database_name: str,
        quasi_identifiers: List[str],
    ) -> int:
        """
        Calculate k-anonymity: number of records with same quasi-identifier values.
        """
        if database_name not in self.databases:
            return 0
        
        # Extract quasi-identifier values from target record
        target_qi_values = tuple(
            self._normalize_value(record.fields.get(qi), qi)
            for qi in quasi_identifiers
            if qi in record.fields
        )
        
        # Count records with same QI values
        k = 0
        for other_record in self.databases[database_name]:
            other_qi_values = tuple(
                self._normalize_value(other_record.fields.get(qi), qi)
                for qi in quasi_identifiers
                if qi in other_record.fields
            )
            
            if target_qi_values == other_qi_values:
                k += 1
        
        return k

    def _assess_privacy_risk(self, k: int) -> PrivacyRisk:
        """Assess privacy risk based on k-anonymity."""
        if k == 1:
            return PrivacyRisk.CRITICAL
        elif k < 5:
            return PrivacyRisk.HIGH
        elif k < 20:
            return PrivacyRisk.MEDIUM
        elif k < 100:
            return PrivacyRisk.LOW
        else:
            return PrivacyRisk.SAFE

    def analyze_privacy(
        self,
        database_name: str,
        quasi_identifiers: Optional[List[str]] = None,
    ) -> PrivacyAnalysis:
        """Analyze privacy leakage in dataset."""
        if database_name not in self.databases:
            return None
        
        quasi_identifiers = quasi_identifiers or self.COMMON_QUASI_IDENTIFIERS
        records = self.databases[database_name]
        
        # Calculate k-anonymity for all records
        k_values = []
        risk_counts = Counter()
        vulnerable_records = []
        
        for record in records:
            k = self._calculate_k_anonymity(record, database_name, quasi_identifiers)
            k_values.append(k)
            
            risk = self._assess_privacy_risk(k)
            risk_counts[risk] += 1
            
            if risk in [PrivacyRisk.CRITICAL, PrivacyRisk.HIGH]:
                vulnerable_records.append(record)
        
        unique_count = k_values.count(1)
        total_records = len(records)
        uniqueness_rate = (unique_count / total_records * 100) if total_records > 0 else 0.0
        avg_k = sum(k_values) / len(k_values) if k_values else 0.0
        
        analysis = PrivacyAnalysis(
            database_name=database_name,
            total_records=total_records,
            unique_count=unique_count,
            uniqueness_rate=uniqueness_rate,
            avg_k_anonymity=avg_k,
            quasi_identifiers=quasi_identifiers,
            risk_distribution=dict(risk_counts),
            vulnerable_records=vulnerable_records[:10],  # Top 10 most vulnerable
        )
        
        self.privacy_analyses[database_name] = analysis
        return analysis

    def simulate_targeted_attack(
        self,
        target_record: Dict[str, Any],
        databases: List[str],
        auxiliary_info: Dict[str, Any],
    ) -> List[DatabaseRecord]:
        """
        Simulate targeted re-identification attack (Netflix Prize style).
        
        Given: Target record with partial information + auxiliary data
        Goal: Find matching records across databases
        """
        candidates = []
        
        for db_name in databases:
            if db_name not in self.databases:
                continue
            
            for record in self.databases[db_name]:
                # Calculate match score based on available fields
                match_score = 0.0
                matches = 0
                total_fields = 0
                
                for field, value in target_record.items():
                    if field in record.fields:
                        total_fields += 1
                        if self._normalize_value(record.fields[field], field) == self._normalize_value(value, field):
                            matches += 1
                
                # Also check auxiliary info
                for field, value in auxiliary_info.items():
                    if field in record.fields:
                        total_fields += 1
                        if self._fuzzy_match(record.fields[field], value, field) >= 0.8:
                            matches += 0.8  # Partial credit for fuzzy match
                
                if total_fields > 0:
                    match_score = matches / total_fields
                    
                    if match_score >= 0.7:  # High confidence threshold
                        candidates.append((record, match_score))
        
        # Sort by match score
        candidates.sort(key=lambda x: x[1], reverse=True)
        return [record for record, score in candidates[:10]]


# Example usage
if __name__ == "__main__":
    linker = RecordLinker()

    print("=== RECORD LINKAGE & RE-IDENTIFICATION DEMO ===\n")
    
    # Simulated datasets
    # Public voter registration (identified)
    voters = [
        {"name": "John Smith", "zip_code": "10001", "birth_date": "1980-05-15", "gender": "M"},
        {"name": "Jane Doe", "zip_code": "10002", "birth_date": "1975-08-22", "gender": "F"},
        {"name": "Bob Johnson", "zip_code": "10001", "birth_date": "1980-05-15", "gender": "M"},
    ]
    
    # De-identified medical records
    medical = [
        {"patient_id": "P001", "zip_code": "10001", "birth_date": "1980-05-15", "gender": "M", "diagnosis": "Diabetes"},
        {"patient_id": "P002", "zip_code": "10002", "birth_date": "1975-08-22", "gender": "F", "diagnosis": "Hypertension"},
    ]
    
    linker.add_database("voters", voters)
    linker.add_database("medical", medical)
    
    # Privacy analysis
    print("=== PRIVACY ANALYSIS (Medical Database) ===")
    privacy_analysis = linker.analyze_privacy(
        "medical",
        quasi_identifiers=["zip_code", "birth_date", "gender"]
    )
    
    print(f"Total records: {privacy_analysis.total_records}")
    print(f"Unique records (k=1): {privacy_analysis.unique_count}")
    print(f"Uniqueness rate: {privacy_analysis.uniqueness_rate:.1f}%")
    print(f"Average k-anonymity: {privacy_analysis.avg_k_anonymity:.1f}")
    print(f"\nRisk distribution:")
    for risk, count in privacy_analysis.risk_distribution.items():
        print(f"  {risk.value}: {count} records")
    
    # Re-identification attack (Sweeney's Governor attack)
    print("\n=== RE-IDENTIFICATION ATTACK ===")
    reidentified = linker.reidentify_records(
        anonymous_database="medical",
        identified_database="voters",
        quasi_identifiers=["zip_code", "birth_date", "gender"]
    )
    
    for result in reidentified:
        print(f"\n⚠️  RE-IDENTIFIED:")
        print(f"  Patient ID: {result.target_record.fields['patient_id']}")
        print(f"  Identified as: {result.identified_individual}")
        print(f"  Diagnosis: {result.target_record.fields['diagnosis']}")
        print(f"  Confidence: {result.confidence:.2f}")
        print(f"  K-anonymity: {result.k_anonymity}")
        print(f"  Privacy Risk: {result.privacy_risk.value}")
        print(f"  Evidence:")
        for evidence in result.evidence_chain:
            print(f"    • {evidence}")
