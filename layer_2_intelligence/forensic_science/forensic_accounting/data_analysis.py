"""
Forensic Data Analysis Module
==============================

IDEA/ACL-style forensic data analytics including journal entry testing,
gap analysis, reconciliation, sampling, and stratification.

Classes:
--------
- ForensicDataAnalyzer: Main data analysis orchestrator
- JournalEntryTester: Test journal entries for irregularities
- GapAnalyzer: Detect gaps and sequences in data
- ReconciliationEngine: Automated reconciliation
- SampleSelector: Statistical sampling methods
- StratificationAnalyzer: Data stratification analysis

Author: Veritaxis Framework
Date: November 2, 2025
"""

import asyncio
import random
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional, Set, Any, Tuple
import math


class SamplingMethod(Enum):
    """Statistical sampling methods"""
    RANDOM = "random"
    SYSTEMATIC = "systematic"
    STRATIFIED = "stratified"
    MONETARY_UNIT = "monetary_unit"
    JUDGMENTAL = "judgmental"


class ReconciliationType(Enum):
    """Types of reconciliation"""
    BANK = "bank_reconciliation"
    INTERCOMPANY = "intercompany_reconciliation"
    ACCOUNT = "account_reconciliation"
    INVENTORY = "inventory_reconciliation"
    SUBLEDGER_GL = "subledger_to_gl"


@dataclass
class JournalEntry:
    """Journal entry for testing"""
    entry_id: str
    date: datetime
    posted_by: str
    description: str
    debits: List[Dict[str, Any]] = field(default_factory=list)
    credits: List[Dict[str, Any]] = field(default_factory=list)
    total_debit: float = 0.0
    total_credit: float = 0.0
    is_balanced: bool = True
    is_manual: bool = False
    is_adjusting: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Calculate totals and balance"""
        self.total_debit = sum(d.get('amount', 0) for d in self.debits)
        self.total_credit = sum(c.get('amount', 0) for c in self.credits)
        self.is_balanced = abs(self.total_debit - self.total_credit) < 0.01


class JournalEntryTester:
    """Test journal entries for fraud indicators"""
    
    def __init__(self):
        self.suspicious_entries: List[Dict[str, Any]] = []
        
    def test_all(self, entries: List[JournalEntry]) -> Dict[str, Any]:
        """Run all journal entry tests"""
        results = {
            "total_entries": len(entries),
            "tests_performed": [],
            "issues_found": []
        }
        
        # Test 1: Unbalanced entries
        unbalanced = self.find_unbalanced_entries(entries)
        if unbalanced:
            results["issues_found"].append({
                "test": "Unbalanced Entries",
                "count": len(unbalanced),
                "severity": "HIGH",
                "entries": [e.entry_id for e in unbalanced]
            })
        results["tests_performed"].append("Unbalanced Entries")
        
        # Test 2: Weekend/holiday postings
        weekend_entries = self.find_weekend_entries(entries)
        if weekend_entries:
            results["issues_found"].append({
                "test": "Weekend/Holiday Postings",
                "count": len(weekend_entries),
                "severity": "MEDIUM",
                "entries": [e.entry_id for e in weekend_entries]
            })
        results["tests_performed"].append("Weekend Postings")
        
        # Test 3: Round amount entries
        round_entries = self.find_round_amount_entries(entries)
        if round_entries:
            results["issues_found"].append({
                "test": "Round Dollar Amounts",
                "count": len(round_entries),
                "severity": "MEDIUM",
                "entries": [e.entry_id for e in round_entries]
            })
        results["tests_performed"].append("Round Amounts")
        
        # Test 4: Late-posted entries
        late_entries = self.find_late_posted_entries(entries)
        if late_entries:
            results["issues_found"].append({
                "test": "Late Posted Entries",
                "count": len(late_entries),
                "severity": "MEDIUM",
                "entries": [e.entry_id for e in late_entries]
            })
        results["tests_performed"].append("Late Postings")
        
        # Test 5: Single-line entries (no offset)
        single_line = self.find_single_line_entries(entries)
        if single_line:
            results["issues_found"].append({
                "test": "Single-Line Entries",
                "count": len(single_line),
                "severity": "HIGH",
                "entries": [e.entry_id for e in single_line]
            })
        results["tests_performed"].append("Single-Line Entries")
        
        # Test 6: High-frequency posters
        high_freq = self.find_high_frequency_posters(entries)
        if high_freq:
            results["issues_found"].append({
                "test": "High Frequency Posters",
                "count": len(high_freq),
                "severity": "MEDIUM",
                "posters": list(high_freq.keys())
            })
        results["tests_performed"].append("High Frequency Posters")
        
        results["risk_score"] = self._calculate_risk_score(results["issues_found"])
        
        return results
    
    def find_unbalanced_entries(self, entries: List[JournalEntry]) -> List[JournalEntry]:
        """Find entries where debits != credits"""
        return [e for e in entries if not e.is_balanced]
    
    def find_weekend_entries(self, entries: List[JournalEntry]) -> List[JournalEntry]:
        """Find entries posted on weekends"""
        return [e for e in entries if e.date.weekday() >= 5]  # 5=Saturday, 6=Sunday
    
    def find_round_amount_entries(self, entries: List[JournalEntry]) -> List[JournalEntry]:
        """Find entries with round dollar amounts"""
        round_entries = []
        for entry in entries:
            if entry.total_debit % 100 == 0 and entry.total_debit >= 1000:
                round_entries.append(entry)
        return round_entries
    
    def find_late_posted_entries(self, entries: List[JournalEntry], days_threshold: int = 30) -> List[JournalEntry]:
        """Find entries posted significantly after period end"""
        late_entries = []
        for entry in entries:
            if 'period_end' in entry.metadata:
                period_end = entry.metadata['period_end']
                days_late = (entry.date - period_end).days
                if days_late > days_threshold:
                    late_entries.append(entry)
        return late_entries
    
    def find_single_line_entries(self, entries: List[JournalEntry]) -> List[JournalEntry]:
        """Find entries with only one debit or credit line"""
        return [e for e in entries 
                if len(e.debits) == 1 and len(e.credits) == 0 
                or len(e.debits) == 0 and len(e.credits) == 1]
    
    def find_high_frequency_posters(
        self,
        entries: List[JournalEntry],
        threshold_percentile: float = 0.95
    ) -> Dict[str, int]:
        """Identify users posting unusually high number of entries"""
        poster_counts = defaultdict(int)
        for entry in entries:
            poster_counts[entry.posted_by] += 1
        
        if not poster_counts:
            return {}
        
        # Calculate threshold
        counts = list(poster_counts.values())
        counts.sort()
        threshold_idx = int(len(counts) * threshold_percentile)
        threshold = counts[threshold_idx] if threshold_idx < len(counts) else max(counts)
        
        # Find high-frequency posters
        return {user: count for user, count in poster_counts.items() 
                if count >= threshold}
    
    def _calculate_risk_score(self, issues: List[Dict[str, Any]]) -> float:
        """Calculate overall journal entry risk score"""
        severity_weights = {"HIGH": 10, "MEDIUM": 5, "LOW": 2}
        total_score = sum(
            severity_weights.get(issue["severity"], 1) * issue.get("count", len(issue.get("posters", [])))
            for issue in issues
        )
        return min(100.0, total_score)


class GapAnalyzer:
    """Detect gaps and missing sequences in data"""
    
    def __init__(self):
        self.gaps: List[Dict[str, Any]] = []
        
    def find_sequence_gaps(
        self,
        sequence_numbers: List[int],
        sequence_name: str = "sequence"
    ) -> List[Dict[str, Any]]:
        """
        Find missing numbers in a sequence
        
        Args:
            sequence_numbers: List of sequence numbers
            sequence_name: Name of sequence for reporting
            
        Returns:
            List of gaps found
        """
        if not sequence_numbers:
            return []
        
        sorted_seq = sorted(set(sequence_numbers))
        gaps = []
        
        for i in range(len(sorted_seq) - 1):
            current = sorted_seq[i]
            next_num = sorted_seq[i + 1]
            
            if next_num - current > 1:
                gap_size = next_num - current - 1
                gaps.append({
                    "sequence": sequence_name,
                    "gap_start": current + 1,
                    "gap_end": next_num - 1,
                    "gap_size": gap_size,
                    "missing_numbers": list(range(current + 1, next_num))
                })
        
        self.gaps = gaps
        return gaps
    
    def find_date_gaps(
        self,
        dates: List[datetime],
        max_gap_days: int = 7
    ) -> List[Dict[str, Any]]:
        """
        Find unusual gaps in date sequences
        
        Args:
            dates: List of dates
            max_gap_days: Maximum acceptable gap in days
            
        Returns:
            List of date gaps exceeding threshold
        """
        if not dates:
            return []
        
        sorted_dates = sorted(dates)
        gaps = []
        
        for i in range(len(sorted_dates) - 1):
            current = sorted_dates[i]
            next_date = sorted_dates[i + 1]
            gap_days = (next_date - current).days
            
            if gap_days > max_gap_days:
                gaps.append({
                    "gap_start": current,
                    "gap_end": next_date,
                    "gap_days": gap_days,
                    "business_days": self._count_business_days(current, next_date)
                })
        
        return gaps
    
    def _count_business_days(self, start: datetime, end: datetime) -> int:
        """Count business days between two dates"""
        days = 0
        current = start
        while current < end:
            if current.weekday() < 5:  # Monday to Friday
                days += 1
            current += timedelta(days=1)
        return days
    
    def analyze_transaction_gaps(
        self,
        transactions: List[Dict[str, Any]],
        id_field: str = "transaction_id",
        date_field: str = "date"
    ) -> Dict[str, Any]:
        """Comprehensive gap analysis on transactions"""
        # Extract IDs and dates
        ids = [t.get(id_field) for t in transactions if t.get(id_field)]
        dates = [t.get(date_field) for t in transactions if t.get(date_field)]
        
        results = {
            "sequence_gaps": [],
            "date_gaps": [],
            "analysis_date": datetime.now().isoformat()
        }
        
        # Sequence gap analysis (if IDs are numeric)
        if ids and all(isinstance(id, int) for id in ids):
            results["sequence_gaps"] = self.find_sequence_gaps(ids, id_field)
        
        # Date gap analysis
        results["date_gaps"] = self.find_date_gaps(dates)
        
        # Summary
        results["summary"] = {
            "total_sequence_gaps": len(results["sequence_gaps"]),
            "total_date_gaps": len(results["date_gaps"]),
            "largest_sequence_gap": max(
                (g["gap_size"] for g in results["sequence_gaps"]), default=0
            ),
            "largest_date_gap_days": max(
                (g["gap_days"] for g in results["date_gaps"]), default=0
            )
        }
        
        return results


class ReconciliationEngine:
    """Automated reconciliation between datasets"""
    
    def __init__(self, tolerance: float = 0.01):
        """
        Args:
            tolerance: Matching tolerance for amounts
        """
        self.tolerance = tolerance
        self.matched: List[Tuple[Any, Any]] = []
        self.unmatched_source: List[Any] = []
        self.unmatched_target: List[Any] = []
        
    def reconcile(
        self,
        source_data: List[Dict[str, Any]],
        target_data: List[Dict[str, Any]],
        match_keys: List[str],
        amount_key: str = "amount"
    ) -> Dict[str, Any]:
        """
        Perform reconciliation between two datasets
        
        Args:
            source_data: Source dataset
            target_data: Target dataset
            match_keys: Keys to match records on
            amount_key: Key for amount field
            
        Returns:
            Reconciliation results
        """
        # Create lookup dictionaries
        source_lookup = {}
        for record in source_data:
            key = self._create_match_key(record, match_keys)
            if key not in source_lookup:
                source_lookup[key] = []
            source_lookup[key].append(record)
        
        target_lookup = {}
        for record in target_data:
            key = self._create_match_key(record, match_keys)
            if key not in target_lookup:
                target_lookup[key] = []
            target_lookup[key].append(record)
        
        # Match records
        matched = []
        unmatched_source = []
        unmatched_target = []
        
        all_keys = set(source_lookup.keys()) | set(target_lookup.keys())
        
        for key in all_keys:
            source_records = source_lookup.get(key, [])
            target_records = target_lookup.get(key, [])
            
            # Try to match by amount
            for s_rec in source_records[:]:
                s_amount = s_rec.get(amount_key, 0)
                matched_target = None
                
                for t_rec in target_records[:]:
                    t_amount = t_rec.get(amount_key, 0)
                    
                    if abs(s_amount - t_amount) <= self.tolerance:
                        matched.append((s_rec, t_rec))
                        source_records.remove(s_rec)
                        target_records.remove(t_rec)
                        matched_target = t_rec
                        break
                
                if not matched_target:
                    unmatched_source.append(s_rec)
                    if s_rec in source_records:
                        source_records.remove(s_rec)
            
            # Remaining records are unmatched
            unmatched_source.extend(source_records)
            unmatched_target.extend(target_records)
        
        self.matched = matched
        self.unmatched_source = unmatched_source
        self.unmatched_target = unmatched_target
        
        return {
            "total_source": len(source_data),
            "total_target": len(target_data),
            "matched_count": len(matched),
            "unmatched_source_count": len(unmatched_source),
            "unmatched_target_count": len(unmatched_target),
            "match_rate": len(matched) / max(len(source_data), len(target_data)) * 100,
            "source_amount_total": sum(r.get(amount_key, 0) for r in source_data),
            "target_amount_total": sum(r.get(amount_key, 0) for r in target_data),
            "variance": sum(r.get(amount_key, 0) for r in source_data) - 
                       sum(r.get(amount_key, 0) for r in target_data),
            "unmatched_source_amount": sum(r.get(amount_key, 0) for r in unmatched_source),
            "unmatched_target_amount": sum(r.get(amount_key, 0) for r in unmatched_target)
        }
    
    def _create_match_key(self, record: Dict[str, Any], keys: List[str]) -> str:
        """Create composite match key"""
        return "|".join(str(record.get(k, "")) for k in keys)


class SampleSelector:
    """Statistical sampling for audit testing"""
    
    def __init__(self, seed: Optional[int] = None):
        """
        Args:
            seed: Random seed for reproducibility
        """
        if seed:
            random.seed(seed)
        self.selected_sample: List[Any] = []
        
    def random_sample(
        self,
        population: List[Any],
        sample_size: int
    ) -> List[Any]:
        """Simple random sampling"""
        if sample_size >= len(population):
            return population.copy()
        
        self.selected_sample = random.sample(population, sample_size)
        return self.selected_sample
    
    def systematic_sample(
        self,
        population: List[Any],
        sample_size: int,
        random_start: bool = True
    ) -> List[Any]:
        """Systematic sampling (every nth item)"""
        if sample_size >= len(population):
            return population.copy()
        
        interval = len(population) // sample_size
        start = random.randint(0, interval - 1) if random_start else 0
        
        sample = []
        for i in range(start, len(population), interval):
            if len(sample) >= sample_size:
                break
            sample.append(population[i])
        
        self.selected_sample = sample
        return sample
    
    def stratified_sample(
        self,
        population: List[Dict[str, Any]],
        strata_key: str,
        sample_size: int
    ) -> List[Dict[str, Any]]:
        """Stratified sampling"""
        # Group by strata
        strata_groups = defaultdict(list)
        for item in population:
            strata_value = item.get(strata_key)
            strata_groups[strata_value].append(item)
        
        # Calculate proportional sample sizes
        sample = []
        for stratum, items in strata_groups.items():
            stratum_proportion = len(items) / len(population)
            stratum_sample_size = max(1, int(sample_size * stratum_proportion))
            
            if stratum_sample_size >= len(items):
                sample.extend(items)
            else:
                sample.extend(random.sample(items, stratum_sample_size))
        
        # Adjust if over/under
        if len(sample) > sample_size:
            sample = random.sample(sample, sample_size)
        
        self.selected_sample = sample
        return sample
    
    def monetary_unit_sample(
        self,
        population: List[Dict[str, Any]],
        amount_key: str,
        sample_size: int
    ) -> List[Dict[str, Any]]:
        """
        Monetary Unit Sampling (MUS)
        Probability of selection proportional to monetary value
        """
        # Calculate total population value
        total_value = sum(item.get(amount_key, 0) for item in population)
        
        if total_value == 0:
            return self.random_sample(population, sample_size)
        
        # Calculate sampling interval
        interval = total_value / sample_size
        
        # Create cumulative value list
        cumulative_items = []
        cumulative_value = 0
        for item in population:
            cumulative_value += item.get(amount_key, 0)
            cumulative_items.append((cumulative_value, item))
        
        # Select sample
        sample = []
        current_interval = random.uniform(0, interval)
        
        for _ in range(sample_size):
            # Find item containing this interval point
            for cum_val, item in cumulative_items:
                if cum_val >= current_interval:
                    if item not in sample:  # Avoid duplicates
                        sample.append(item)
                    break
            current_interval += interval
        
        self.selected_sample = sample
        return sample
    
    def calculate_sample_size(
        self,
        population_size: int,
        confidence_level: float = 0.95,
        margin_of_error: float = 0.05,
        expected_error_rate: float = 0.05
    ) -> int:
        """
        Calculate required sample size for audit
        
        Args:
            population_size: Size of population
            confidence_level: Desired confidence level (0.90, 0.95, 0.99)
            margin_of_error: Acceptable margin of error
            expected_error_rate: Expected error rate in population
            
        Returns:
            Required sample size
        """
        # Z-scores for common confidence levels
        z_scores = {0.90: 1.645, 0.95: 1.96, 0.99: 2.576}
        z = z_scores.get(confidence_level, 1.96)
        
        # Sample size formula for proportion
        p = expected_error_rate
        numerator = (z ** 2) * p * (1 - p)
        denominator = margin_of_error ** 2
        
        sample_size = numerator / denominator
        
        # Finite population correction
        if population_size < 100000:
            sample_size = sample_size / (1 + ((sample_size - 1) / population_size))
        
        return math.ceil(sample_size)


class StratificationAnalyzer:
    """Analyze data by stratification (grouping by value ranges)"""
    
    def __init__(self):
        self.strata: Dict[str, List[Any]] = {}
        
    def stratify_by_amount(
        self,
        data: List[Dict[str, Any]],
        amount_key: str,
        strata_bounds: Optional[List[float]] = None
    ) -> Dict[str, Any]:
        """
        Stratify data by amount ranges
        
        Args:
            data: Dataset to stratify
            amount_key: Key for amount field
            strata_bounds: Custom strata boundaries (or use defaults)
            
        Returns:
            Stratification analysis
        """
        if strata_bounds is None:
            # Default stratification
            strata_bounds = [0, 1000, 5000, 10000, 50000, 100000, float('inf')]
        
        # Initialize strata
        strata = defaultdict(list)
        strata_labels = []
        
        for i in range(len(strata_bounds) - 1):
            lower = strata_bounds[i]
            upper = strata_bounds[i + 1]
            if upper == float('inf'):
                label = f"${lower:,.0f}+"
            else:
                label = f"${lower:,.0f} - ${upper:,.0f}"
            strata_labels.append(label)
        
        # Assign items to strata
        for item in data:
            amount = item.get(amount_key, 0)
            
            for i in range(len(strata_bounds) - 1):
                if strata_bounds[i] <= amount < strata_bounds[i + 1]:
                    strata[strata_labels[i]].append(item)
                    break
        
        # Calculate statistics for each stratum
        results = {
            "strata_analysis": {},
            "total_items": len(data),
            "total_value": sum(item.get(amount_key, 0) for item in data)
        }
        
        for label in strata_labels:
            items = strata[label]
            if items:
                stratum_value = sum(item.get(amount_key, 0) for item in items)
                results["strata_analysis"][label] = {
                    "count": len(items),
                    "total_value": stratum_value,
                    "percentage_of_items": len(items) / len(data) * 100,
                    "percentage_of_value": stratum_value / results["total_value"] * 100 
                                          if results["total_value"] > 0 else 0,
                    "avg_amount": stratum_value / len(items),
                    "risk_score": self._calculate_stratum_risk(len(items), stratum_value, results["total_value"])
                }
        
        self.strata = strata
        return results
    
    def _calculate_stratum_risk(
        self,
        item_count: int,
        stratum_value: float,
        total_value: float
    ) -> float:
        """Calculate risk score for stratum (higher value = higher risk)"""
        value_percentage = (stratum_value / total_value * 100) if total_value > 0 else 0
        
        # High value concentration = high risk
        if value_percentage > 50:
            return 10.0
        elif value_percentage > 25:
            return 7.5
        elif value_percentage > 10:
            return 5.0
        else:
            return 2.5


class DataExtractor:
    """Extract and transform data for analysis"""
    
    def __init__(self):
        self.extracted_data: List[Dict[str, Any]] = []
        
    def extract_fields(
        self,
        data: List[Dict[str, Any]],
        fields: List[str]
    ) -> List[Dict[str, Any]]:
        """Extract specific fields from dataset"""
        extracted = []
        for record in data:
            extracted_record = {field: record.get(field) for field in fields}
            extracted.append(extracted_record)
        
        self.extracted_data = extracted
        return extracted
    
    def filter_records(
        self,
        data: List[Dict[str, Any]],
        conditions: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Filter records based on conditions"""
        filtered = []
        for record in data:
            matches = all(
                record.get(key) == value
                for key, value in conditions.items()
            )
            if matches:
                filtered.append(record)
        
        return filtered
    
    def aggregate(
        self,
        data: List[Dict[str, Any]],
        group_by: str,
        aggregate_field: str,
        operation: str = "sum"
    ) -> Dict[str, float]:
        """Aggregate data by group"""
        groups = defaultdict(list)
        
        for record in data:
            key = record.get(group_by)
            value = record.get(aggregate_field, 0)
            groups[key].append(value)
        
        # Perform aggregation
        results = {}
        for key, values in groups.items():
            if operation == "sum":
                results[key] = sum(values)
            elif operation == "avg":
                results[key] = sum(values) / len(values) if values else 0
            elif operation == "count":
                results[key] = len(values)
            elif operation == "max":
                results[key] = max(values) if values else 0
            elif operation == "min":
                results[key] = min(values) if values else 0
        
        return results


class ForensicDataAnalyzer:
    """Main orchestrator for forensic data analysis"""
    
    def __init__(self):
        self.journal_tester = JournalEntryTester()
        self.gap_analyzer = GapAnalyzer()
        self.reconciliation = ReconciliationEngine()
        self.sampler = SampleSelector()
        self.stratification = StratificationAnalyzer()
        self.extractor = DataExtractor()
        
    async def comprehensive_analysis(
        self,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Run comprehensive forensic data analysis
        
        Args:
            data: Dict containing various datasets to analyze
                  {
                      "journal_entries": [...],
                      "transactions": [...],
                      "source_reconciliation": [...],
                      "target_reconciliation": [...]
                  }
                  
        Returns:
            Comprehensive analysis results
        """
        results = {
            "analysis_timestamp": datetime.now().isoformat(),
            "tests_performed": []
        }
        
        # Journal entry testing
        if "journal_entries" in data:
            journal_results = self.journal_tester.test_all(data["journal_entries"])
            results["journal_entry_analysis"] = journal_results
            results["tests_performed"].append("Journal Entry Testing")
        
        # Gap analysis
        if "transactions" in data:
            gap_results = self.gap_analyzer.analyze_transaction_gaps(
                data["transactions"]
            )
            results["gap_analysis"] = gap_results
            results["tests_performed"].append("Gap Analysis")
        
        # Reconciliation
        if "source_reconciliation" in data and "target_reconciliation" in data:
            recon_results = self.reconciliation.reconcile(
                data["source_reconciliation"],
                data["target_reconciliation"],
                match_keys=data.get("reconciliation_keys", ["id"])
            )
            results["reconciliation"] = recon_results
            results["tests_performed"].append("Reconciliation")
        
        # Stratification
        if "transactions" in data:
            strat_results = self.stratification.stratify_by_amount(
                data["transactions"],
                amount_key="amount"
            )
            results["stratification"] = strat_results
            results["tests_performed"].append("Stratification Analysis")
        
        return results
